import json
import re

import pytest

from tharb import bench
from tharb.judge import Checker
from tharb.rules import load
from tharb.score import compare, failed, prose
from tharb.site import numbers

ANSWER = "أرسلنا رمز تحقق إلى جوالك المسجل لدينا"
LENGTH = re.compile(r"\d+|كلمة|كلمات|سطر|أسطر|فقرة|جملة|جمل")


def test_code_and_leaked_reasoning_are_not_prose():
    text = f"<reasoning>The user wants a short dialog.</reasoning>{ANSWER}\n```html\n<p>x</p>\n```"
    assert prose(text).split() == ANSWER.split()
    assert not failed(text)


def test_empty_and_english_answers_fail():
    assert failed("")
    assert failed(f"Here is the text you asked for, written carefully: {ANSWER[:10]}")


def test_prompts_are_concrete_and_break_no_rule():
    checker = Checker(load())
    for prompt in bench.read(bench.PROMPTS):
        assert prompt["scope"] in {"ui", "editorial", "marketing", "technical", "spoken"}
        if prompt["task"] == "write":
            assert LENGTH.search(prompt["prompt"]), prompt["id"]
            assert not checker.find(prompt["prompt"], ["ui", "editorial", "marketing", "technical", "spoken"])


def test_every_model_answered_every_prompt():
    prompts = [prompt["id"] for prompt in bench.read(bench.PROMPTS)]
    for model, rows in bench.stored().items():
        assert [row["id"] for row in rows] == prompts, model


def test_equal_models_share_a_tier_and_a_worse_one_falls():
    def outputs(breaks):
        return [
            {"id": f"{task}{i}", "task": task, "words": 100, "tiers": {"headline": breaks}}
            for task in ("write", "translate")
            for i in range(10)
        ]

    stats = compare({"a": outputs(1), "b": outputs(1), "c": outputs(5)})
    assert stats["tiers"] == [["a", "b"], ["c"]]


def test_the_digest_follows_the_rules_and_not_their_order():
    rules = load()
    assert bench.digest(rules) == bench.digest(rules[::-1])
    assert bench.digest(rules) != bench.digest(rules[1:])


def test_the_leaderboard_is_built_with_the_current_rules():
    assert numbers.board(load())["rulebook"] == bench.digest(load())
    with pytest.raises(RuntimeError):
        numbers.board(load()[1:])


def test_a_report_scores_stored_answers(tmp_path):
    prompts = tmp_path / "prompts.jsonl"
    bench.write(prompts, [{"id": "W01", "task": "write", "scope": "editorial"}])
    found = {"rule": "AGR-002", "span": "سليم", "rewrite": "", "source": "model"}
    row = {"id": "W01", "task": "write", "text": "نص عربي سليم.", "findings": [found]}
    bench.write(tmp_path / "outputs" / "a__model.jsonl", [row])
    assert "`a/model`" in bench.report(tmp_path, prompts)
    board = json.loads((tmp_path / "leaderboard.json").read_text(encoding="utf-8"))
    assert board["models"]["a/model"]["by_task"]["write"] == pytest.approx(33.333)
