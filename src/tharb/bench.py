"""Benchmark models on Arabic: uv run python -m tharb.bench [MODEL ...]

Each MODEL is an OpenRouter id. It answers every prompt once, and the answers are judged and
stored in results/outputs. With no MODEL, only the leaderboard is rebuilt from what is stored.
"""

import argparse
import hashlib
import json
import re
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from tharb import charts
from tharb.judge import Judge, JudgeError
from tharb.openrouter import post
from tharb.rules import ROOT, load
from tharb.score import Scorer, compare, summary

PROMPTS = ROOT / "data" / "prompts.jsonl"
RESULTS = ROOT / "results"
CANARY = (ROOT / "CANARY").read_text(encoding="utf-8").splitlines()[0]
BUDGETS = (2500, 8000)
MARKUP = re.compile(r"\*\*|__|^#+\s*|^\s*[-*]\s+", re.MULTILINE)


def read(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def write(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join(json.dumps(row, ensure_ascii=False) + "\n" for row in rows), encoding="utf-8")


def outputs_file(model: str, results: Path = RESULTS) -> Path:
    return results / "outputs" / f"{model.replace('/', '__')}.jsonl"


def stored(results: Path = RESULTS) -> dict[str, list[dict]]:
    return {path.stem.replace("__", "/"): read(path) for path in sorted((results / "outputs").glob("*.jsonl"))}


def digest(rules: list[dict]) -> str:
    lines = "".join(sorted(json.dumps(rule, ensure_ascii=False, sort_keys=True) + "\n" for rule in rules))
    return hashlib.sha256(lines.encode()).hexdigest()[:12]


def generate(model: str, prompt: str) -> dict:
    for budget in BUDGETS:
        reply = post(
            {
                "model": model,
                "messages": [{"role": "user", "content": prompt}],
                "temperature": 0.3,
                "max_tokens": budget,
            }
        )
        choice = reply["choices"][0]
        text = MARKUP.sub("", choice["message"]["content"] or "").strip()
        if text:
            break
    generation = {
        "provider": reply.get("provider"),
        "finish_reason": choice.get("finish_reason"),
        "max_tokens": budget,
        "date": time.strftime("%Y-%m-%d"),
    }
    return {"text": text, "generation": generation}


def run(model: str, prompts: list[dict], judge: Judge, workers: int) -> None:
    path = outputs_file(model)
    done = {row["id"]: row for row in read(path)} if path.exists() else {}

    def answer(prompt: dict) -> dict:
        row = done.get(prompt["id"])
        if row is None:
            row = {key: prompt[key] for key in ("id", "task", "scope")} | generate(model, prompt["prompt"])
        if row.get("judge") == judge.name and "judge_error" not in row:
            return row
        row = {key: value for key, value in row.items() if key != "judge_error"}
        row |= {"judge": judge.name, "judged": time.strftime("%Y-%m-%d"), "findings": []}
        try:
            row["findings"] = judge.find(row["text"], [prompt["scope"]])
        except JudgeError:
            row["judge_error"] = True
        return row

    with ThreadPoolExecutor(workers) as pool:
        write(path, list(pool.map(answer, prompts)))


def _table(header: list[str], rows: list[list[str]]) -> list[str]:
    return ["", *(f"| {' | '.join(row)} |" for row in [header, ["---"] * len(header), *rows])]


def _markdown(board: dict) -> str:
    models = board["models"]
    ranking = [
        [
            str(number),
            f"`{m}`",
            f"{models[m]['headline']:.2f}",
            "{:.2f} to {:.2f}".format(*models[m]["ci95"]),
            "{} to {}".format(*models[m]["rank95"]),
            *(f"{models[m]['by_task'][task]:.2f}" for task in ("write", "translate")),
            *(f"{models[m]['by_tier'][name]:.2f}" for name in ("style", "house")),
            f"{models[m]['clean_outputs']:.0%}",
            str(len(models[m]["failed"])),
            str(models[m]["words"]),
        ]
        for number, tier in enumerate(board["tiers"], 1)
        for m in tier
    ]
    columns = ["Tier", "Model", "Breaks / 100 words", "95% interval", "Rank range", "Writing", "Translation"]
    columns += ["Style", "House", "Texts with no breaks", "Failed", "Words"]
    categories = sorted({category for s in models.values() for category in s["by_category"]})
    split = [
        [
            f"`{m}`",
            *(f"{s['by_source'][source]:.2f}" for source in ("pattern", "model")),
            *(f"{s['by_category'].get(category, 0):.2f}" for category in categories),
        ]
        for m, s in models.items()
    ]
    adequacy = [
        [f"`{m}`", str(a["checked"]), str(a["mean"]), f"{a['inadequate']:.0%}"]
        for m, s in models.items()
        if (a := s["adequacy"])["checked"]
    ]
    lines = ["# Leaderboard", *_table(columns, ranking)]
    lines += ["", "Breaks per 100 words by who found them (headline rules) and by category (all rules):"]
    lines += _table(["Model", "Patterns", "Judge model", *categories], split)
    if adequacy:
        lines += ["", "Meaning kept in translation, from 1 to 5:"]
        lines += _table(["Model", "Translations", "Mean", "3 or less"], adequacy)
    fired = board["rules"] - len(board["never_broken"])
    lines += ["", f"{fired} of {board['rules']} rules were broken at least once. Rulebook `{board['rulebook']}`."]
    return "\n".join(lines) + "\n"


def report(results: Path = RESULTS, prompts_file: Path = PROMPTS) -> str:
    scopes = {prompt["id"]: prompt["scope"] for prompt in read(prompts_file)}
    rules = load()
    scorer = Scorer(rules, scopes)
    per_model = {m: [scorer.output(row) for row in rows if row["id"] in scopes] for m, rows in stored(results).items()}
    stats = compare(per_model)
    broken = {rid for outputs in per_model.values() for output in outputs for rid in output["rules"]}
    board = {
        "canary": CANARY,
        "rulebook": digest(rules),
        "prompts": len(scopes),
        "tiers": stats["tiers"],
        "pairs": stats["pairs"],
        "pairs_separable": stats["pairs_separable"],
        "rules": len(rules),
        "never_broken": sorted({rule["id"] for rule in rules} - broken),
        "models": {
            m: summary(per_model[m]) | {"ci95": stats["ci95"][m], "rank95": stats["rank95"][m]}
            for tier in stats["tiers"]
            for m in tier
        },
    }
    (results / "leaderboard.json").write_text(json.dumps(board, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    markdown = _markdown(board)
    (results / "leaderboard.md").write_text(markdown, encoding="utf-8")
    charts.write(board, results)
    return markdown


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("models", nargs="*", metavar="MODEL")
    parser.add_argument("--votes", type=int, default=3, help="times the judge reads each text")
    parser.add_argument("--workers", type=int, default=8, help="requests at once")
    args = parser.parse_args()
    judge = Judge(load(), votes=args.votes)
    for model in args.models:
        run(model, read(PROMPTS), judge, args.workers)
    print(report())


if __name__ == "__main__":
    main()
