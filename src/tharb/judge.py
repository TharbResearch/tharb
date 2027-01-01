"""Find rule violations in Arabic text: uv run python -m tharb.judge "قامت الشركة بإطلاق التحديث" --scope editorial"""

import argparse
import json
import re
from collections import Counter

from tharb import quran
from tharb.openrouter import answer_schema, post
from tharb.rules import in_scope, load, patterns, plain

MODEL = "google/gemini-3.8-flash"
ATTEMPTS = 5

INSTRUCTIONS = """أنت مدقق نحوي وإملائي دقيق للعربية الفصحى. تحكم على النص بالقواعد التالية وحدها. \
تأمّل كل كلمة: موقعها الإعرابي، وعلامة إعرابها، ومطابقتها لما تتعلق به تذكيرًا وتأنيثًا وإفرادًا وتثنية وجمعًا، \
وصورة كتابتها. لا تعدّ مخالفةً إلا ما تنص عليه قاعدة، وما وافق استثناءها فليس مخالفة. \
لكل موضع تذكره اقرأ استثناءات قاعدته، والوجه الجائز فيها، والملاحظة على ما يُعدّ وما لا يُعدّ، \
فإن وافق المقطع شيئًا منها فاجعل excepted صحيحًا، وإلا فاجعله خطأً. \
اذكر كل موضع على حدة ولو تكررت القاعدة. إن صحّ النص فأرجع قائمة فارغة.

القواعد:

{rules}"""

ASK = """النص:
{text}

اذكر كل مخالفة في النص لقاعدة من القواعد أعلاه، ولكل مخالفة: رقم القاعدة، والمقطع المخالف منقولًا \
من النص بحروفه، وصوابه."""

HINTS = """

التقطت الأنماط الآلية هذه المواضع، فاحكم فيها ولا تقتصر عليها: {hints}."""


class JudgeError(RuntimeError):
    pass


def describe(rule: dict) -> str:
    lines = [f"## {rule['id']}: {rule['title']['ar']}", rule["statement"]["ar"]]
    lines += [f"يُستثنى: {exception}" for exception in rule.get("exceptions", [])]
    if "acceptable_arabic" in rule:
        lines.append(f"وجه جائز لا يُعدّ مخالفة: {rule['acceptable_arabic']['ar']}")
    if rule["detect"].get("note"):
        lines.append(f"Note on what is and is not flagged: {rule['detect']['note']}")
    lines += [f"مثال: ✗ {example['bad']} ← ✓ {example['good']}" for example in rule["examples"]]
    return "\n".join(lines)


def _schema(ids: list[str]) -> dict:
    violation = {
        "type": "object",
        "properties": {
            "rule": {"enum": ids},
            "span": {"type": "string"},
            "rewrite": {"type": "string"},
            "excepted": {"type": "boolean"},
        },
        "required": ["rule", "span", "excepted", "rewrite"],
        "additionalProperties": False,
    }
    return {
        "type": "object",
        "properties": {"violations": {"type": "array", "items": violation}},
        "required": ["violations"],
        "additionalProperties": False,
    }


def _overlap(a: str, b: str) -> bool:
    a, b = plain(a), plain(b)
    return a in b or b in a


def _places(text: str, span: str) -> list[tuple[int, int]]:
    needle = plain(span)
    if not needle:
        return []
    return [(m.start(), m.start() + len(needle)) for m in re.finditer(f"(?={re.escape(needle)})", plain(text))]


class Checker:
    def __init__(self, rules: list[dict]) -> None:
        self.rules = [(rule, compiled) for rule in rules if (compiled := patterns(rule))]

    def find(self, text: str, scope: list[str]) -> list[tuple[str, str, int, int]]:
        seen, found = plain(text), []
        for rule, compiled in self.rules:
            if not in_scope(rule, scope):
                continue
            end = -1
            for start, stop in sorted({m.span() for pattern in compiled for m in pattern.finditer(seen)}):
                if start >= end:
                    found.append((rule["id"], seen[start:stop], start, stop))
                end = max(end, stop)
        return found


class Reader:
    def __init__(self, rules: list[dict], model: str) -> None:
        self.rules, self.model = rules, model

    def find(self, text: str, scope: list[str], hits: list[tuple[str, str, int, int]]) -> list[dict]:
        rules = [rule for rule in self.rules if in_scope(rule, scope)]
        if not rules:
            return []
        ids = [rule["id"] for rule in rules]
        ask = ASK.format(text=text)
        if hits:
            ask += HINTS.format(hints="، ".join(f"«{span}» ({rid})" for rid, span, _, _ in hits))
        body = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": INSTRUCTIONS.format(rules="\n\n".join(map(describe, rules)))},
                {"role": "user", "content": ask},
            ],
            "temperature": 0,
            "reasoning": {"effort": "medium"},
            "response_format": answer_schema(_schema(ids)),
            "provider": {"require_parameters": True},
            "max_tokens": 8000,
        }
        for _ in range(ATTEMPTS):
            reply = post(body)
            try:
                violations = json.loads(reply["choices"][0]["message"]["content"] or "").get("violations", [])
            except (json.JSONDecodeError, AttributeError, KeyError, IndexError):
                continue
            seen = plain(text)
            return [
                {"rule": v["rule"], "span": v["span"].strip(), "rewrite": v.get("rewrite", ""), "source": "model"}
                for v in violations
                if v.get("rule") in ids
                and v.get("span", "").strip()
                and plain(v["span"].strip()) in seen
                and not v.get("excepted")
            ]
        raise JudgeError(f"{self.model} gave no usable answer for a text of {len(text)} characters")


def merge(text: str, hits: list[tuple[str, str, int, int]], model: list[dict]) -> list[dict]:
    taken: dict[str, list[tuple[int, int]]] = {}
    counted: dict[str, list[str]] = {}
    times: Counter[tuple[str, str]] = Counter()
    found = []
    for rid, span, start, stop in hits:
        taken.setdefault(rid, []).append((start, stop))
        counted.setdefault(rid, []).append(span)
        found.append({"rule": rid, "span": span, "rewrite": "", "source": "pattern"})
    for finding in model:
        rid, span = finding["rule"], finding["span"]
        if not times[rid, span] and any(_overlap(span, other) for other in counted.get(rid, [])):
            continue
        places = _places(text, span)
        if places:
            free = [(a, b) for a, b in places if not any(a <= d and c <= b for c, d in taken.get(rid, []))]
            if not free:
                continue
            taken.setdefault(rid, []).append(free[0])
        counted.setdefault(rid, []).append(span)
        times[rid, span] += 1
        found.append(finding)
    return found


def outside_quran(text: str, found: list[dict]) -> list[dict]:
    verses = quran.spans(text)

    def quoted(span: str) -> bool:
        start = text.find(span)
        return start >= 0 and any(a <= start and start + len(span) <= b for a, b in verses)

    return [finding for finding in found if not quoted(finding["span"])]


def _agree(a: list[dict], b: list[dict]) -> bool:
    return sorted(f["rule"] for f in a) == sorted(f["rule"] for f in b) and all(
        any(g["rule"] == f["rule"] and _overlap(g["span"], f["span"]) for g in b) for f in a
    )


class Judge:
    def __init__(self, rules: list[dict], model: str = MODEL, votes: int = 3) -> None:
        self.checker, self.reader, self.votes = Checker(rules), Reader(rules, model), votes
        self.name = f"patterns+{model}+vote{votes}"

    def find(self, text: str, scope: list[str]) -> list[dict]:
        hits = self.checker.find(text, scope)
        return outside_quran(text, merge(text, hits, self._majority(text, scope, hits)))

    def _majority(self, text: str, scope: list[str], hits: list[tuple[str, str, int, int]]) -> list[dict]:
        runs = [self.reader.find(text, scope, hits) for _ in range(min(self.votes, 2))]
        if len(runs) == 1 or _agree(*runs):
            return [finding | {"votes": f"{len(runs)}/{len(runs)}"} for finding in runs[0]]
        runs += [self.reader.find(text, scope, hits) for _ in range(self.votes - len(runs))]
        first: dict[tuple[str, str], dict] = {}
        for run in runs:
            for finding in run:
                first.setdefault((finding["rule"], finding["span"]), finding)
        kept = []
        for (rid, span), finding in first.items():
            counts = [sum(f["rule"] == rid and _overlap(f["span"], span) for f in run) for run in runs]
            for occurrence in range(max(counts)):
                votes = sum(count > occurrence for count in counts)
                if votes * 2 > len(runs):
                    kept.append(finding | {"votes": f"{votes}/{len(runs)}"})
        return kept


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("text")
    parser.add_argument("--scope", nargs="+", default=["all"])
    parser.add_argument("--model", default=MODEL)
    parser.add_argument("--votes", type=int, default=3)
    args = parser.parse_args()
    rules = load()
    titles = {rule["id"]: rule["title"]["ar"] for rule in rules}
    for finding in Judge(rules, args.model, args.votes).find(args.text, args.scope):
        print(json.dumps(finding | {"title": titles[finding["rule"]]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
