import importlib.util
import json
import re
import shlex
import subprocess
import sys

import pytest

from tharb.skill import SKILL, built

sys.path.insert(0, str(SKILL / "scripts"))
import fixing
import rulebook
import tells

SPEC = importlib.util.spec_from_file_location("tool", SKILL / "scripts" / "tharb.py")
tool = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(tool)

PAGES = sorted([SKILL / "SKILL.md", *(SKILL / "references").glob("*.md")])
HAND = [page for page in PAGES if page.name not in {"rules.md", "acceptable-arabic.md"}]
EVERY = frozenset(rulebook.SCOPES)


@pytest.fixture
def run(capsys):
    def call(*args):
        status = tool.main(list(args))
        return status, capsys.readouterr().out

    return call


def ids(text, scope="all", **chosen):
    return {f["rule"] for f in rulebook.findings(text, rulebook.Options(frozenset({scope}), **chosen))}


def fixed(text, scope="all", **chosen):
    return fixing.fix_text(text, rulebook.load("rules"), {scope}, **({"labels": False, "turn": False} | chosen))[0]


def hand(page):
    return re.sub(r"<!-- rules:start -->.*?<!-- rules:end -->", "", page.read_text(encoding="utf-8"), flags=re.DOTALL)


def right_cells(page):
    column = None
    for line in hand(page).splitlines():
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")] if line.startswith("|") else []
        if not cells:
            column = None
        elif column is None:
            column = next((i for i, cell in enumerate(cells) if cell.startswith("✓")), -1)
        elif column >= 0 and not set(cells[0]) <= set(":- "):
            yield cells[column].removeprefix("✓ ")


def test_the_built_files_match_the_rulebook():
    for path, text in built().items():
        assert path.read_text(encoding="utf-8") == text, f"run python -m tharb.skill: {path.name} is old"


def test_every_rule_is_on_the_page_once():
    page = (SKILL / "SKILL.md").read_text(encoding="utf-8")
    assert sorted(re.findall(r"^- ([A-Z]{3}-\d{3}) ✗", page, re.M)) == sorted(rulebook.rules())


def test_the_pages_name_only_what_exists():
    known = {**rulebook.rules(), **rulebook.usages(), **rulebook.marks()}
    for page in PAGES:
        text = page.read_text(encoding="utf-8")
        assert set(re.findall(r"\b(?:[A-Z]{3}-\d{3}|TELL-[A-Z]+)\b", text)) <= set(known), page.name
        for target in re.findall(r"\]\(([^)#:]+)\)", text):
            assert (page.parent / target).exists(), (page.name, target)
        for target in re.findall(r"`((?:references|scripts)/[\w./-]+)`", text):
            assert (SKILL / target).exists(), (page.name, target)


def test_the_right_examples_of_the_pages_break_no_rule():
    seen = 0
    for page in HAND:
        for text in [*right_cells(page), *re.findall(r"✓ «([^»]+)»", hand(page))]:
            seen += 1
            found = rulebook.rule_findings(text, rulebook.Options(EVERY, quotes=True))
            assert not found, (page.name, text, [f["rule"] for f in found])
    assert seen > 150


def test_no_separator_dots_or_dashes_in_the_pages():
    for page in HAND:
        assert not re.search("[\u2013\u2014]", hand(page)), page.name
    for script in (SKILL / "scripts").glob("*.py"):
        assert not re.search("[\u2014\u00b7]", script.read_text(encoding="utf-8")), script.name


def test_the_commands_on_the_page_run(run):
    commands = re.findall(r"^python3 scripts/tharb\.py (.+)$", (SKILL / "SKILL.md").read_text(encoding="utf-8"), re.M)
    ready = [c for c in commands if c.split()[0] in {"count", "rule", "list"} or "--text" in c]
    assert len(ready) >= 5
    for command in ready:
        assert run(*shlex.split(command, comments=True))[0] == 0, command


def test_the_tool_runs_from_any_folder(tmp_path):
    script = SKILL / "scripts" / "tharb.py"
    done = subprocess.run([sys.executable, script, "count", "5", "--noun", "ملف"], cwd=tmp_path, capture_output=True)
    assert done.stdout.decode().strip() == "5 ملفات"


def test_scope_quotations_and_labels_decide_what_is_checked():
    assert "MIC-002" in ids("يرجى إدخال الاسم", "ui")
    assert "MIC-002" not in ids("يرجى إدخال الاسم", "marketing")
    assert "ORT-003" not in ids("اكتب «عمود» لا «عامود».")
    assert "ORT-003" in ids("اكتب «عمود» لا «عامود».", quotes=True)
    assert "SYN-001" not in ids("اضغط **تم الحفظ**", labels=True)
    assert "SYN-001" in ids("اضغط **تم الحفظ**")


def test_json_is_checked_string_by_string(run, tmp_path):
    path = tmp_path / "ar.json"
    path.write_text(json.dumps({"save": "تم الحفظ", "deep": {"list": ["أهلًا"]}}, ensure_ascii=False), encoding="utf-8")
    texts = json.loads(run("check", str(path), "--json")[1])["texts"]
    assert [item["text"] for item in texts] == [f"{path}: save", f"{path}: deep.list[0]"]
    assert [f["rule"] for f in texts[0]["findings"]] == ["SYN-001"]


def test_a_finding_names_its_line(run):
    status, out = run("check", "--text", "أهلًا <b>بك</b>\nتم الحفظ.", "--fail")
    assert status == 1
    assert "line 2: «تم الحفظ»" in out
    assert run("check", "--text", "حُفظت التغييرات.", "--fail")[0] == 0


def test_the_marks_of_machine_writing():
    assert "TELL-ORDER" in ids("اضغط تعديل الطلب، فتظهر لك صفحة التعديل.")
    assert "TELL-FA" in ids("يحدّث رابط الكاتالوج نفسه، فتبقى الأسعار محدّثة.", "technical")
    assert "TELL-FA" not in ids("إذا انتهى اشتراكك، فسيُوقَف المتجر.", "technical")
    assert "TELL-JOIN" in ids("اضغط حفظ، فيُحفظ الطلب، وتُرسل رسالة، ويُبلَّغ العميل.", "technical")
    assert "TELL-TURN" in ids("أوقفنا متجرك، وترى فوق لوحة التحكم نافذة مفتوحة.", "ui")
    assert "TELL-TURN" not in ids("تجيب عن الأسئلة من الصفحة نفسها، وتحدد ما يظهر منها.", "ui")
    assert "TELL-TOUR" in ids("في صفحة الشحن تختار الطرق التي تناسبك.", "technical")
    assert "TER-004" in ids("اربط متجرك بهوت جار.")
    named = tells.Named(("المتجر",))
    assert "TELL-ACTOR" in ids("يحفظ المتجر تعديلاتك كل ساعة.", named=named)


def test_two_halves_are_reported_only_as_a_habit():
    half = "نراجع الطلبات كل صباح، ونصحح العناوين."
    assert "TELL-HALVES" not in ids(half)
    assert "TELL-HALVES" in ids("\n".join([half] * 3))
    assert "TELL-HALVES" in ids("\n".join(["نراجع الطلبات كل صباح\u202a ،\u202c\u200fونصحح العناوين."] * 3))


@pytest.mark.parametrize(
    ("text", "scope", "right"),
    [
        ("صالح لمدة 7 أيام. يصلك الرمز خلال 5 دقائق.", "all", "صالح 7 أيام. يصلك الرمز في 5 دقائق."),
        ("انتهت الفترة التجريبية. يصلك الإشعار فوريًا.", "all", "انتهت مدة التجربة. يصلك الإشعار فورًا."),
        ("حفظ, تعديل و حذف؟", "all", "حفظ، تعديل وحذف؟"),
        ("لديك 1 رسائل جديدة.", "technical", "لديك رسالة واحدة جديدة."),
        ("0 طلبات معلّقة.", "technical", "لا طلبات معلّقة."),
        ("فشل في الاتصال بالخادم.", "technical", "تعذّر الاتصال بالخادم."),
        ("اربط متجرك بقوقل ميرشانت سنتر.", "all", "اربط متجرك بـGoogle Merchant Center."),
    ],
)
def test_what_has_one_right_form_is_fixed(text, scope, right):
    assert fixed(text, scope) == right


@pytest.mark.parametrize("text", ["أسباب فشل الرسائل.", "تم حفظ التغييرات.", "لديك 0 طلبات.", "`تم حفظ, ثم`"])
def test_what_needs_a_reader_is_left(text):
    assert fixed(text, "technical") == text


def test_a_turn_is_split_when_asked():
    text = "أوقفنا متجرك، وترى فوق لوحة التحكم نافذة."
    assert fixed(text, "technical") == text
    assert fixed(text, "technical", turn=True) == "أوقفنا متجرك. ترى فوق لوحة التحكم نافذة."


def test_fix_writes_beside_the_file_and_never_over_an_older_copy(run, tmp_path):
    page = tmp_path / "page.md"
    page.write_text("صالح لمدة 7 أيام.\n", encoding="utf-8")
    run("fix", str(page))
    assert (tmp_path / "page.fixed.md").read_text(encoding="utf-8") == "صالح 7 أيام.\n"
    assert page.read_text(encoding="utf-8") == "صالح لمدة 7 أيام.\n"
    with pytest.raises(SystemExit):
        run("fix", str(page))


def test_verify_names_what_a_rewrite_lost():
    before = "عندك 30 يومًا. **تم الحفظ** ثم `npm i`."
    assert fixing.verify(before, before)["lost"] == []
    lost = fixing.verify(before, "عندك 31 يومًا. **حُفظ** ثم `npm i`.")["lost"]
    assert {("number", "30")} <= set(lost)
    assert any(kind == "bold span" for kind, _ in lost)
    assert fixing.verify("لديك 1 رسالة و0 طلبات.", "لديك رسالة واحدة ولا طلبات.")["lost"] == []


def test_changes_sets_the_old_beside_the_new(run, tmp_path):
    old, new = tmp_path / "old.md", tmp_path / "new.md"
    old.write_text("تم حفظ التغييرات أمس.\n", encoding="utf-8")
    new.write_text("حُفظت التغييرات أمس.\n", encoding="utf-8")
    out = run("changes", str(old), str(new))[1]
    assert "| تم حفظ التغييرات أمس. | حُفظت التغييرات أمس. |" in out
    assert "## 1 sentence changed" in out


@pytest.mark.parametrize(
    ("number", "written"),
    [
        (0, "لا ملفات"),
        (1, "ملف واحد"),
        (2, "ملفان"),
        (10, "10 ملفات"),
        (11, "11 ملفًا"),
        (100, "100 ملف"),
        (103, "103 ملفات"),
        (115, "115 ملفًا"),
    ],
)
def test_counted_nouns(number, written):
    assert tool.counted(number, fixing.NOUNS["ملف"]) == written


def test_a_rule_a_usage_and_a_mark_are_printed(run):
    out = run("rule", "syn5", "AGR-005", "tell-order")[1]
    assert "SYN-005" in out
    assert "Acceptable Arabic" in out
    assert "not a rule" in out
    with pytest.raises(SystemExit):
        run("rule", "AGR-999")
