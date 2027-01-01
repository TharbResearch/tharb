import json

import pytest

from tharb import judge

THREE = "قد يحتاج أي شخص إلى مساعدة. وأي شخص آخر قد لا يحتاجها. وطلب أي شخص يدفع الثمن."


def make_rule(rid="SYN-002", patterns=None, **fields):
    detect = {"kind": "pattern", "patterns": patterns} if patterns else {"kind": "judgment"}
    return {
        "id": rid,
        "title": {"ar": "«قام بـ»"},
        "statement": {"ar": "استعمل الفعل نفسه."},
        "severity": "calque",
        "scope": ["all"],
        "detect": detect,
        "examples": [{"bad": "قام بزيارة الموقع", "good": "زار الموقع"}],
    } | fields


def finding(rid, span):
    return {"rule": rid, "span": span, "rewrite": "", "source": "model"}


class Runs:
    def __init__(self, *runs):
        self.runs, self.calls = runs, 0

    def find(self, *_):
        self.calls += 1
        return self.runs[min(self.calls, len(self.runs)) - 1]


def judged(rule, runs, votes=1):
    made = judge.Judge([rule], votes=votes)
    made.reader = Runs(*runs)
    return made


def test_scope_limits_a_rule():
    checker = judge.Checker([make_rule(patterns=["قام"], scope=["ui"])])
    assert checker.find("قام", ["ui"])
    assert not checker.find("قام", ["editorial"])


def test_patterns_count_every_occurrence():
    checker = judge.Checker([make_rule("SYN-001", [r"تم\s+\S+"])])
    found = checker.find("تم إرسال الطلب، ثم تم تحديث الحالة.", ["ui"])
    assert [span for _, span, _, _ in found] == ["تم إرسال", "تم تحديث"]


def test_the_model_sees_the_whole_rule():
    text = judge.describe(
        make_rule(
            exceptions=["«قام» بمعنى نهض."],
            acceptable_arabic={"ar": "«قام بالأمر» صحيح."},
            detect={"kind": "judgment", "note": "A bare «قام» is left alone."},
        )
    )
    for part in ("SYN-002", "زار الموقع", "«قام» بمعنى نهض.", "«قام بالأمر» صحيح.", "A bare «قام» is left alone."):
        assert part in text


def test_excepted_and_invented_findings_are_dropped(monkeypatch):
    violations = [
        {"rule": "SYN-002", "span": "قام بزيارة", "excepted": False, "rewrite": "زار"},
        {"rule": "SYN-002", "span": "قام الرجل", "excepted": True, "rewrite": ""},
        {"rule": "SYN-002", "span": "ليس في النص", "excepted": False, "rewrite": ""},
    ]
    reply = {"choices": [{"message": {"content": json.dumps({"violations": violations})}}]}
    monkeypatch.setattr(judge, "post", lambda _: reply)
    found = judge.Reader([make_rule()], "a-model").find("قام الرجل ثم قام بزيارة الموقع", ["ui"], [])
    assert [f["span"] for f in found] == ["قام بزيارة"]


def test_an_unusable_answer_raises(monkeypatch):
    monkeypatch.setattr(judge, "post", lambda _: {"choices": [{"message": {"content": "{"}}]})
    with pytest.raises(judge.JudgeError):
        judge.Reader([make_rule()], "a-model").find("نص", ["ui"], [])


def test_two_agreeing_runs_end_the_vote():
    made = judged(make_rule(), [[finding("SYN-002", "قام بزيارة")]], votes=3)
    assert [f["votes"] for f in made.find("قام بزيارة الموقع", ["ui"])] == ["2/2"]
    assert made.reader.calls == 2


def test_the_majority_decides():
    a, b = finding("SYN-002", "قام بزيارة"), finding("SYN-002", "أي سؤال")
    text = "قام بزيارة الموقع. أي سؤال؟"
    kept = judged(make_rule(), [[a, b], [a], [a, b]], votes=3).find(text, ["ui"])
    assert [(f["span"], f["votes"]) for f in kept] == [("قام بزيارة", "3/3"), ("أي سؤال", "2/3")]
    kept = judged(make_rule(), [[a, b], [a], [a]], votes=3).find(text, ["ui"])
    assert [f["span"] for f in kept] == ["قام بزيارة"]


@pytest.mark.parametrize(("reported", "counted"), [(2, 2), (3, 3), (5, 3)])
def test_a_repeated_span_counts_once_for_each_place(reported, counted):
    made = judged(make_rule("SYN-014"), [[finding("SYN-014", "أي شخص")] * reported], votes=3)
    assert len(made.find(THREE, ["editorial"])) == counted


def test_a_place_found_by_a_pattern_and_the_model_counts_once():
    made = judged(make_rule("SYN-001", [r"[وف]?تم\s+\S+"]), [[finding("SYN-001", "يتم حذفه")]])
    found = made.find("يتم بيع الموقع، ويتم حذفه بعد 30 يومًا.", ["ui"])
    assert [f["source"] for f in found] == ["pattern", "pattern"]


def test_the_model_adds_what_the_patterns_miss():
    reported = [finding("SYN-005", "من خلال"), finding("SYN-005", "عن طريق")]
    made = judged(make_rule("SYN-005", [r"من\s+خلال"]), [reported])
    found = made.find("استرجع حسابك من خلال الرابط أو عن طريق البريد.", ["ui"])
    assert [f["source"] for f in found] == ["pattern", "model"]
