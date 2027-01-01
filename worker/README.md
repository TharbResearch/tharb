# Contextual review

The optional Cloudflare Worker handles `/api/review` on `tharb.ai` and `www.tharb.ai`.
The browser keeps spelling and pattern checks local. Only a click on the review button
sends the submitted text for model inference. The static site works without this endpoint.

## Run locally

Use Python 3.11+, uv, and Node.js 22.20+ from the repository root.

```sh
uv run python -m tharb.site
node --test worker/review.test.mjs
node worker/preview.mjs /path/to/private.env
```

The tests mock the network. The [loopback preview](http://127.0.0.1:8787) reads
`FIREWORKS_API_KEY` from the named file or the environment. Keep that file outside
the checkout. Clicking review makes a **billable** request. The preview checks the
host, origin and a per-process token. Its in-memory quotas reset on restart.
Keep the server on loopback. For an offline demo, serve `build/site` directly.

## Request flow

1. The browser requests the public Turnstile site key. Missing configuration disables review.
2. The Worker accepts a same-origin HTTPS POST, limits attempts by network and checks the
   JSON body. Requests are capped at 12,000 bytes and text at 1,200 UTF-16 code units.
3. Cloudflare Siteverify checks a single-use Turnstile token, its hostname and the
   `review` action. The challenge receives the token and visitor IP.
4. One SQLite Durable Object reserves capacity for both hostnames before inference.
   Failed model requests consume a reservation. A 429 response includes `Retry-After`.
5. Fireworks receives the selected skill references, the review mode and the submitted
   text in a single request. The server chooses the model and caps output at 1,200 tokens.
   The model has no tools. The Worker checks the returned edits against the original
   text, protected spans, numbers, Latin tokens and rule IDs. Readers select edits to apply.

| Limit | Window |
| --- | --- |
| 6 attempts per network per Cloudflare location | 60 seconds, approximate |
| 1 review per network | 20 seconds |
| 10 reviews per network | Rolling 24 hours |
| 8 reviews across all visitors | Rolling minute |
| 100 reviews across all visitors | Rolling 24 hours |

IPv4 uses the individual address and IPv6 uses the /64 prefix. The quota table stores
only a keyed HMAC of the network and a timestamp. Each reservation attempt clears
entries at least 24 hours old. The Worker does not log or persist review text or
model replies. Provider processing and retention depend on your Fireworks account.

## Before enabling production

- Review [wrangler.json](wrangler.json), including the exact routes and model.
  Keep the loopback preview out of the Worker bundle.
- Create a managed Turnstile widget for both hostnames. Set the four bindings below
  through [Cloudflare Secrets](https://developers.cloudflare.com/workers/configuration/secrets/).
  Keep values out of Git, static assets, command arguments and logs.
- Use a dedicated Fireworks key with a provider spending cap. Quotas count requests,
  while inference cost depends on the prompt and response.
- From `worker/`, run `wrangler deploy --dry-run` to inspect the bundle. Rebuild after
  skill changes. Before opening access, verify a real challenge, rejected requests and
  rate limiting in the target environment.

| Binding | Value |
| --- | --- |
| `TURNSTILE_SITE_KEY` | Public widget identifier, the only binding returned to the browser |
| `TURNSTILE_SECRET` | Server-side Siteverify credential |
| `FIREWORKS_API_KEY` | Dedicated inference credential |
| `QUOTA_SALT` | Stable random secret, at least 32 characters. Rotating it resets network identities |
