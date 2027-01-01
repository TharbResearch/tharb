"""Finds in a text the rules with a fixed wording and the marks of machine writing."""

from __future__ import annotations

import argparse
import json
import re
import unicodedata
from dataclasses import dataclass
from functools import cache
from pathlib import Path

import fixing
import tells

DATA = Path(__file__).resolve().parents[1] / "data"
VOWEL_MARKS = re.compile("[\u0610-\u061a\u064b-\u065f\u0670\u06d6-\u06ed\u0640]")
DIRECTION_MARKS = dict.fromkeys([0x200E, 0x200F, 0x061C, *range(0x202A, 0x202F), *range(0x2066, 0x206A)])
QUOTED = re.compile(r"«[^»]*»|﴿[^﴾]*﴾")
TAG = re.compile(r"<[a-zA-Z/!][^>]*>")
BLANK = "\ufffc"
SCOPES = ("all", "ui", "editorial", "marketing", "technical", "spoken")
STEPS = {"ui", "technical"}


@cache
def load(name: str):
    return json.loads((DATA / f"{name}.json").read_text(encoding="utf-8"))


def rules() -> dict[str, dict]:
    return {rule["id"]: rule for rule in load("rules")}


def usages() -> dict[str, dict]:
    return {usage["id"]: usage for usage in load("acceptable")}


def marks() -> dict[str, dict]:
    return {mark["rule"]: mark for mark in load("marks").values()}


@cache
def patterns(rid: str) -> tuple[re.Pattern, ...]:
    return tuple(re.compile(pattern) for pattern in rules()[rid]["detect"].get("patterns", []))


def in_scope(rule: dict, scopes: set[str]) -> bool:
    return "all" in rule["scope"] or bool(set(rule["scope"]) & scopes)


def plain(text: str) -> str:
    return VOWEL_MARKS.sub("", unicodedata.normalize("NFC", text))


@dataclass(frozen=True)
class Options:
    scopes: frozenset[str]
    quotes: bool = False
    labels: bool = False
    named: tells.Named = tells.NOBODY


def options(args: argparse.Namespace) -> Options:
    scopes = frozenset(args.scope.split(","))
    if not scopes <= set(SCOPES):
        raise SystemExit(f"unknown scope {args.scope}; choose from {', '.join(SCOPES)}")
    named = tells.Named(tuple(getattr(args, "actor", ())), tuple(getattr(args, "term", ())))
    return Options(scopes, getattr(args, "quotes", False), getattr(args, "labels", False), named)


def visible(text: str, chosen: Options) -> str:
    masks = [TAG, fixing.FENCE, fixing.CODE, fixing.LINK]
    masks += [] if chosen.quotes else [QUOTED]
    masks += [fixing.LABEL] if chosen.labels else []
    seen = plain(text)
    for mask in masks:
        seen = mask.sub(lambda match: re.sub(r"[^\n]", BLANK, match[0]), seen)
    return seen


def around(line: str, column: int, width: int = 70) -> str:
    line = line.strip()
    if len(line) <= 2 * width:
        return line
    return "…" + line[max(0, column - width) : column + width].strip() + "…"


def rule_findings(text: str, chosen: Options) -> list[dict]:
    seen, lines, out = visible(text, chosen), text.split("\n"), []
    for rid, rule in rules().items():
        if not in_scope(rule, chosen.scopes):
            continue
        last = -1
        for start, stop in sorted({match.span() for pattern in patterns(rid) for match in pattern.finditer(seen)}):
            if start >= last:
                line = seen.count("\n", 0, start)
                column = start - (seen.rfind("\n", 0, start) + 1)
                out.append(_finding(rule, line + 1, seen[start:stop], around(lines[line], column)))
            last = max(last, stop)
    return out


def _finding(rule: dict, line: int, matched: str, context: str) -> dict:
    return {
        "rule": rule.get("id") or rule["rule"],
        "severity": rule.get("severity", "mark"),
        "title": rule["title"],
        "statement": rule["statement"],
        "example": rule["examples"][0] if "examples" in rule else None,
        "matched": matched,
        "line": line,
        "context": context,
    }


def _reported(met: dict, chosen: Options, habit: bool) -> list[str]:
    steps = bool(chosen.scopes & STEPS)
    applies = {
        "halves": habit,
        "order_fa": True,
        "fa_result": steps and not met["order_fa"],
        "chain": steps,
        "turn": steps,
        "actor_doer": True,
    }
    return [mark for mark, on in applies.items() if on and met[mark]]


def mark_findings(text: str, chosen: Options) -> list[dict]:
    texts, out = load("marks"), []
    habit = bool(tells.halves_over(text))
    for number, line in enumerate(text.split("\n"), 1):
        for sentence in tells.sentences(line):
            met = tells.marks(sentence, chosen.named)
            out += [
                _finding(texts[mark], number, sentence[:120], sentence[:240]) for mark in _reported(met, chosen, habit)
            ]
            name = chosen.named.term.search(plain(sentence))
            if name:
                out.append(_finding(rules()["TER-004"], number, name[0].strip("ـ"), sentence[:240]))
    if "technical" in chosen.scopes and tells.text_marks(text, chosen.named)["tour_open"]:
        opening = tells.sentences(text)[0]
        number = next(i for i, line in enumerate(text.split("\n"), 1) if opening in line)
        out.append(_finding(texts["tour_open"], number, opening[:120], opening[:240]))
    return out


def findings(text: str, chosen: Options) -> list[dict]:
    text = text.translate(DIRECTION_MARKS)
    return sorted(rule_findings(text, chosen) + mark_findings(text, chosen), key=lambda f: (f["line"], f["rule"]))


def by_rule(found: list[dict]) -> dict[str, list[dict]]:
    grouped: dict[str, list[dict]] = {}
    for finding in found:
        grouped.setdefault(finding["rule"], []).append(finding)
    return grouped
