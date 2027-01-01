// Bound streams even when Content-Length is absent or describes compressed data.
export async function readJson(message, limit = 12_000) {
  if (!message.body || Number(message.headers.get("content-length")) > limit) return null;
  const bytes = new Uint8Array(limit);
  let size = 0;
  try {
    for await (const chunk of message.body) {
      if (size + chunk.byteLength > limit) return null;
      bytes.set(chunk, size);
      size += chunk.byteLength;
    }
    return JSON.parse(new TextDecoder("utf-8", { fatal: true }).decode(bytes.subarray(0, size)));
  } catch {
    return null;
  }
}

export function reply(data, status = 200, headers = {}) {
  return Response.json(data, {
    status,
    headers: {
      "Cache-Control": "no-store",
      "X-Content-Type-Options": "nosniff",
      "Cross-Origin-Resource-Policy": "same-origin",
      ...headers,
    },
  });
}

export function unavailable() {
  return reply({ error: "unavailable" }, 503);
}

export function limited(seconds) {
  return reply({ error: "limited" }, 429, { "Retry-After": String(seconds) });
}

const scopes = new Set(["ui", "marketing", "technical", "editorial"]);

export async function readSubmission(request) {
  const { text, scope, lang, token, spelling = false } = (await readJson(request)) ?? {};
  if (typeof text !== "string" || text.length > 1200 || !/\p{Script=Arabic}/u.test(text)) return;
  if (!scopes.has(scope) || !["ar", "en"].includes(lang) || typeof spelling !== "boolean") return;
  if (typeof token !== "string" || !token.trim() || token.length > 2048) return;
  return { text, scope, lang, token, spelling };
}
