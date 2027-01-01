"""Load and check the rulebook: uv run python -m tharb.rules"""

import json
import re
import unicodedata
from collections import Counter
from collections.abc import Iterator
from pathlib import Path

import yaml
from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parents[2]
RULES = ROOT / "rules"
ACCEPTABLE = ROOT / "acceptable"
SCHEMA = ROOT / "schema" / "rule.schema.json"
MARKS = re.compile("[\u0610-\u061a\u064b-\u065f\u0670\u06d6-\u06ed\u0640]")
CATEGORIES = ("SYN", "LEX", "AGR", "NUM", "PUN", "REG", "MIC", "STY", "TER", "SEM", "ORT")


def tier(rule: dict) -> str:
    return rule.get("report") or ("style" if rule["severity"] == "style" else "headline")


def plain(text: str) -> str:
    return MARKS.sub("", unicodedata.normalize("NFC", text))


def in_scope(rule: dict, scope: list[str]) -> bool:
    return "all" in rule["scope"] or bool(set(rule["scope"]) & set(scope))


def patterns(rule: dict) -> list[re.Pattern]:
    if rule["detect"]["kind"] == "judgment":
        return []
    return [re.compile(pattern) for pattern in rule["detect"].get("patterns", [])]


def load() -> list[dict]:
    return [yaml.safe_load(path.read_text(encoding="utf-8")) for path in sorted(RULES.glob("*/*.yaml"))]


def acceptable() -> list[dict]:
    alone = [yaml.safe_load(path.read_text(encoding="utf-8")) for path in ACCEPTABLE.glob("*.yaml")]
    beside = [
        {"id": rule["id"], "title": rule["title"]} | rule["acceptable_arabic"]
        for rule in load()
        if "acceptable_arabic" in rule
    ]
    return sorted(alone + beside, key=lambda usage: usage["id"])


def check(rules: list[dict]) -> list[str]:
    validator = Draft202012Validator(json.loads(SCHEMA.read_text(encoding="utf-8")))
    ids = Counter(rule["id"] for rule in rules)
    return [problem for rule in rules for problem in _problems(rule, validator, ids)]


def _problems(rule: dict, validator: Draft202012Validator, ids: Counter[str]) -> Iterator[str]:
    rid = rule["id"]
    yield from (f"{rid}: {error.message}" for error in validator.iter_errors(rule))
    if ids[rid] > 1:
        yield f"{rid}: duplicate id"
    if not (RULES / rule["category"] / f"{rid}.yaml").exists():
        yield f"{rid}: file must be rules/{rule['category']}/{rid}.yaml"
    yield from (f"{rid}: unknown related rule {other}" for other in rule.get("related", []) if other not in ids)
    judged = rule["detect"]["kind"] == "judgment"
    for pattern in rule["detect"].get("patterns", []):
        if MARKS.search(pattern):
            yield f"{rid}: pattern {pattern!r} has vowel marks, which are removed before matching"
        try:
            compiled = re.compile(pattern)
        except re.error as error:
            yield f"{rid}: bad pattern {pattern!r}: {error}"
            continue
        yield from (
            f"{rid}: pattern {pattern!r} matches the good example {example['good']!r}"
            for example in rule["examples"]
            if not judged and compiled.search(plain(example["good"]))
        )


def main() -> None:
    rules = load()
    problems = check(rules)
    if problems:
        raise SystemExit("\n".join(problems))
    print(f"{len(rules)} rules and {len(acceptable())} acceptable usages, no problems")


if __name__ == "__main__":
    main()
