import json
from collections import Counter, defaultdict

from tharb import bench
from tharb.rules import in_scope
from tharb.score import Scorer


def board(rules: list[dict]) -> dict:
    found = json.loads((bench.RESULTS / "leaderboard.json").read_text(encoding="utf-8"))
    if found["rulebook"] != bench.digest(rules):
        raise RuntimeError("the rules changed after the leaderboard was built: run `python -m tharb.bench` first")
    return found


def rule_stats(rules: list[dict]) -> dict:
    prompts = bench.read(bench.PROMPTS)
    scopes = {prompt["id"]: prompt["scope"] for prompt in prompts}
    scorer = Scorer(rules, scopes)
    applies: dict[str, Counter[str]] = defaultdict(Counter)
    broken: dict[str, Counter[str]] = defaultdict(Counter)
    models = bench.stored()
    outputs, judged = 0, []
    for model, rows in models.items():
        for row in rows:
            judged.append(row["judged"])
            scored = scorer.output(row)
            if scored["failed"]:
                continue
            outputs += 1
            for rule in rules:
                applies[rule["id"]][model] += in_scope(rule, [scopes[row["id"]]])
            for rid in scored["rules"]:
                broken[rid][model] += 1
    since = min(judged)
    return {
        "models": len(models),
        "outputs": outputs,
        "prompts": len(prompts),
        "rules": {
            rule["id"]: _stat(applies[rule["id"]], broken[rule["id"]])
            | {"measured": rule["detect"]["kind"] != "judgment" or rule["added"] <= since}
            for rule in rules
        },
    }


def _stat(applies: Counter[str], broken: Counter[str]) -> dict:
    by_model = [(model, broken[model] / n) for model, n in applies.items() if n]
    return {
        "share": broken.total() / applies.total() if applies.total() else 0.0,
        "applies": applies.total(),
        "models": sum(n > 0 for n in broken.values()),
        "by_model": sorted(by_model, key=lambda item: -item[1]),
    }
