"""Build the browser checker's data from the same rules as the guide."""

import json
from pathlib import Path

from tharb.site.text import SITE, esc, evidence_text, folder, rule_name, rule_page


def _browser_pattern(pattern: str) -> str:
    # JavaScript's \w and \d match ASCII only, even in Unicode mode.
    word = r"\p{L}\p{N}_"
    return pattern.replace(r"[\w", "[" + word).replace(r"\w", f"[{word}]").replace(r"\d", r"\p{Nd}").replace(r"\"", '"')


def _entry(rule: dict, lang: str) -> dict:
    evidence = None
    if items := rule.get("evidence"):
        text, source = evidence_text(items[0], lang)
        evidence = {"kind": items[0]["kind"], "text": text, "source": source}
    return {
        "id": rule["id"],
        "link": folder(lang) + rule_page(rule["id"]),
        "name": rule_name(rule["id"], lang),
        "title": rule["title"][lang],
        "scope": rule["scope"],
        "patterns": [_browser_pattern(pattern) for pattern in rule["detect"].get("patterns", [])],
        "reason": rule.get("rationale", {}).get(lang),
        "statement": rule["statement"][lang],
        "examples": [[pair["bad"], pair["good"]] for pair in rule["examples"]],
        "evidence": evidence,
    }


def write_data(out: Path, rules: list[dict], lang: str) -> None:
    data = [_entry(rule, lang) for rule in rules]
    (out / f"review-{lang}.json").write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")), "utf-8")


def render(words: dict, up: str, lang: str) -> str:
    template = (SITE / "playground.html").read_text(encoding="utf-8")
    guide = f"{up}rules/{folder(lang)}index.html"
    return template.format(
        guide_url=guide, data=f"{up}rules/review-{lang}.json", **{k: esc(v) for k, v in words.items()}
    )
