import html
import json
import re
from functools import cache

import yaml

from tharb import quran
from tharb.rules import CATEGORIES, ROOT

SITE = ROOT / "site"
STATIC = SITE / "static"


def _read(name: str) -> dict:
    return yaml.safe_load((SITE / "text" / f"{name}.yaml").read_text(encoding="utf-8"))


GUIDE, LANDING, ARTICLE, BENCH, SKILL, MODELS = map(_read, ("guide", "landing", "article", "bench", "skill", "models"))
LANGUAGES = ("ar", "en")
VERSE = re.compile("\ufd3f[^\ufd3e]*\ufd3e")
RULE_ID = re.compile(rf"\b(?:{'|'.join(CATEGORIES)})-\d{{3}}\b")
PLACEHOLDER = re.compile(r"\{(\w+)\}")
SVG_TITLE = re.compile(r"<title>.*?</title>")
GO = (
    '<svg class="go" viewBox="0 0 16 16" width="16" height="16" aria-hidden="true">'
    '<path d="M2 14L14 2M3 2H14V13"/></svg>'
)
CROSS = '<svg class="mark" viewBox="0 0 16 16" aria-hidden="true"><path d="M4 4l8 8M12 4l-8 8"/></svg>'
TICK = '<svg class="mark" viewBox="0 0 16 16" aria-hidden="true"><path d="M3 8.5l3.2 3L13 4.5"/></svg>'
LOGOS = {
    "anthropic": "anthropic",
    "openai": "openai",
    "google/gemini": "googlegemini",
    "google": "google",
    "deepseek": "deepseek",
    "x-ai": "x",
    "qwen": "qwen",
    "moonshotai": "kimi",
    "mistralai": "mistralai",
    "meta": "meta",
    "z-ai": "zdotai",
}
SURAS = {
    sura["name"]: number
    for number, sura in json.loads((ROOT / "data" / "quran" / "suras.json").read_text(encoding="utf-8")).items()
}


def evidence_text(item: dict, lang: str) -> tuple[str, str]:
    text, source = item["text"], item["source"]
    if item["kind"] != "quran":
        return text, source
    sura, aya = source.removeprefix("سورة ").rsplit(" ", 1)
    citation = f"[{sura}: {aya}]" if lang == "ar" else f"[Qur'an {SURAS[sura]}:{aya}]"
    return f"{quran.OPEN}{text}{quran.CLOSE}", citation


def esc(text: str) -> str:
    return html.escape(text, quote=True)


def fill(template: str, facts: dict[str, str]) -> str:
    return PLACEHOLDER.sub(lambda match: esc(facts[match[1]]), esc(template))


def verses(markup: str) -> str:
    return VERSE.sub(r'<span class="quran" lang="ar" dir="rtl">\g<0></span>', markup)


def count(n: int, noun: str, lang: str, *, accusative: bool = False) -> str:
    forms = GUIDE["counted"][noun][lang]
    if lang == "en":
        return f"{n} {forms[0] if n == 1 else forms[1]}"
    one, two, two_accusative, few, many = forms
    if n == 1:
        return one
    if n == 2:
        return two_accusative if accusative else two
    return f"{n} {few if n <= 10 else many}"


def percent(share: float, lang: str) -> str:
    if 0 < share < 0.005:
        return "أقل من 1%" if lang == "ar" else "under 1%"
    return f"{round(100 * share)}%"


def folder(lang: str) -> str:
    return "" if lang == "ar" else "en/"


def rule_name(rid: str, lang: str) -> str:
    return f"{GUIDE['codes'][rid[:3]]} {int(rid[4:])}" if lang == "ar" else rid


def rule_page(rid: str) -> str:
    return f"{rid[:3].lower()}.html#{rid}"


def model_name(model: str) -> tuple[str, str]:
    name, maker = MODELS.get(model, (model.split("/", 1)[-1], ""))
    return name, maker


@cache
def brand_icon(name: str) -> str:
    svg = (SITE / "icons" / f"{name}.svg").read_text(encoding="utf-8")
    return SVG_TITLE.sub("", svg).replace('role="img"', 'aria-hidden="true" fill="currentColor"', 1)


@cache
def model_label(model: str) -> str:
    slug = next((logo for prefix, logo in LOGOS.items() if model.startswith(prefix)), None)
    if slug:
        svg = SVG_TITLE.sub("", (SITE / "icons" / f"{slug}.svg").read_text(encoding="utf-8"))
        mark = svg.replace('role="img"', 'class="logo" aria-hidden="true" focusable="false" fill="currentColor"', 1)
    else:
        mark = f'<span class="logo tile" aria-hidden="true">{esc(model[:1].upper())}</span>'
    return f'<span class="model" dir="ltr">{mark}<span>{esc(model_name(model)[0])}</span></span>'


def pair(bad: str, good: str, labels: tuple[str, str], after: str = "") -> str:
    return (
        '<div class="pair">'
        f'<p class="dont"><span class="pair-label">{CROSS}{esc(labels[0])}</span>'
        f'<span class="sentence" lang="ar" dir="rtl">{esc(bad)}</span></p>'
        f'<p class="do"><span class="pair-label">{TICK}{esc(labels[1])}</span>'
        f'<span class="sentence" lang="ar" dir="rtl">{esc(good)}</span>{after}</p></div>'
    )
