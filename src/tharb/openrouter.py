"""Send requests to OpenRouter with the key in OPENROUTER_API_KEY."""

import json
import os
import time
import urllib.error
import urllib.request

URL = "https://openrouter.ai/api/v1/chat/completions"
ATTEMPTS = 5
RETRY = {402, 429, 500, 502, 503, 504, 524, 529}


def post(body: dict) -> dict:
    request = urllib.request.Request(
        URL,
        data=json.dumps(body, ensure_ascii=False).encode(),
        headers={"Content-Type": "application/json", "Authorization": f"Bearer {os.environ['OPENROUTER_API_KEY']}"},
    )
    for attempt in range(ATTEMPTS):
        last = attempt == ATTEMPTS - 1
        wait = 0.0
        try:
            with urllib.request.urlopen(request, timeout=600) as response:
                return json.load(response)
        except urllib.error.HTTPError as error:
            if error.code not in RETRY or last:
                message = error.read().decode(errors="replace")[:500]
                raise RuntimeError(f"{error.code} from OpenRouter: {message}") from error
            wait = float(error.headers.get("Retry-After") or 0)
        except OSError:
            if last:
                raise
        time.sleep(max(2**attempt, min(wait, 180)))
    raise AssertionError


def answer_schema(schema: dict) -> dict:
    return {"type": "json_schema", "json_schema": {"name": "answer", "strict": True, "schema": schema}}
