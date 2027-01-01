from tharb.site.install import instructions
from tharb.site.landing import facts
from tharb.site.layout import page
from tharb.site.text import GO, GUIDE, SKILL, esc, fill, folder, pair


def render(rules: list[dict], stats: dict, logged: list[dict], lang: str) -> str:
    words, values = SKILL[lang], facts(rules, stats, logged, lang)
    up, here = "../" if lang == "ar" else "../../", folder(lang)
    carries = "".join(f"<li>{fill(line, values)}</li>" for line in words["carries"])
    steps = "".join(f"<li>{esc(line)}</li>" for line in words["how"])
    pairs = "".join(pair(bad, good, (words["common"], words["aim"])) for bad, good in words["pairs"])
    content = f"""<section class="band cover article-head">
  <div class="band-inner">
    <h1>{esc(words["title"])}</h1>
    <p class="lede">{esc(words["lede"])}</p>
  </div>
</section>
<main>
<div class="page skill-body">
  {instructions(lang, up)}
  <p class="note">{esc(words["licence"])}</p>
  <section aria-labelledby="skill-carries">
    <h2 id="skill-carries">{esc(words["carries_title"])}</h2>
    <ul class="skill-list">{carries}</ul>
  </section>
  <section aria-labelledby="skill-how">
    <h2 id="skill-how">{esc(words["how_title"])}</h2>
    <ol class="skill-steps">{steps}</ol>
  </section>
  <section aria-labelledby="skill-pairs">
    <h2 id="skill-pairs">{esc(words["pairs_title"])}</h2>
    <p class="note">{esc(words["pairs_note"])}</p>
    <div class="pairs">{pairs}</div>
  </section>
  <nav class="invite" aria-label="{esc(words["close"])}">
    <p>{esc(words["close"])}</p>
    <div class="skill-links">
      <a class="cta dark" href="{up}rules/{here}index.html">{esc(words["guide"])}{GO}</a>
      <a class="cta" href="{up}bench/{here}">{esc(words["bench"])}{GO}</a>
    </div>
  </nav>
</div>
</main>"""
    return page(
        lang,
        "skill/",
        content,
        title=f"{words['title']} | {GUIDE['labels'][lang]['lab']}",
        share_title=words["title"],
        description=words["lede"],
        card="landing",
        kind="skill-page",
    )
