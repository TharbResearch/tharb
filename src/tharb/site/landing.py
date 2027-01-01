from tharb.site import playground
from tharb.site.install import DOWNLOAD_ICON, instructions
from tharb.site.layout import page
from tharb.site.text import (
    ARTICLE,
    GO,
    LANDING,
    SKILL,
    count,
    esc,
    fill,
    folder,
    verses,
)

CHART_TOP = 25


def facts(rules: list[dict], stats: dict, logged: list[dict], lang: str) -> dict[str, str]:
    with_patterns = sum(rule["detect"]["kind"] != "judgment" for rule in rules)
    return {
        "rules": count(len(rules), "rules", lang),
        "with_evidence": str(sum("evidence" in rule for rule in rules)),
        "logged": str(len(logged)),
        "models": count(stats["models"], "models", lang),
        "patterns": count(with_patterns, "rules", lang, accusative=True),
    }


def _chart(words: dict) -> str:
    since = ARTICLE["marker_after"]
    bars = []
    for year, value in ARTICLE["chart"]:
        kind = "col after" if year > since else "col"
        marker = ""
        if year == since + 1:
            kind += " first"
            marker = f'<span class="marker">{esc(words["chart_marker"])}</span>'
        bars.append(
            f'<li class="{kind}" style="--v:{value / CHART_TOP:.3f}">{marker}<span class="val">{value:g}%</span>'
            f'<span class="stack"></span><span class="yr">{year}</span></li>'
        )
    label = ", ".join(f"{year}: {value:g}%" for year, value in ARTICLE["chart"])
    return f"""<figure class="chart">
  <figcaption>{esc(words["chart_caption"])}</figcaption>
  <div class="plot" role="img" aria-label="{esc(label)}">
    <ol class="cols" aria-hidden="true">{"".join(bars)}</ol>
  </div>
</figure>"""


def _block(block: dict, words: dict, values: dict[str, str]) -> str:
    kind, value = next(iter(block.items()))
    if kind == "p":
        return f"<p>{verses(fill(value, values))}</p>"
    if kind == "verse":
        halves = "".join(f"<span>{esc(half)}</span>" for half in value)
        return f'<p class="verse" lang="ar" dir="rtl">{halves}</p>'
    if kind == "quote":
        return f'<blockquote class="quote"><p>{esc(value)}</p><cite>{esc(block["cite"])}</cite></blockquote>'
    if kind == "chart":
        return _chart(words)
    return f'<p class="{kind}">{esc(value)}</p>'


def _story(lang: str, values: dict[str, str]) -> str:
    words = ARTICLE[lang]
    parts = []
    for section in words["sections"]:
        inner = "".join(_block(block, words, values) for block in section["blocks"])
        if section.get("band"):
            parts.append(
                f'<section class="band finding" aria-label="{esc(words["chart_caption"])}">'
                f'<div class="band-inner">{inner}</div></section>'
            )
        else:
            parts.append(f'<div class="page article"><section>{inner}</section></div>')
    return f"""<article id="story" aria-labelledby="story-title">
  <header class="article intro">
    <time datetime="{ARTICLE["date"]}">{esc(words["date"])}</time>
    <h1 id="story-title">{esc(words["title"])}</h1>
    <p class="lede">{esc(words["lede"])}</p>
  </header>
  {"".join(parts)}
</article>"""


def _tool(tool: dict, up: str, lang: str, values: dict[str, str]) -> str:
    return (
        f'<li class="product"><h3>{esc(tool["name"])}</h3>'
        f"<p>{fill(tool['text'], values)}</p>"
        f'<a class="product-go" href="{up}{tool["key"]}/{folder(lang)}index.html">{esc(tool["action"])}{GO}</a></li>'
    )


def story_page(rules: list[dict], stats: dict, logged: list[dict], lang: str) -> str:
    article = ARTICLE[lang]
    content = _story(lang, facts(rules, stats, logged, lang))
    return page(
        lang,
        "story/",
        f'<main class="page">{content}</main>',
        title=f"{article['title']} | {LANDING[lang]['title']}",
        share_title=article["title"],
        description=article["lede"],
        card="story",
        kind="story-page",
    )


def render(rules: list[dict], stats: dict, logged: list[dict], lang: str) -> str:
    words, values = LANDING[lang], facts(rules, stats, logged, lang)
    up = "" if lang == "ar" else "../"
    guide = f"{up}rules/{folder(lang)}index.html"
    tools = "".join(_tool(tool, up, lang, values) for tool in words["products"])
    article = ARTICLE[lang]
    content = f"""<section class="band cover manifesto">
  <div class="band-inner">
    <h1 class="name">{esc(words["headline"])} {esc(words["second"])}<i>.</i></h1>
    <p class="mission">{esc(words["mission"])}</p>
    <div class="skill-links actions">
      <a class="cta install-button" href="{up}skill/{folder(lang)}index.html#skill-install">
        {esc(SKILL[lang]["install_title"])}{DOWNLOAD_ICON}
      </a>
      <a class="cta" href="{guide}">{esc(words["browse"])}{GO}</a>
    </div>
  </div>
</section>
<dialog class="install-dialog" aria-labelledby="skill-install">
  <form method="dialog"><button aria-label="{esc(words["dismiss"])}">×</button></form>
  {instructions(lang, up)}
</dialog>
<main class="page stage">
  {playground.render(words["editor"], up, lang)}
  <a id="story" class="story-card" href="{up}story/{folder(lang)}index.html">
    <div>
      <h2>{esc(article["title"])}</h2>
      <p>{esc(article["lede"])}</p>
    </div>
    <span class="skill-links"><span class="cta dark">{esc(words["read_story"])}{GO}</span></span>
  </a>
  <section class="build" aria-labelledby="build-title">
    <h2 id="build-title">{esc(words["build_title"])}</h2>
    <ul class="products">{tools}</ul>
  </section>
  <p class="gloss"><dfn>{esc(words["gloss_word"])}</dfn> {esc(words["gloss"])}</p>
</main>"""
    return page(
        lang,
        "",
        content,
        title="ذرب | Tharb" if lang == "ar" else "Tharb | ذرب",
        share_title=f"{words['title']} | {words['lede']}",
        description=words["description"],
        card="landing",
        kind="landing",
        script="playground.js",
    )
