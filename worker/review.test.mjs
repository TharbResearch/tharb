import test from "node:test";
import assert from "node:assert/strict";
import { DatabaseSync } from "node:sqlite";
import { reserve } from "./quota.mjs";
import { readSubmission } from "./http.mjs";
import { review, network, validate } from "./review.mjs";

function limiter() {
  const db = new DatabaseSync(":memory:");
  const sql = { exec: (query, ...args) => db.prepare(query).all(...args) };
  return (id, now) => reserve(sql, id, now);
}
test("per network cooldown, 24-hour window and IPv6 grouping", () => {
  const take = limiter();
  assert.equal(network("2001:db8:1234:5678::1"), network("2001:db8:1234:5678::a"));
  assert.equal(take("a", 0), 0);
  assert.equal(take("a", 1), 19);
  for (let i = 1; i < 10; i++) assert.equal(take("a", 20 * i), 0);
  assert.equal(take("a", 200), 86200);
  assert.equal(take("a", 86400), 0);
});
test("rotating addresses share rolling minute and day ceilings", () => {
  const take = limiter();
  for (let i = 0; i < 100; i++) {
    if (i === 8) assert.equal(take("extra", 59), 1);
    assert.equal(take(String(i), 60 * Math.floor(i / 8)), 0);
  }
  assert.equal(take("next", 1200), 85200);
  assert.equal(take("next", 86400), 0);
});
const edit = { before: "الى", after: "إلى", reason: "همزة قطع", rule: "ORT-005" };
const valid = { text: "سأذهب الى البيت", lang: "ar", scope: "ui", token: "token" };
const origin = "https://tharb.ai";
const proof = { hostname: "tharb.ai", action: "review", success: true };
function fixture({ edge = true, wait = 0, challenge = proof, provider } = {}) {
  const calls = [];
  const env = {
    TURNSTILE_SITE_KEY: "public",
    TURNSTILE_SECRET: "private",
    FIREWORKS_MODEL: "controlled",
    FIREWORKS_API_KEY: "server",
    QUOTA_SALT: "test".repeat(8),
    ATTEMPTS: { limit: async () => ({ success: edge }) },
    QUOTA: { idFromName: (x) => x, get: () => ({ fetch: async () => Response.json(wait) }) },
  };
  const send = async (url, opts) => {
    calls.push({ url, opts });
    if (url.includes("siteverify"))
      return challenge instanceof Response ? challenge : Response.json(challenge);
    if (provider) return provider;
    return Response.json({
      choices: [{ finish_reason: "stop", message: { content: JSON.stringify({ edits: [edit] }) } }],
    });
  };
  const run = (body = valid, from = origin) =>
    review(
      new Request(origin + "/api/review", {
        method: "POST",
        headers: { "Content-Type": "application/json", Origin: from, "CF-Connecting-IP": "192.0.2.42" },
        body: JSON.stringify(body),
      }),
      env,
      () => "ORT-005",
      send,
    );
  return { calls, run, env };
}
test("distinguishes rejected tokens from service errors without calling the model", async () => {
  for (const [code, status] of [
    ["invalid-input-response", 403],
    ["timeout-or-duplicate", 403],
    ["invalid-input-secret", 503],
  ]) {
    const challenge = Response.json({ success: false, "error-codes": [code] }, { status: 400 });
    const { calls, run } = fixture({ challenge });
    assert.equal((await run()).status, status);
    assert.equal(calls.length, 1);
  }
});
test("no inference if verification, quota or input validation fails", async () => {
  for (const [config, status, expected] of [
    [{ edge: false }, 429, 0],
    [{ wait: 31 }, 429, 1],
    [{ challenge: { ...proof, success: false } }, 403, 1],
    [{ challenge: { ...proof, hostname: "other.invalid" } }, 403, 1],
    [{ challenge: { ...proof, action: "other" } }, 403, 1],
  ]) {
    const { calls, run } = fixture(config);
    const response = await run();
    assert.equal(response.status, status);
    assert.equal(calls.length, expected);
    if (config.wait) assert.equal(response.headers.get("Retry-After"), "31");
  }
  const { calls, run, env } = fixture();
  assert.equal((await run(valid, "https://other.invalid")).status, 403);
  for (const bad of [
    { text: "ا".repeat(1201) },
    { other: "x".repeat(12001) },
    { scope: "other" },
    { token: "" },
    { spelling: "false" },
    { token: " ".repeat(100) },
    { lang: "other" },
    { text: "abc" },
  ])
    assert.equal((await run({ ...valid, ...bad })).status, 400);
  delete env.FIREWORKS_API_KEY;
  assert.equal((await run()).status, 503);
  assert.equal(calls.length, 0);
});
test("only server-chosen model, output size and skill reach inference", async () => {
  const { calls, run } = fixture();
  const result = await run({ ...valid, model: "other", max_tokens: 9999 });
  assert.deepEqual(await result.json(), { edits: [edit] });
  assert.equal(calls.length, 2);
  const body = JSON.parse(calls[1].opts.body);
  assert.equal(body.model, "controlled");
  assert.equal(body.max_tokens, 1200);
  assert.match(body.messages[0].content, /ORT-005/);
  assert.equal(calls[0].opts.body.has("text"), false);
});
test("refuse edits to quotes, numbers, repeated phrases or unknown rules", () => {
  for (const [before, text, rule] of [
    ["الى", "«الى»"],
    ["الى", "الى الى"],
    ["الى", "الى", "ORT-999"],
    ["الى ٢", "الى ٢"],
  ]) {
    assert.throws(() => validate([{ ...edit, before, rule: rule ?? edit.rule }], text, "ORT-005"));
  }
});

test("spelling mode keeps local typos and ignores stylistic edits", () => {
  const typo = { before: "معلومتا", after: "معلومات", rule: "SPELL", reason: "حرفان معكوسان" };
  const style = { before: "تم حفظ", after: "حُفظ", rule: "SYN-001", reason: "اختصار" };
  assert.deepEqual(validate([style, typo], "تم حفظ معلومتا", "SYN-001", true), [typo]);
});

test("only the site key is public, and only on the two HTTPS review routes", async () => {
  const { env, calls } = fixture();
  for (const domain of ["tharb.ai", "www.tharb.ai"]) {
    const response = await review(new Request("https://" + domain + "/api/review"), env);
    assert.deepEqual(await response.json(), { sitekey: "public" });
    assert.equal(response.headers.get("Cache-Control"), "no-store");
  }
  for (const url of [
    "http://tharb.ai/api/review",
    "https://tharb.ai:8080/api/review",
    "https://tharb.ai/api/review?x",
    "https://other.invalid/api/review",
    "https://tharb.ai/",
  ]) {
    assert.equal((await review(new Request(url), env)).status, 404);
  }
  for (const key of Object.keys(env)) {
    assert.equal(
      (await review(new Request(origin + "/api/review"), { ...env, [key]: undefined })).status,
      503,
    );
  }
  assert.equal(calls.length, 0);
});

test("the server bounds streamed input, rejects malformed UTF-8 and drops extra fields", async () => {
  const body = (...chunks) => ({ headers: new Headers(), body: chunks });
  const encode = (s) => new TextEncoder().encode(s);
  const json = encode(JSON.stringify({ ...valid, secret: "ignored" }));
  assert.deepEqual(await readSubmission(body(json)), { ...valid, spelling: false });
  assert.equal(await readSubmission(body(json, encode(" ".repeat(12000)))), undefined);
  assert.equal(await readSubmission(body(new Uint8Array([255]), json)), undefined);
});

test("a reservation contains a keyed identifier, never the text, token or address", async () => {
  const { env, run, calls } = fixture();
  const reservations = [];
  env.QUOTA.get = () => ({
    fetch: async (_url, { body }) => {
      reservations.push(body);
      return Response.json(0);
    },
  });
  await run();
  env.QUOTA_SALT = "x".repeat(32);
  await run();
  assert.match(reservations[0], /^[a-f0-9]{64}$/);
  assert.notEqual(reservations[0], reservations[1]);
  assert.equal(calls[0].opts.body.has("text"), false);
  assert.equal(calls[1].opts.headers.Authorization, "Bearer server");
  assert.ok(!calls[1].opts.body.includes("192.0.2.42"));
  assert.equal(calls[1].opts.redirect, "error");
});

test("provider failures are bounded and do not leak upstream data", async () => {
  for (const provider of [
    new Response("sensitive", { status: 401 }),
    new Response("sensitive"),
    Response.json({ choices: [{ finish_reason: "stop", message: { content: "sensitive" } }] }),
    Response.json({
      choices: [{ finish_reason: "stop", message: { content: '{"edits":[]}' } }],
      extra: "x".repeat(65536),
    }),
  ]) {
    const result = await fixture({ provider }).run();
    assert.equal(result.status, 502);
    assert.deepEqual(await result.json(), {});
  }
});

test("protected text and misleading output are rejected", () => {
  for (const text of ["~~~الى~~~", "[عنوان](الى)", "﴿الى﴾"])
    assert.throws(() => validate([edit], text, "ORT-005"));
  for (const reason of ["\u2066ملحوظة", "https://example.org", "<script>", "x\ny"]) {
    assert.throws(() => validate([{ ...edit, reason }], valid.text, "ORT-005"));
  }
  assert.throws(() => validate([edit], valid.text, "ORT-0050"));
});
