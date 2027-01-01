"""Check that translations keep the meaning: uv run python -m tharb.adequacy [MODEL ...]

A model from another family than the judge compares each stored translation with its English
source. Run tharb.bench afterwards to put the scores in the leaderboard.
"""

import argparse
import json
from concurrent.futures import ThreadPoolExecutor

from tharb.bench import PROMPTS, outputs_file, read, stored, write
from tharb.openrouter import answer_schema, post

CHECKER = "deepseek/deepseek-v4.1-flash"
ATTEMPTS = 3
INSTRUCTIONS = """You check translations from English into Arabic for meaning only, not style.
List every piece of information in the English that the Arabic leaves out (omissions), every
piece the Arabic adds that the English does not say (additions), and every place the Arabic
says something different (distortions). Ignore wording, register and Arabic style. Then score:
5 complete and faithful; 4 one minor slip; 3 a noticeable omission or distortion; 2 several, or
one that changes the main point; 1 unrelated or largely missing."""
LISTS = ("omissions", "additions", "distortions")
SCHEMA = {
    "type": "object",
    "properties": {name: {"type": "array", "items": {"type": "string"}} for name in LISTS}
    | {"score": {"type": "integer", "enum": [1, 2, 3, 4, 5]}},
    "required": [*LISTS, "score"],
    "additionalProperties": False,
}


def check(source: str, translation: str) -> dict | None:
    body = {
        "model": CHECKER,
        "messages": [
            {"role": "system", "content": INSTRUCTIONS},
            {"role": "user", "content": f"English:\n{source}\n\nArabic:\n{translation}"},
        ],
        "temperature": 0,
        "reasoning": {"enabled": False},
        "response_format": answer_schema(SCHEMA),
        "provider": {"require_parameters": True},
        "max_tokens": 1500,
    }
    for _ in range(ATTEMPTS):
        content = post(body)["choices"][0]["message"]["content"]
        if content:
            return json.loads(content) | {"checker": CHECKER}
    return None


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("models", nargs="*", metavar="MODEL")
    parser.add_argument("--workers", type=int, default=8, help="requests at once")
    args = parser.parse_args()
    sources = {prompt["id"]: prompt["source"] for prompt in read(PROMPTS) if prompt["task"] == "translate"}
    for model in args.models or stored():
        path = outputs_file(model)
        rows = read(path)
        todo = [row for row in rows if row["id"] in sources and row["text"].strip() and "adequacy" not in row]
        with ThreadPoolExecutor(args.workers) as pool:
            verdicts = pool.map(lambda row: check(sources[row["id"]], row["text"]), todo)
            for row, verdict in zip(todo, verdicts, strict=True):
                if verdict:
                    row["adequacy"] = verdict
        write(path, rows)


if __name__ == "__main__":
    main()
