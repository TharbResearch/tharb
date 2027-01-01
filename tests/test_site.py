import json
import re
import shutil
import subprocess
import xml.etree.ElementTree as ET
from hashlib import sha256
from html import unescape
from zipfile import ZipFile

import pytest

from tharb.rules import acceptable, load
from tharb.site.build import _private_files, build
from tharb.site.numbers import board
from tharb.site.ranking import comparison
from tharb.site.text import ARTICLE, BENCH, SKILL, count

WRONG_EXAMPLE = re.compile(r'<p class="dont">.*?</p>', re.DOTALL)


@pytest.fixture(scope="module")
def site(tmp_path_factory):
    out = tmp_path_factory.mktemp("site") / "site"
    build(out)
    return out


def html(path):
    return unescape(path.read_text(encoding="utf-8"))


def test_every_rule_and_usage_has_an_entry_in_both_languages(site):
    for folder in (site / "rules", site / "rules" / "en"):
        chapters = "".join(html(page) for page in folder.glob("*.html") if page.name != "log.html")
        assert all(f'<article class="entry" id="{rule["id"]}">' in chapters for rule in load())
        assert all(f'<article class="entry" id="{usage["id"]}">' in html(folder / "log.html") for usage in acceptable())


def test_every_link_leads_somewhere(site):
    ids = {page.resolve(): set(re.findall(r'id="([^"]+)"', html(page))) for page in site.rglob("*.html")}
    for page in ids:
        for target, anchor in re.findall(r'(?:href|src)="([^"#]*)(?:#([^"]+))?"', html(page)):
            if re.match(r"[a-z]+:", target):
                continue
            found = (page.parent / target).resolve() if target else page
            found = found / "index.html" if found.is_dir() else found
            assert found.exists(), (page, target)
            assert not anchor or anchor in ids[found], (page, target, anchor)


def test_project_links_in_every_masthead(site):
    for page in site.rglob("*.html"):
        nav = html(page).split('<nav class="site-nav"', 1)[1].split("</nav>", 1)[0]
        assert re.findall(r'href="(https://[^"]+)" aria-label="([^"]+)"', nav) == [
            ("https://github.com/TharbResearch/tharb", "GitHub"),
            ("https://huggingface.co/TharbResearch", "Hugging Face"),
        ], page


def test_share_images_match_section_and_language(site):
    for page in site.rglob("*.html"):
        parts = page.relative_to(site).parts
        section = parts[0] if parts[0] in {"rules", "bench", "skill", "story"} else "landing"
        lang = "en" if "en" in parts else "ar"
        card = f"rules/cards/{section}-{lang}.jpg"
        version = sha256((site / card).read_bytes()).hexdigest()[:12]
        url = f"https://tharb.ai/{card}?v={version}"
        text = html(page)
        assert f'property="og:image" content="{url}"' in text
        assert f'name="twitter:image" content="{url}"' in text


def test_no_dash_or_dot_separates_words_outside_wrong_examples(site):
    for page in site.rglob("*.html"):
        text = re.sub(r"«[^»]*»", "", WRONG_EXAMPLE.sub("", html(page)))
        assert not re.search("[\u2014\u00b7]", text), page


def test_arabic_counts_agree_with_their_noun():
    assert count(1, "rules", "ar") == "قاعدة واحدة"
    assert count(2, "rules", "ar", accusative=True) == "قاعدتين"
    assert count(7, "rules", "ar") == "7 قواعد"
    assert count(37, "rules", "ar") == "37 قاعدة"


def test_the_landing_links_to_the_whole_article(site):
    for lang, page in (("ar", site / "index.html"), ("en", site / "en" / "index.html")):
        home = html(page)
        assert 'class="story-card"' in home and ARTICLE[lang]["title"] in home
        assert '<article id="story"' not in home and 'class="fixes"' not in home
        article = site / "story" / page.relative_to(site)
        story = re.search(r'<article id="story".*?</article>', html(article), re.DOTALL)[0]
        assert ARTICLE[lang]["title"] in story
        assert ARTICLE[lang]["sections"][-1]["blocks"][-1]["p"].split("}")[-1] in story
        assert not re.search(r"\{\w+\}", story)


def test_the_skill_page_shows_its_pairs(site):
    for lang, page in (("ar", site / "skill" / "index.html"), ("en", site / "skill" / "en" / "index.html")):
        assert all(line in html(page) for pair in SKILL[lang]["pairs"] for line in pair)


def test_each_task_table_is_in_its_own_order():
    models = board(load())["models"]
    tables = re.findall(r'<table class="view (\w+)">(.*?)</table>', comparison(models, BENCH["ar"]), re.DOTALL)
    assert [name for name, _ in tables] == ["all", "write", "translate"]
    for _, table in tables:
        rates = [float(rate) for rate in re.findall(r"<b>([\d.]+)</b>", table)]
        assert len(rates) == len(models)
        assert rates == sorted(rates)


@pytest.mark.skipif(not shutil.which("node"), reason="The browser checker needs a JavaScript runtime")
@pytest.mark.parametrize("lang", ["ar", "en"])
def test_playground_context_and_hamza(site, lang):
    script = r"""
    const assert = require("node:assert/strict");
    const {prepare, check, matchRule} = require("./playground.js");
    const rules = require("./review-" + process.argv[1] + ".json").map(prepare);
    const review = (text, scope = "ui") => check(text, scope, rules).issues;
    const spell = text => check(text, "ui", rules, true).issues.map(i => i.after);
    assert.deepEqual(spell("هاذا لاكن ذالك هاذه أولائك هاؤلاء هاذان"),
        ["هذا","لكن","ذلك","هذه","أولئك","هؤلاء","هذان"]);
    assert.deepEqual(spell("حضرت محاظرة في الجامعه ان شاء الله."), ["محاضرة","الجامعة","إن شاء الله"]);
    assert.deepEqual(spell("الاشعارات والادارة والالكتروني والإستخدام"),
        ["الإشعارات","والإدارة","والإلكتروني","والاستخدام"]);
    assert.deepEqual(spell("زار علي المدرسة وذهب إلى مكتبه. تم حفظ التغييرات بنجاح."), []);
    assert.deepEqual(spell("إنشاء الله للكون. «هاذا»"), []);
    const modelEdit = {before:"الى",after:"إلى",rule:"ORT-004"};
    assert.equal(matchRule(modelEdit,review("ذهب علي الى البيت"),rules).id,"ORT-005");
    const sentence = "مرحبًا سارة،\n\nفي نهاية اليوم سأذهب الى";
    for (const scope of ["ui", "editorial", "technical", "marketing"]) {
        const issues = review(sentence, scope);
        assert.deepEqual(issues.map(i => [i.before, i.after]), [["في نهاية اليوم", null], ["الى", "إلى"]]);
        assert.equal(issues[0].choice.alternative, "في نهاية المطاف");
    }
    assert.equal(review("«في نهاية اليوم سأذهب الى»").length, 0);
    assert.equal(review("سأذهب إلى البيت").length, 0);
    assert.equal(review("والى")[0].after, "وإلى");
    assert.equal(review("اِلَى")[0].after, "إِلَى");
    assert.equal(review("وفِي نِهايةِ اليومِ")[0].choice.alternative, "وفي نهاية المطاف");
    """
    subprocess.run(["node", "-e", script, lang], cwd=site / "rules", check=True)


@pytest.mark.parametrize(("lang", "folder"), [("ar", ""), ("en", "en")])
def test_install_methods_on_landing_and_skill(site, lang, folder):
    for base in (site, site / "skill"):
        page = html(base / folder / "index.html")
        assert SKILL[lang]["chat"] in page
        for key in ("prompt", "chat_prompt"):
            assert f'<code lang="en">{SKILL[key]}</code>' in page
        assert SKILL[lang]["upload"] in page
        assert page.count('skill/tharb.zip" download') == 2
        assert '<bdi>Terminal</bdi>' in page
        assert f'>{SKILL["install"]}</code>' in page
        for agent in ("codex", "claude-code"):
            assert f'{SKILL["install"]} --skill tharb -a {agent}</code>' in page
        for method in ("chatgpt", "claude", "agent", "cli"):
            assert f'aria-controls="setup-{method}"' in page
            assert f'id="setup-{method}"' in page


@pytest.mark.parametrize(("lang", "folder"), [("ar", ""), ("en", "en")])
def test_benchmark_downloads(site, lang, folder):
    page = html(site / "bench" / folder / "index.html")
    links = page.split('class="bench-links">', 1)[1].split("</div>", 1)[0]
    assert 'tharb-bench.csv" download' in links
    assert 'href="https://huggingface.co/datasets/TharbResearch/TharbBench"' in links
    assert BENCH[lang]["dataset"] in links
    assert '<svg aria-hidden="true" fill="currentColor"' in links


def test_skill_archive(site):
    with ZipFile(site / "skill" / "tharb.zip") as archive:
        names = set(archive.namelist())
        assert {"tharb/SKILL.md", "tharb/scripts/tharb.py", "tharb/data/rules.json"} <= names
        assert all(name.startswith("tharb/") and "/." not in name and "__pycache__" not in name for name in names)
        assert archive.testzip() is None


def test_guide_index_links_each_chapter_as_one_row(site):
    for folder in (site / "rules", site / "rules" / "en"):
        index = html(folder / "index.html")
        assert 'class="most"' not in index and 'class="tabs"' not in index
        assert 'class="matches"' in index
        rows = re.findall(r'<li class="chapter">(.*?)</li>', index, re.DOTALL)
        assert len(rows) == len({rule["category"] for rule in load()}) + 1
        for row in rows:
            assert row.count("<a ") == 1 and "<h3>" in row and 'class="count"' in row


@pytest.mark.skipif(not shutil.which("node"), reason="The browser checker needs a JavaScript runtime")
def test_hunspell_in_editor(site):
    script = r"""
    import assert from "node:assert/strict";
    import { readFileSync } from "node:fs";
    import { gunzipSync } from "node:zlib";
    import { createHunspellFromStrings } from "./hunspell/dist/Hunspell.js";
    import { createSpeller } from "./spelling.js";
    import { normalise, check, prepare } from "./playground.js";

    const read = path => readFileSync(path, "utf8");
    const engine = await createHunspellFromStrings(read("hunspell/ar.aff"),
        gunzipSync(readFileSync("hunspell/ar.dic.gz")).toString("utf8"));
    const scan = createSpeller(JSON.parse(read("spelling-ar.json")), engine);
    assert.equal(engine.testSpelling("الدخول"), true);
    assert.equal(engine.testSpelling("الدخزل"), false);
    assert.ok(engine.getSpellingSuggestions("الدخزل").includes("الدخول"));
    for (const lang of ["ar","en"]) {
      const rules = JSON.parse(read("review-"+lang+".json")).map(prepare);
      const spell = (s, only=true) => check(s, "ui", rules, only, scan(normalise(s).plain)).issues;
      const fixes = s => spell(s).map(i=>i.after ?? i.choice.alternative);
      const line = "في المرّة المقبلة التي تسجّلين فيها ألدخول،";
      const context = "أصلحت آلتي. في المرّة المقبلة آلتي تسجّلين فيها الدخول، سنرسل الرمز. هذه آلتي.";
      for (const only of [false,true]) {
        const hits = spell(context, only);
        assert.deepEqual(hits.map(i=>i.before), ["آلتي"]);
        assert.equal(hits[0].start,context.indexOf("آلتي تسج"));
        assert.equal(hits[0].choice.alternative,"التي");
        assert.equal(hits[0].after,null);
      }
      assert.deepEqual(fixes("ألتي إلتي ألذي آلذي ألذين وآللاتي واللذان"),
        ["التي","التي","الذي","الذي","الذين","واللاتي"]);
      assert.deepEqual(fixes("المقبلة ا\u0653لّتي تكتب فيها"), ["الّتي"]);
      assert.deepEqual(fixes("أحضرت آلتي الموسيقية. تعطّلت آلتي. اشتريت آلةً جديدة."), []);
      for (const only of [false,true]) {
        const [issue] = spell(line, only);
        assert.equal(issue.before,"ألدخول");
        assert.equal(issue.id,"ORT-005");
        assert.equal(issue.after,null);
        assert.equal(issue.choice.alternative,"الدخول");
      }
      assert.deepEqual(fixes("ألدُّخول وإلدخول وبألدخول ألجامعه ألبريد ألإلكتروني"),
        ["الدُّخول","والدخول","وبالدخول","الجامعة","البريد","الإلكتروني"]);
      assert.deepEqual(fixes("أنا ألعب وألتقط صورًا في ألبوم ألوانه جميلة. إلهام ألغت الدرس."),[]);
      assert.deepEqual(fixes("ضهرت وللمستحدمين دخزل ملعومات"),["ظهرت","وللمستخدمين","دخول","معلومات"]);
      assert.deepEqual(fixes("«ألدخول» https://site.test/ألدخول @ألدخول"),[]);
      const [unknown] = spell("الدخزل");
      assert.equal(unknown.after,null);
      assert.ok(unknown.choice.options.includes("الدخول"));
      for (const r of rules) {
        for (const [,good] of r.examples) assert.deepEqual(scan(normalise(good).plain), [], good);
      }
    }
    """
    subprocess.run(["node", "--input-type=module", "-e", script], cwd=site / "rules", check=True)


@pytest.mark.skipif(not shutil.which("node"), reason="The browser checker needs a JavaScript runtime")
def test_local_arabic_spelling(site):
    script = r"""
    const assert = require("node:assert/strict");
    const {prepare,check,normalise} = require("./playground.js");
    const rules = require("./review-ar.json").map(prepare);
    const scan = require("./spelling.js").createSpeller(require("./spelling-ar.json"));
    const spell = (s,only=true) => check(s,"ui",rules,only,scan(normalise(s).plain)).issues;
    const fixes = s => spell(s).map(i=>i.after ?? i.choice.alternative);
    const first = rules.find(r=>r.id==="SYN-001");
    assert.equal(first.name,"تراكيب 1");
    assert.equal(first.title,"«تمّ» مع المصدر بدل الفعل");
    assert.equal(first.link,"syn.html#SYN-001");
    assert.deepEqual(fixes("في المرّة المقبله التي تسجّلين فيها الدخول"), ["المقبلة"]);
    assert.deepEqual(fixes("في المرّة المقبلة آلتي تسجّلين فيها الدخول"), ["التي"]);
    assert.deepEqual(fixes("والمقبله بالمقبله للمقبله المُقْبِلَه"), ["والمقبلة","بالمقبلة","للمقبلة","المُقْبِلَة"]);
    assert.deepEqual(fixes("المره القادمه والمرحله التاليه"), ["المرة","القادمة","والمرحلة","التالية"]);
    assert.deepEqual(fixes("الاداره الاملائيه"), ["الإدارة","الإملائية"]);
    assert.deepEqual(fixes("كتباة مرحببا المسخدم التسجبل"), ["كتابة","مرحبا","المستخدم","التسجيل"]);
    assert.deepEqual(fixes("هذه مشكله جديده"), ["مشكلة","جديدة"]);
    assert.deepEqual(fixes("فتح علي كتابه على مكتبه ثم رفع رأسه. المياه باردة. هذا وجه الشبه."), []);
    assert.deepEqual(fixes("«المقبله» https://example.org/المقبله"), []);
    const sample="📝 في المرة المقبله راجع ملعومات الملف.";
    const [spelling,typo] = spell(sample,false);
    assert.equal(sample.slice(spelling.start,spelling.end),"المقبله");
    assert.equal(spelling.after,"المقبلة");
    assert.equal(typo.after,null);
    assert.equal(typo.choice.alternative,"معلومات");
    for (const r of rules) {
      for (const [,good] of r.examples) assert.deepEqual(scan(normalise(good).plain),[],good);
    }
    """
    subprocess.run(["node", "-e", script], cwd=site / "rules", check=True)


def test_private_files_stay_out_of_the_site(tmp_path):
    private = tmp_path / ".env.local"
    private.write_text("test")
    (tmp_path / "linked.txt").symlink_to(private)
    names = [".env.local", ".dev.vars", "signing.key", "linked.txt", "fonts", "booklet.css"]
    assert _private_files(str(tmp_path), names) == set(names[:4])


def test_static_editor_has_no_worker_credentials_or_legacy_notice(site):
    for folder in (site, site / "en"):
        page = html(folder / "index.html")
        assert 'id="samples"' in page
        assert 'id="scope"' not in page
        assert 'id="reviewWithSkill"' in page
        assert "Fireworks" not in page
    script = html(site / "rules" / "playground.js")
    assert "قاعدة آلية" not in script and "automated checks run in your browser" not in script
    for name in ("FIREWORKS_API_KEY", "TURNSTILE_SECRET", "QUOTA_SALT"):
        assert name not in script


@pytest.mark.parametrize(("lang", "source"), [("ar", "[هود: 44]"), ("en", "[Qur'an 11:44]")])
def test_editor_uses_the_guide_quran_text_and_citation(site, lang, source):
    entries = json.loads((site / "rules" / f"review-{lang}.json").read_text(encoding="utf-8"))
    rule = next(r for r in entries if r["id"] == "SYN-001")
    evidence = rule["evidence"]
    guide = html(site / "rules" / rule["link"].split("#")[0])
    assert evidence["kind"] == "quran"
    assert evidence["source"] == source and source in guide
    assert f'<span class="quran" lang="ar" dir="rtl">{evidence["text"]}</span>' in guide


def test_search_discovery(site):
    base = "https://tharb.ai/"
    robots = html(site / "robots.txt")
    assert "Allow: /" in robots and "Disallow: /api/" in robots and f"Sitemap: {base}sitemap.xml" in robots
    urls = [node.text for node in ET.parse(site / "sitemap.xml").findall(".//{*}loc")]
    pages = list(site.rglob("*.html"))
    assert len(set(urls)) == len(urls) == len(pages)
    pairs = {}
    for file in pages:
        markup = file.read_text(encoding="utf-8")
        assert not re.search("noindex|nofollow", markup, re.I)
        url = base + file.relative_to(site).as_posix().removesuffix("index.html").removesuffix(".html")
        assert url in urls and f'<link rel="canonical" href="{url}">' in markup
        assert f'<meta property="og:url" content="{url}">' in markup
        pair = dict(re.findall(r'<link rel="alternate" hreflang="([^"]+)" href="([^"]+)">', markup))
        assert set(pair) == {"en", "ar", "x-default"} and pair["ar"] == pair["x-default"]
        pairs[url] = pair
        data = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', markup)[1])
        node = data["@graph"][-1]
        assert node["url"] == url == pair[node["inLanguage"]]
        if "/story/" in url:
            assert node["@type"] == "Article" and node["datePublished"] == ARTICLE["date"]
            assert node["image"] == re.search(r'<meta property="og:image" content="([^"]+)"', markup)[1]
    for pair in pairs.values():
        assert pairs[pair["ar"]] == pairs[pair["en"]]
    for name in ("llms.txt", "agents.md"):
        links = re.findall(r"\]\((https://tharb.ai/[^)]*)\)", html(site / name))
        assert links
        for link in links:
            target = link.split("#")[0]
            assert target in urls or (site / target.removeprefix(base)).is_file()


@pytest.mark.skipif(not shutil.which("node"), reason="The browser checker needs a JavaScript runtime")
def test_editor_initial_sample_matches_in_the_background(site):
    script = r"""
    const fs = require("node:fs");
    const vm = require("node:vm");
    const assert = require("node:assert/strict");
    const sample = fs.readFileSync("../index.html", "utf8").match(/<textarea[^>]*>([^]*?)<\/textarea>/)[1];
    const { prepare, check } = require("./playground.js");
    const rules = require("./review-ar.json");
    let result;
    const self = { postMessage(value) { result = value; } };
    vm.runInNewContext(fs.readFileSync("playground.js", "utf8"), { self });
    self.onmessage({ data: { rules: structuredClone(rules) } });
    self.onmessage({ data: { text: sample, scope: "ui", hits: [], seq: 7 } });
    const expected = check(sample, "ui", rules.map(prepare)).issues;
    assert.equal(result.seq, 7);
    assert.equal(result.matches[0].id, "SYN-001");
    assert.deepEqual(Array.from(result.matches, m => m.before), expected.map(m => m.before));
    """
    subprocess.run(["node", "-e", script], check=True, cwd=site / "rules")
