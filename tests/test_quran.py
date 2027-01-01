import json
import re

import yaml

from tharb import quran
from tharb.judge import outside_quran
from tharb.rules import MARKS, ROOT, acceptable, load

QURAN = ROOT / "data" / "quran"
QUOTE = re.compile(r"﴿([^﴾]*)﴾(?:\s*\[(?:Qur'an (\d+):(\d+)|([^\]:]+): (\d+))\])?")
SURAS = {int(number): sura for number, sura in json.loads((QURAN / "suras.json").read_text(encoding="utf-8")).items()}
NUMBERS = {sura["name"]: number for number, sura in SURAS.items()}
AYAT = {
    (int(sura), int(aya)): text
    for line in (QURAN / "quran-uthmani.txt").read_text(encoding="utf-8").splitlines()
    if line.count("|") == 2 and not line.startswith("#")
    for sura, aya, text in [line.split("|")]
}


def strings(value):
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict | list):
        for inner in value.values() if isinstance(value, dict) else value:
            yield from strings(inner)


def written():
    yield from strings(load())
    yield from strings(acceptable())
    for path in (ROOT / "site" / "text").glob("*.yaml"):
        yield from strings(yaml.safe_load(path.read_text(encoding="utf-8")))


def test_reference_text_is_complete():
    assert len(AYAT) == 6236
    assert all((number, sura["ayas"]) in AYAT for number, sura in SURAS.items())


def test_quotations_are_cited_and_verbatim():
    for text in written():
        for quote, number, aya, name, aya_ar in QUOTE.findall(text):
            place = int(number or NUMBERS[name]), int(aya or aya_ar)
            assert quote in AYAT[place], text


def test_evidence_is_verbatim_at_its_source():
    for holder in [*load(), *acceptable()]:
        for item in holder.get("evidence", []):
            if item["kind"] == "quran":
                name, aya = item["source"].removeprefix("سورة ").rsplit(" ", 1)
                assert item["text"] in AYAT[NUMBERS[name], int(aya)], (holder["id"], item["source"])


def test_verses_are_never_in_plain_quotation_marks():
    mushaf = " ".join(MARKS.sub("", text) for text in AYAT.values())
    for text in written():
        for quote in re.findall("«([^»]+)»", text):
            words = MARKS.sub("", quote).split()
            assert len(words) < 3 or " ".join(words) not in mushaf, quote


def test_verses_are_recognised_and_prose_is_not():
    assert quran.contains("قال إني عبد الله آتاني الكتاب")
    assert quran.contains("يأيها الذين آمنوا")
    assert quran.contains("﴿أفلا تعقلون﴾")
    assert not quran.contains("قامت الشركة بإطلاق تحديث جديد للمنصة")
    assert not quran.contains("يا أحمد أين الكتاب")


def test_nothing_is_reported_inside_a_verse():
    text = "قال تعالى: ﴿وإذا قاموا إلى الصلاة قاموا كسالى﴾، ثم قام الفريق بإجراء دراسة"
    found = [{"span": "قاموا إلى الصلاة"}, {"span": "قام الفريق بإجراء"}]
    assert outside_quran(text, found) == found[1:]
