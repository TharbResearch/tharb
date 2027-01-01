"""Recognise quotations from the Qur'an, which are never judged."""

import itertools
import re
import unicodedata
from functools import cache

from tharb.rules import ROOT

SOURCE = ROOT / "data" / "quran" / "quran-simple-clean.txt"
MARKS = re.compile("[\u064b-\u065f\u0670\u0640\u06d6-\u06ed]")
YA = "\u064a"
SKELETON = str.maketrans(
    dict.fromkeys("\u0627\u0623\u0625\u0622\u0671\u0621", "")
    | {"\u0649": YA, "\u0629": "\u0647", "\u0624": "\u0648", "\u0626": YA}
)
WORD = re.compile("[\u0621-\u064a\u0671]+")
OPEN, CLOSE = "\ufd3f", "\ufd3e"
RUN = 3
SHORT = 4


def _tokens(text: str) -> list[tuple[str, int, int]]:
    tokens: list[tuple[str, int, int]] = []
    for match in WORD.finditer(text):
        word = match.group().translate(SKELETON)
        if not word:
            continue
        if tokens and tokens[-1][0] == YA:
            tokens[-1] = (YA + word, tokens[-1][1], match.end())
        else:
            tokens.append((word, match.start(), match.end()))
    return tokens


def _skeleton(text: str) -> list[str]:
    return [word for word, _, _ in _tokens(MARKS.sub("", unicodedata.normalize("NFC", text)))]


def _keys(words: list[str]) -> list[str]:
    if len(words) < RUN:
        return [" ".join(words)] if words else []
    return [" ".join(words[i : i + RUN]) for i in range(len(words) - RUN + 1)]


@cache
def _mushaf() -> frozenset[str]:
    suras: dict[str, list[str]] = {}
    found = set()
    for line in SOURCE.read_text(encoding="utf-8").splitlines():
        if line.startswith("#") or line.count("|") < 2:
            continue
        sura, _, text = line.split("|", 2)
        words = _skeleton(text)
        suras.setdefault(sura, []).extend(words)
        if len(words) <= SHORT:
            found.add(" ".join(words))
    for words in suras.values():
        found.update(_keys(words))
    return frozenset(found)


def contains(text: str) -> bool:
    if OPEN in text or CLOSE in text:
        return True
    words = _skeleton(text)
    found = [key in _mushaf() for key in _keys(words)]
    if len(words) <= SHORT and any(found):
        return True
    return any(a and b for a, b in itertools.pairwise(found))


def spans(text: str) -> list[tuple[int, int]]:
    found = [match.span() for match in re.finditer(f"{OPEN}[^{CLOSE}]*{CLOSE}?", text)]
    if MARKS.sub("", unicodedata.normalize("NFC", text)) != text:
        return found or ([(0, len(text))] if contains(text) else [])
    tokens = _tokens(text)
    words = [word for word, _, _ in tokens]
    hits = [key in _mushaf() for key in _keys(words)]
    for i, hit in enumerate(hits):
        beside = any(hits[max(i - 1, 0) : i]) or any(hits[i + 1 : i + 2])
        if hit and (beside or len(words) <= SHORT):
            found.append((tokens[i][1], tokens[min(i + RUN, len(tokens)) - 1][2]))
    return found
