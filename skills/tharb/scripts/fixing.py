"""What `fix` changes without a reader, and how a rewrite is compared with its original.

A fix is a change with one right form, named by its rule. Quotations, code, link targets and
addresses are never touched, nor bold labels when they are the screen's wording.
"""

from __future__ import annotations

import difflib
import json
import re
from collections import Counter
from dataclasses import dataclass
from itertools import zip_longest
from pathlib import Path
from typing import Callable

import tells

AR = r"ء-ي"

AFTER_WORD = rf"(?![{AR}\w])"

CODE = re.compile(r"`[^`\n]+`")

LINK = re.compile(r"\]\([^)\s]*\)")

URL = re.compile(r"https?://\S+|www\.\S+|\S+@\S+\.\S+")

FENCE = re.compile(r"```.*?(?:```|\Z)|~~~.*?(?:~~~|\Z)", re.DOTALL)

LABEL = re.compile(r"\*\*[^*\n]+?\*\*")

PROSE = {".txt", ".md", ".markdown", ".rst"}

WESTERN = str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789")

MARK = r"[\u064b-\u0652\u0670\u0640]*"


def flex(word: str) -> str:
    return MARK.join(tells.plain(word))


def flexed(pattern: str) -> str:
    parts = re.split(r"(\[(?:\\.|[^\]\\])*\])", pattern)
    return "".join(
        part if part.startswith("[") else re.sub(r"(?<!\\)[ء-ي]{2,}", lambda m: MARK.join(m[0]), part) for part in parts
    )


NUMBER_WORDS = (
    r"\d|[٠-٩]|ثلاث|أربع|خمس|ست|سبع|ثمان|تسع|عشر|بضع|عدة|ساع|دقيق|ثوان|يوم|أيام|ليل|ليال|أسبوع|أسابيع"
    r"|شهر|أشهر|شهور|سن|عام|أعوام"
)

MASDAR = (
    r"(?:ال)?(?:ت[ء-ي]{2}ي[ء-ي]|الت[ء-ي]ا?[ء-ي]{2}|إ[ء-ي]{1,2}ا[ء-ي]|ا[ء-ي]ت[ء-ي]ا[ء-ي]|ان[ء-ي]{2}ا[ء-ي]|است[ء-ي]{1,2}ا[ء-ي]"
    r"|م[ء-ي]ا[ء-ي]{2}ة|(?:حفظ|حذف|دفع|نشر|نسخ|نقل|فتح|بحث|ربط|رفع|دمج|عرض|ضغط|نقر|عمل|عملية)(?![ء-ي]{2}))(?!\w)"
)

JOIN = re.compile(r"،\s*(ولا\s+|و|ف)")


@dataclass(frozen=True)
class Fix:
    rule: str
    pattern: re.Pattern
    rewrite: Callable[[re.Match], str]
    scopes: frozenset = frozenset()
    prose: bool = False


@dataclass(frozen=True)
class Change:
    rule: str
    before: str
    after: str
    line: int


def _fix(
    rule: str,
    pattern: str,
    rewrite: Callable[[re.Match], str],
    scopes: str = "",
    *,
    prose: bool = False,
    loose: bool = True,
) -> Fix:
    return Fix(
        rule,
        re.compile(flexed(pattern) if loose else pattern),
        rewrite,
        frozenset(s for s in scopes.split(",") if s),
        prose,
    )


def _after_means(match: re.Match) -> str:
    head = (
        r"^[وف]?(?:م[^\sء-ي]{0,2}ن|ع[^\sء-ي]{0,2}ب[^\sء-ي]{0,2}ر)\s+(?:خ[^\sء-ي]{0,2}ل[^\sء-ي]{0,2}ا[^\sء-ي]{0,2}ل\s+)?"
    )
    return match["join"] + "ب" + re.sub(head, "", match[0])


def _through(rule: dict) -> list[Fix]:
    first, second = rule["detect"]["patterns"][:2]
    head = r"(?<!\w)[وف]?من\s+خلال\s+"
    if not first.startswith(head) or not second.startswith(r"(?<!\w)(?<!من )عبر\s+"):
        return []
    one = first.replace(head, rf"(?<!\w)(?P<join>[وف]?){flex('من')}\s+{flex('خلال')}\s+(?=", 1) + ")"
    two = second.replace(r"(?<!من )عبر\s+", rf"(?<!من )(?P<join>[وف]?){flex('عبر')}\s+(?=", 1) + ")"
    return [_fix("SYN-005", one, _after_means, loose=False), _fix("SYN-005", two, _after_means, loose=False)]


def _span(match: re.Match) -> str:
    join, number, noun = match["join"], match["number"], tells.plain(match["noun"])
    if noun in SPANS:
        return join + SPANS[noun]
    return join + ("مدد " if number == "ات" else "مدة ") + noun


def _mentioned(match: re.Match) -> str:
    return MENTIONED[match["number"] or ""]


def _punctuation(match: re.Match) -> str:
    return {",": "،", ";": "؛", "?": "؟"}[match[1]]


def _name(match: re.Match) -> str:
    written = match[0][len(match["pre"] or "") :]
    for spaced, name in SPACED:
        if re.fullmatch(spaced, written):
            return (match["pre"] + "ـ" if match["pre"] else "") + tells.OFFICIAL[name]
    return match[0]


def _order(match: re.Match) -> str:
    return ORDERS[tells.plain(match["masdar"])]


def _one(match: re.Match) -> str:
    return ONE[tells.plain(match["noun"])]


def _zero(match: re.Match) -> str:
    return match["space"] + ZERO[tells.plain(match["noun"])]


ORDERS = {
    "إدخال": "أدخل",
    "اختيار": "اختر",
    "إعادة": "أعد",
    "تأكد": "تأكد",
    "انتظار": "انتظر",
    "محاولة": "جرّب",
    "تحقق": "تحقق",
    "ضغط": "اضغط",
    "نقر": "انقر",
    "ملء": "املأ",
    "كتابة": "اكتب",
    "تحديث": "حدّث",
    "مراجعة": "راجع",
    "تواصل": "تواصل",
    "اتصال": "اتصل",
    "تسجيل": "سجّل",
    "إرفاق": "أرفق",
    "رفع": "ارفع",
    "تنزيل": "نزّل",
    "إغلاق": "أغلق",
    "فتح": "افتح",
    "نسخ": "انسخ",
    "حذف": "احذف",
    "تعبئة": "املأ",
    "موافقة": "وافق",
}

SPANS = {
    "العمل": "أوقات العمل",
    "الدوام": "أوقات الدوام",
    "التجريبية": "مدة التجربة",
    "الزمنية": "المدة",
    "الصباحية": "الصباح",
    "المسائية": "المساء",
}

MENTIONED = {"": "السابق", "ة": "السابقة", "ان": "السابقان", "ين": "السابقين", "ات": "السابقات"}

SPACED = sorted(
    ((r"[\s\u0640]*".join(flex(word) for word in key.split()), key) for key in tells.OFFICIAL),
    key=lambda pair: -len(pair[0]),
)

NOUNS = json.loads((Path(__file__).resolve().parents[1] / "data" / "nouns.json").read_text(encoding="utf-8"))
ONE = {tells.plain(form.split()[-1]): forms[1] for forms in NOUNS.values() for form in forms[2:]}
ZERO = {tells.plain(form.split()[-1]): forms[0] for forms in NOUNS.values() for form in forms[2:]}


def fixes(rulebook: list[dict]) -> list[Fix]:
    by_id = {rule["id"]: rule for rule in rulebook}
    nouns = "|".join(flex(noun) for noun in sorted(ONE, key=len, reverse=True))
    labelled = ("الإصدار", "النسخة", "رقم", "الخطوة", "المرحلة", "الفصل", "الصفحة", "البند", "المادة")
    left = "".join(f"(?<!{word} )" for word in labelled) + r"(?<![\d.,٫])(?<![\d٠-٩][-\u2013])"
    names = "|".join(spaced for spaced, _ in SPACED)
    return [
        *(_through(by_id["SYN-005"]) if "SYN-005" in by_id else []),
        _fix("LEX-013", r"(?<![اء]\s)(?<!\w)(?P<join>[وف]?)فوريا(?!\w)", lambda m: m["join"] + "فورًا"),
        _fix("SYN-012", rf"(?<!\w)(?P<join>[وف]?)(?:لمدة|لفترة)\s+(?={NUMBER_WORDS})", lambda m: m["join"]),
        _fix("SYN-012", r"(?<!\w)خلال\s+(?=\d|ساعة|ساعات|دقيقة|دقائق|يوم|أيام|أسبوع|شهر)", lambda _: "في "),
        _fix(
            "SEM-002",
            r"(?<!\w)(?P<join>[وفلب]?)(?:ال)?فتر(?P<number>ة|ات)\s+(?P<noun>العمل|الدوام|الاشتراك|التجربة|الصيانة|الانتظار|الدراسة|التسجيل|الصباح|المساء|الحجز|العرض|الضمان|السماح|الصباحية|المسائية|التجريبية|الزمنية)(?!\w)",
            _span,
        ),
        _fix(
            "LEX-003",
            r"(?<!\w)(?:من\s+الجدير\s+بالذكر\s+(?:أن|أنّ)\s+|تجدر\s+الإشارة\s+إلى\s+(?:أن\s+)?|يرجى\s+العلم\s+(?:بأن|أن)\s+|في\s+الحقيقة\s+والواقع\s+(?:أن\s+|أنّ\s+)?)",
            lambda _: "",
        ),
        _fix("LEX-007", r"في\s+حالة\s+حدوث\s+", lambda _: "إذا حدث "),
        _fix("LEX-007", r"(?<!\w)المذكور(?P<number>ة|ين|ات|ان)?\s+أعلاه", _mentioned),
        _fix("LEX-007", r"في\s+هذه\s+اللحظة\s+الحالية", lambda _: "الآن"),
        _fix("LEX-001", rf"(?<=[{AR}]ك)\s+(?:الخاص|الخاصة)\s+بك{AFTER_WORD}", lambda _: "", loose=False),
        _fix(
            "LEX-001", rf"(?<=[{AR}]كم)\s+(?:الخاص|الخاصان|الخاصين|الخاصة)\s+بكم{AFTER_WORD}", lambda _: "", loose=False
        ),
        _fix("LEX-015", r"(?<!\w)(?P<join>[وف])أضاف\s+قائلا(?=\s|[،:.])", lambda m: m["join"] + "زاد"),
        _fix("LEX-015", r"(?<!\w)(?P<join>[وف])أضافت\s+قائلا(?=\s|[،:.])", lambda m: m["join"] + "زادت"),
        _fix(
            "MIC-002", rf"(?<!\w)[وف]?(?:يرجى|الرجاء)\s+(?:ال)?(?P<masdar>{'|'.join(ORDERS)}){AFTER_WORD}", _order, "ui"
        ),
        _fix("MIC-003", r"\s*بنجاح(?=\s*[.،؛!؟]|\s*$)", lambda _: "", "ui"),
        _fix(
            "MIC-004",
            rf"(?<!\w)(?P<join>[وف]?)فشل(?:(?P<in>\s+في)\s+|(?P<t>ت)?(?=\s+(?:{MASDAR})))",
            lambda m: m["join"] + "تعذّر" + (" " if m["in"] else (m["t"] or "")),
            "ui,technical",
        ),
        _fix("TER-004", rf"(?<![\w{AR}])(?P<pre>[بلك])?(?:{names}){AFTER_WORD}", _name, loose=False),
        _fix("NUM-004", left + rf"[1١]\s+(?P<noun>{nouns}){AFTER_WORD}", _one, loose=False),
        _fix(
            "NUM-006",
            rf"(?m)(^|(?<=[.؟!]))(?P<space>[ \t]*)[0٠]\s+(?P<noun>{nouns}){AFTER_WORD}",
            _zero,
            "ui,technical",
            loose=False,
        ),
        _fix("PUN-001", rf"(?<=[{AR}])[ \t]*([,;?])", _punctuation),
        _fix("PUN-002", r"[ \t]+([،؛؟:])", lambda m: m[1]),
        _fix("PUN-002", r"([،؛])(?=[^\s»\n])", lambda m: m[1] + " "),
        _fix("PUN-004", rf"(?<!\w)و[ \t]+([{AR}])", lambda m: "و" + m[1]),
        _fix(
            "PUN-003",
            r'(?<!=)(?<!": )(?<!":)"([^"\n]*[ء-ي][^"\n]*)"',
            lambda m: "«" + m[1] + "»",
            "ui,editorial,marketing",
            prose=True,
        ),
        _fix("PUN-003", r"“([^”\n]*[ء-ي][^”\n]*)”", lambda m: "«" + m[1] + "»", "ui,editorial,marketing", prose=True),
    ]


def spans(text: str, *, labels: bool = False) -> list[tuple[int, int]]:
    patterns = [FENCE, tells.QUOTE, CODE, LINK, URL] + ([LABEL] if labels else [])
    found = sorted((m.start(), m.end()) for pattern in patterns for m in pattern.finditer(text))
    merged: list[tuple[int, int]] = []
    for start, end in found:
        if merged and start <= merged[-1][1]:
            merged[-1] = (merged[-1][0], max(end, merged[-1][1]))
        else:
            merged.append((start, end))
    return merged


def _free(start: int, end: int, keep: list[tuple[int, int]]) -> bool:
    return not any(start < stop and first < end for first, stop in keep)


def _window(text: str, start: int, end: int, new: str, width: int = 14) -> tuple[str, str]:
    edge = text.find(" ", max(0, start - width), start) + 1 or max(0, start - width)
    return text[edge:end], text[edge:start] + new


def _apply(text: str, fix: Fix, keep: list[tuple[int, int]], changes: list[Change]) -> str:
    edits = [
        (m.start(), m.end(), fix.rewrite(m)) for m in fix.pattern.finditer(text) if _free(m.start(), m.end(), keep)
    ]
    for start, end, new in reversed(edits):
        before, after = _window(text, start, end, new)
        changes.append(Change(fix.rule, before, after, text.count("\n", 0, start) + 1))
        text = text[:start] + new + text[end:]
    return text


def _taken(sentence: str, scopes: set[str]) -> list[tuple[int, str]]:
    if not scopes & {"ui", "technical"}:
        return []
    readers = tells.reader_verbs(sentence)
    out = []
    for join in tells.joins(sentence):
        if join.same or JOIN.match(sentence, join.place) is None:
            continue
        if (
            join.kind != "fa"
            and tells.is_reader(join.verb)
            and not join.marked
            and not tells.continues_list(sentence, join, readers)
        ):
            out.append((join.place, "TELL-TURN"))
    return out


def split(text: str, scopes: set[str], *, labels: bool = False, changes: list[Change] | None = None) -> str:
    lines = text.split("\n")
    base = 0
    keep_all = spans(text, labels=labels)
    for number, line in enumerate(lines):
        keep = [(a - base, b - base) for a, b in keep_all if a < base + len(line) and b > base]
        offset = 0
        edits: list[tuple[int, int, str, str]] = []
        for sentence in tells.sentences(line):
            found = line.find(sentence, offset)
            if found < 0:
                continue
            offset = found + len(sentence)
            for place, rule in _taken(sentence, scopes):
                m = JOIN.match(sentence, place)
                start, end = found + m.start(), found + m.end()
                if _free(start, end, keep):
                    edits.append((start, end, ". " + ("لا " if m[1].startswith("ولا") else ""), rule))
        for start, end, new, rule in reversed(edits):
            if changes is not None:
                edge, far = max(0, start - 28), min(len(line), end + 14)
                changes.append(
                    Change(rule, line[edge:far].strip(), (line[edge:start] + new + line[end:far]).strip(), number + 1)
                )
            line = line[:start] + new + line[end:]
        lines[number] = line
        base += len(line) + 1
    return "\n".join(lines)


def fix_text(
    text: str,
    rulebook: list[dict],
    scopes: set[str],
    *,
    labels: bool = False,
    is_prose: bool = True,
    turn: bool = False,
) -> tuple[str, list[Change]]:
    changes: list[Change] = []
    for fix in fixes(rulebook):
        if (fix.scopes and not fix.scopes & scopes) or (fix.prose and not is_prose):
            continue
        text = _apply(text, fix, spans(text, labels=labels), changes)
    if turn:
        text = split(text, scopes, labels=labels, changes=changes)
    return text, changes


def kept(text: str) -> dict[str, Counter]:
    western = text.translate(WESTERN)
    numbers = Counter(re.findall(r"\d+", western))
    numbers.subtract(Counter(re.findall(rf"(?<![\d.,٫])[10](?=\s+[{AR}])", western)))
    return {
        "number": +numbers,
        "English word": Counter(re.findall(r"[A-Za-z][A-Za-z0-9_.+-]*", text)),
        "bold span": Counter(m[0] for m in LABEL.finditer(text)),
        "link": Counter(m[0] for m in URL.finditer(text)) + Counter(m[0] for m in LINK.finditer(text)),
        "code": Counter(m[0] for m in CODE.finditer(text)),
        "heading": Counter({"heading": len(re.findall(r"(?m)^#+[ \t]\S", text))}),
    }


def paragraphs(text: str) -> int:
    return len(re.findall(r"\n[ \t]*\n", text.rstrip())) + 1 if text.strip() else 0


def verify(before: str, after: str) -> dict[str, object]:
    first, second = kept(before), kept(after)
    lost = [(kind, item) for kind in first for item in (first[kind] - second[kind]).elements()]
    added = [(kind, item) for kind in ("English word", "number") for item in (second[kind] - first[kind]).elements()]
    counts = {kind: (sum(first[kind].values()), sum(second[kind].values())) for kind in first}
    counts["paragraph"] = (paragraphs(before), paragraphs(after))
    return {"lost": lost, "added": added, "counts": counts}


def table(before: str, after: str) -> list[tuple[str, str]]:
    old = [sentence.replace("\n", " ") for sentence in tells.sentences(before)]
    new = [sentence.replace("\n", " ") for sentence in tells.sentences(after)]
    out = []
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, old, new, autojunk=False).get_opcodes():
        if tag == "equal":
            continue
        out += zip_longest(old[i1:i2], new[j1:j2], fillvalue="")
    return out
