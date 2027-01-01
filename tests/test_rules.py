import re
from pathlib import Path

from tharb import rules
from tharb.judge import Checker

RULEBOOK = rules.load()
CHECKER = Checker(RULEBOOK)
QUOTED = re.compile(r"«[^»]*»")


def broken(text: str) -> set[str]:
    seen = rules.plain(text)
    return {rule["id"] for rule, patterns in CHECKER.rules if any(p.search(seen) for p in patterns)}


def test_rulebook_is_valid():
    assert rules.check(RULEBOOK) == []


def test_patterns_catch_every_bad_example():
    for rule, _ in CHECKER.rules:
        for example in rule["examples"]:
            assert rule["id"] in broken(example["bad"]), example["bad"]


def test_good_examples_break_no_rule_in_scope():
    by_id = {rule["id"]: rule for rule in RULEBOOK}
    for rule in RULEBOOK:
        for example in rule["examples"]:
            found = {
                rid
                for rid in broken(example["good"])
                if "all" in rule["scope"] or rules.in_scope(by_id[rid], rule["scope"])
            }
            assert not found, (rule["id"], example["good"])


def test_rules_are_written_by_the_rules():
    for rule in RULEBOOK:
        texts = [rule[field]["ar"] for field in ("title", "statement", "rationale") if field in rule]
        for text in texts + rule.get("exceptions", []):
            assert not broken(QUOTED.sub("«»", text)), (rule["id"], text)


def test_correct_arabic_breaks_nothing():
    for line in (Path(__file__).parent / "controls.txt").read_text(encoding="utf-8").splitlines():
        assert not broken(line), line


def test_acceptable_usages_carry_their_evidence():
    ids = {rule["id"] for rule in RULEBOOK if "acceptable_arabic" not in rule}
    for usage in rules.acceptable():
        assert usage["id"] not in ids
        assert all(usage[lang].strip() and usage["title"][lang].strip() for lang in ("ar", "en"))
        assert usage["evidence"], usage["id"]
        for item in usage["evidence"]:
            assert item["text"].strip() and item["source"].strip() and set(item["note"]) == {"ar", "en"}, usage["id"]


def test_no_headline_pattern_condemns_an_acceptable_usage():
    counted = {
        rule["id"]
        for rule in RULEBOOK
        if rules.tier(rule) == "headline"
        and rule["category"] not in ("PUN", "ORT")
        and rules.in_scope(rule, ["editorial"])
    }
    completion_verb = {"SYN-001"}
    for usage in rules.acceptable():
        for item in usage["evidence"]:
            assert not broken(item["text"]) & counted - completion_verb, (usage["id"], item["text"])
