# /// script
# requires-python = ">=3.11"
# dependencies = ["spylls==0.1.7", "wordfreq==3.1.1"]
# ///
"""Regenerate the browser lexicon with uv run site/lexicon.py [dictionary-directory]."""

import hashlib
import json
import math
import re
import sys
from collections import defaultdict
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.request import urlopen

from spylls.hunspell import Dictionary
from wordfreq import get_frequency_dict

DIGESTS = {
    "ar.aff": "cec30b8621001e49618feb05aec1984c5fcfbf7d2ec309901d5cbf66585217a3",
    "ar.dic": "2a3e5367f61c1583734db9d66734f5603e6be5c2d227cf5c5cd7e4ca586e34fe",
}
BASE = "https://raw.githubusercontent.com/LibreOffice/dictionaries/master/ar/"
ARABIC = re.compile("[ء-غف-ي]{3,18}")
OUTPUT = Path(__file__).parent / "static" / "spelling-ar.json"


def dictionary(folder: Path) -> Dictionary:
    for name, digest in DIGESTS.items():
        path = folder / name
        if not path.exists():
            with urlopen(BASE + name, timeout=60) as response:
                path.write_bytes(response.read())
        if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(f"Unexpected dictionary version: {name}")
    return Dictionary.from_files(str(folder / "ar"))


def build(aya: Dictionary) -> None:
    # Keep common unverified forms as a veto for aggressive typo suggestions.
    # Only dictionary-approved spellings can become correction candidates.
    groups = defaultdict(list)
    ambiguous = []
    for word, frequency in get_frequency_dict("ar", wordlist="large").items():
        score = round(10 * (9 + math.log10(frequency)))
        if score < 24 or not ARABIC.fullmatch(word):
            continue
        valid = aya.lookup(word)
        groups[score if valid else -score].append(word)
        if valid and word.endswith("ة") and aya.lookup(word[:-1] + "ه"):
            ambiguous.append(word)
    data = {
        "source": "Arabic word frequencies adapted from wordfreq 3.1.1 by Robyn Speer. "
        "CC BY-SA 4.0 https://creativecommons.org/licenses/by-sa/4.0/ "
        "See README.md for credits. Spellings checked with Ayaspell via Spylls.",
        "bands": [[score, " ".join(sorted(words))] for score, words in sorted(groups.items())],
        "ambiguous": " ".join(sorted(ambiguous)),
    }
    OUTPUT.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    with TemporaryDirectory() as tmp:
        build(dictionary(Path(sys.argv[1]) if len(sys.argv) > 1 else Path(tmp)))
