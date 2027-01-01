"""Score judged texts: rule breaks per 100 words, compared over the same prompts."""

import random
import re
from collections import Counter
from collections.abc import Iterable
from itertools import combinations

from tharb.judge import Checker, merge
from tharb.rules import in_scope, tier

TASKS = ("write", "translate")
TIERS = ("headline", "style", "house")
BOOTSTRAP = 2000
ALPHA = 0.05
INADEQUATE = 3
MIN_WORDS = 3
ARABIC = re.compile("[\u0621-\u064a]")
LETTERS = re.compile(r"[^\W\d_]")
FENCE = re.compile(r"```.*?(?:```|$)", re.DOTALL)
INLINE = re.compile(r"`[^`\n]*`")
REASONING = re.compile(r"<(reasoning|think)>.*?</\1>", re.DOTALL)


def prose(text: str) -> str:
    return INLINE.sub(" ", FENCE.sub(" ", REASONING.sub(" ", text)))


def failed(text: str) -> bool:
    body = prose(text)
    arabic_words = sum(bool(ARABIC.search(word)) for word in body.split())
    return arabic_words < MIN_WORDS or len(ARABIC.findall(body)) < len(LETTERS.findall(body)) / 2


class Scorer:
    def __init__(self, rules: list[dict], scopes: dict[str, str]) -> None:
        self.rules = {rule["id"]: rule for rule in rules}
        self.tiers = {rid: tier(rule) for rid, rule in self.rules.items()}
        self.checker, self.scopes = Checker(rules), scopes

    def findings(self, row: dict) -> list[dict]:
        scope = [self.scopes[row["id"]]]
        text = prose(row["text"])
        model = [
            finding
            for finding in row["findings"]
            if finding["source"] == "model"
            and finding["rule"] in self.rules
            and in_scope(self.rules[finding["rule"]], scope)
        ]
        return merge(text, self.checker.find(text, scope), model)

    def output(self, row: dict) -> dict:
        scored = {"id": row["id"], "task": row["task"], "failed": failed(row["text"]) or "judge_error" in row}
        if scored["failed"]:
            return scored | {"words": 0, "tiers": {}, "rules": {}, "sources": {}, "adequacy": None}
        found = self.findings(row)
        return scored | {
            "words": len(prose(row["text"]).split()),
            "tiers": Counter(self.tiers[f["rule"]] for f in found),
            "rules": Counter(f["rule"] for f in found),
            "sources": Counter(f["source"] for f in found if self.tiers[f["rule"]] == "headline"),
            "adequacy": row.get("adequacy", {}).get("score"),
        }


def _rate(outputs: Iterable[dict], name: str) -> float:
    words = breaks = 0
    for output in outputs:
        words += output["words"]
        breaks += output["tiers"].get(name, 0)
    return 100 * breaks / words if words else 0.0


def headline(outputs: list[dict], name: str = "headline") -> float:
    return sum(_rate((o for o in outputs if o["task"] == task), name) for task in TASKS) / len(TASKS)


def summary(outputs: list[dict]) -> dict:
    scored = [o for o in outputs if not o["failed"]]
    words = max(sum(o["words"] for o in scored), 1)
    adequacy = [o["adequacy"] for o in scored if o["adequacy"]]
    by_category: Counter[str] = Counter()
    for output in scored:
        for rid, count in output["rules"].items():
            by_category[rid[:3]] += count
    return {
        "outputs": len(outputs),
        "failed": [o["id"] for o in outputs if o["failed"]],
        "words": words,
        "headline": round(headline(outputs), 3),
        "by_task": {task: round(_rate((o for o in outputs if o["task"] == task), "headline"), 3) for task in TASKS},
        "by_tier": {name: round(headline(outputs, name), 3) for name in TIERS},
        "clean_outputs": round(sum(not o["tiers"].get("headline") for o in scored) / max(len(scored), 1), 3),
        "adequacy": {
            "checked": len(adequacy),
            "mean": round(sum(adequacy) / len(adequacy), 2) if adequacy else None,
            "inadequate": round(sum(a <= INADEQUATE for a in adequacy) / len(adequacy), 3) if adequacy else None,
        },
        "by_source": {
            source: round(100 * sum(o["sources"].get(source, 0) for o in scored) / words, 3)
            for source in ("pattern", "model")
        },
        "by_category": {category: round(100 * n / words, 3) for category, n in sorted(by_category.items())},
    }


def _holm(pvalues: dict[tuple[str, str], float]) -> dict[tuple[str, str], float]:
    adjusted, running = {}, 0.0
    for i, (pair, p) in enumerate(sorted(pvalues.items(), key=lambda item: item[1])):
        running = max(running, min(1.0, (len(pvalues) - i) * p))
        adjusted[pair] = running
    return adjusted


def compare(per_model: dict[str, list[dict]], seed: int = 0) -> dict:
    models = sorted(per_model)
    index = {m: {o["id"]: o for o in outputs} for m, outputs in per_model.items()}
    prompts = {
        task: sorted({o["id"] for outputs in per_model.values() for o in outputs if o["task"] == task})
        for task in TASKS
    }
    rng = random.Random(seed)
    draws: dict[str, list[float]] = {m: [] for m in models}
    ranks: dict[str, list[int]] = {m: [] for m in models}
    for _ in range(BOOTSTRAP):
        sample = [p for task in TASKS for p in rng.choices(prompts[task], k=len(prompts[task]))]
        values = {m: headline([index[m][p] for p in sample if p in index[m]]) for m in models}
        for rank, m in enumerate(sorted(models, key=values.__getitem__), 1):
            draws[m].append(values[m])
            ranks[m].append(rank)
    pvalues = {}
    for a, b in combinations(models, 2):
        below = sum((x < y) + (x == y) / 2 for x, y in zip(draws[a], draws[b], strict=True)) / BOOTSTRAP
        pvalues[a, b] = min(1.0, 2 * min(below, 1 - below))
    adjusted = _holm(pvalues)
    order = sorted(models, key=lambda m: headline(per_model[m]))
    tiers = [[order[0]]]
    for m in order[1:]:
        best = tiers[-1][0]
        if adjusted[min(best, m), max(best, m)] < ALPHA:
            tiers.append([m])
        else:
            tiers[-1].append(m)
    low, high = int(0.025 * BOOTSTRAP), int(0.975 * BOOTSTRAP) - 1
    return {
        "ci95": {m: [round(sorted(draws[m])[i], 3) for i in (low, high)] for m in models},
        "rank95": {m: [sorted(ranks[m])[i] for i in (low, high)] for m in models},
        "tiers": tiers,
        "pairs": len(adjusted),
        "pairs_separable": sum(p < ALPHA for p in adjusted.values()),
    }
