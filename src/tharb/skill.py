"""Build the skill's rule pages and data from the rulebook: uv run python -m tharb.skill"""

import json
import re
from pathlib import Path

import yaml

from tharb.rules import CATEGORIES, ROOT, acceptable, load
from tharb.site.text import GUIDE

SKILL = ROOT / "skills" / "tharb"
GROUPS = ROOT / "data" / "skill-groups.yaml"
BLOCK = re.compile(r"(?<=<!-- rules:start -->\n).*?(?=<!-- rules:end -->)", re.DOTALL)
SHORT_EXCEPTION = 70
KEPT = ("id", "category", "title", "severity", "scope", "statement", "rationale", "detect", "examples")


def one_line(text: str) -> str:
    return " / ".join(line.strip() for line in text.splitlines() if line.strip())


def pair_line(rule: dict) -> str:
    pairs = " ".join(f"✗ {one_line(pair['bad'])} ✓ {one_line(pair['good'])}" for pair in rule["examples"])
    signs = [] if rule["scope"] == ["all"] else [f"({', '.join(sorted(rule['scope']))})"]
    if rule["detect"]["kind"] == "judgment":
        signs.append("+")
    exceptions = rule.get("exceptions", [])
    if len(exceptions) == 1 and len(exceptions[0]) <= SHORT_EXCEPTION:
        signs.append(f"allowed: {one_line(exceptions[0])}")
    elif exceptions:
        signs.append("⚑")
    return " ".join([f"- {rule['id']} {pairs}", *signs])


def pairs(rules: list[dict]) -> str:
    by_id = {rule["id"]: rule for rule in rules}
    groups = yaml.safe_load(GROUPS.read_text(encoding="utf-8"))
    placed = [rid for group in groups for rid in group["rules"]]
    if sorted(placed) != sorted(by_id):
        raise ValueError(f"every rule must be in one group of {GROUPS.name}: {sorted(set(placed) ^ set(by_id))}")
    return "\n\n".join(
        f"**{group['title']}.** {group['question']}\n\n" + "\n".join(pair_line(by_id[rid]) for rid in group["rules"])
        for group in groups
    )


def statements(rules: list[dict]) -> str:
    lines = [
        "# The rules in full",
        "",
        "Each rule's statement, then the uses in which its wrong words are right. The examples are in `SKILL.md`;",
        "`python3 scripts/tharb.py rule <id>` adds the reason and the citations.",
    ]
    for category in CATEGORIES:
        lines += ["", f"## {GUIDE['chapters'][category]['ar']['name']} ({category})", ""]
        for rule in rules:
            if rule["category"] == category:
                lines.append(f"- **{rule['id']}** {one_line(rule['statement']['ar'])}")
                lines += [f"  - Allowed: {one_line(exception)}" for exception in rule.get("exceptions", [])]
    return "\n".join(lines) + "\n"


def usages(logged: list[dict]) -> str:
    lines = [
        "# Acceptable Arabic",
        "",
        "Usages often called mistakes, with the evidence that they are sound. Never correct one of them.",
    ]
    for usage in logged:
        lines += ["", f"## {usage['id']}: {usage['title']['ar']}", "", usage["ar"], "", usage["en"], ""]
        for item in usage["evidence"]:
            text = f"﴿{item['text']}﴾" if item["kind"] == "quran" else f"«{item['text']}»"
            lines.append(f"- {one_line(text)} ({one_line(item['source'])}). {one_line(item['note']['ar'])}")
    return "\n".join(lines) + "\n"


def _json(value: object) -> str:
    return json.dumps(value, ensure_ascii=False, indent=1) + "\n"


def built() -> dict[Path, str]:
    rules, logged = load(), acceptable()
    page, filled = BLOCK.subn(lambda _: pairs(rules) + "\n", (SKILL / "SKILL.md").read_text(encoding="utf-8"))
    if filled != 1:
        raise ValueError("SKILL.md must hold one block of rules")
    data = [
        {key: rule[key] for key in KEPT}
        | {"exceptions": rule.get("exceptions", []), "evidence": rule.get("evidence", [])}
        for rule in rules
    ]
    return {
        SKILL / "SKILL.md": page,
        SKILL / "references" / "rules.md": statements(rules),
        SKILL / "references" / "acceptable-arabic.md": usages(logged),
        SKILL / "data" / "rules.json": _json(data),
        SKILL / "data" / "acceptable.json": _json(logged),
    }


def main() -> None:
    for path, text in built().items():
        path.write_text(text, encoding="utf-8")
        print(f"{path.relative_to(ROOT)}: {len(text.encode()):,} bytes")


if __name__ == "__main__":
    main()
