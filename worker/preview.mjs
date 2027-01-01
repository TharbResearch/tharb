// Loopback-only preview. This module is never imported by the production Worker.
import { createServer } from "node:http";
import { readFileSync, realpathSync } from "node:fs";
import { resolve, extname, sep } from "node:path";
import { Readable } from "node:stream";
import { parseEnv } from "node:util";
import { DatabaseSync } from "node:sqlite";
import { reserve } from "./quota.mjs";
import { makeGuide } from "./guide.mjs";
import { readSubmission } from "./http.mjs";
import { infer } from "./review.mjs";

const origin = "http://127.0.0.1:8787";
const base = realpathSync("build/site");
const nonce = crypto.randomUUID();
const key = process.argv[2]
  ? parseEnv(readFileSync(process.argv[2], "utf8")).FIREWORKS_API_KEY
  : process.env.FIREWORKS_API_KEY;
if (!key) throw new Error("FIREWORKS_API_KEY required");
const { vars } = JSON.parse(readFileSync("worker/wrangler.json"));
const env = { ...vars, FIREWORKS_API_KEY: key };
const db = new DatabaseSync(":memory:");
const sql = { exec: (query, ...args) => db.prepare(query).all(...args) };
const read = (file) => readFileSync("skills/tharb/" + file + ".md", "utf8");
const guide = makeGuide({
  skill: read("SKILL"),
  acceptable: read("references/acceptable-arabic"),
  ui: read("references/ui-microcopy"),
  prose: read("references/long-form"),
  voice: read("references/voice"),
});
const types = {
  ".html": "text/html; charset=utf-8",
  ".js": "text/javascript",
  ".wasm": "application/wasm",
  ".aff": "text/plain; charset=utf-8",
  ".gz": "application/gzip",
  ".txt": "text/plain; charset=utf-8",
  ".css": "text/css",
  ".json": "application/json",
  ".svg": "image/svg+xml",
  ".woff2": "font/woff2",
  ".png": "image/png",
  ".csv": "text/csv",
};
createServer(async (req, res) => {
  const send = (status, data = {}) => {
    res.writeHead(status, { "Content-Type": "application/json" });
    res.end(JSON.stringify(data));
  };
  res.setHeader("Cache-Control", "no-store");
  res.setHeader("X-Frame-Options", "DENY");
  res.setHeader("X-Content-Type-Options", "nosniff");
  res.setHeader("Cross-Origin-Resource-Policy", "same-origin");
  if (req.headers.host !== "127.0.0.1:8787") return send(403);
  try {
    let path = new URL(req.url, origin).pathname;
    if (path !== "/api/review") {
      if (req.method !== "GET") return send(405);
      if (path.endsWith("/")) path += "index.html";
      const mime = types[extname(path)];
      if (!mime) return send(404);
      const file = realpathSync(resolve(base, "." + path));
      if (!file.startsWith(base + sep)) return send(403);
      const body = readFileSync(file);
      res.writeHead(200, { "Content-Type": mime });
      res.end(body);
      return;
    }
    if (req.method === "GET") return send(200, { preview: nonce });
    if (
      req.method !== "POST" ||
      req.headers.origin !== origin ||
      req.headers["content-type"] !== "application/json"
    )
      return send(403);
    const submission = await readSubmission({
      headers: new Headers(req.headers),
      body: Readable.toWeb(req),
    });
    if (!submission || submission.token !== nonce) return send(400);
    const { text, scope, lang, spelling } = submission;
    const wait = reserve(sql, "preview", Math.floor(Date.now() / 1000));
    if (wait) {
      res.setHeader("Retry-After", wait);
      return send(429);
    }
    const result = await infer(text, scope, lang, guide(scope), env, fetch, spelling);
    send(result.status, await result.json());
  } catch (error) {
    send(error.code === "ENOENT" ? 404 : 503);
  }
}).listen(8787, "127.0.0.1", () => console.log(origin));
