import re
import urllib.parse

from tharb.rules import CATEGORIES
from tharb.site.layout import URL, page
from tharb.site.text import (
    GO,
    GUIDE,
    RULE_ID,
    count,
    esc,
    evidence_text,
    folder,
    model_label,
    pair,
    percent,
    rule_name,
    rule_page,
    verses,
)

EXAMPLES_SHOWN = 3
SHARE_ICON = (
    '<svg class="share-icon" viewBox="0 0 16 16" aria-hidden="true">'
    '<path d="M8 10V2.5M5 5.5l3-3 3 3M3.5 8.5v5h9v-5"/></svg>'
)


class Guide:
    def __init__(self, rules: list[dict], stats: dict, logged: list[dict], lang: str) -> None:
        self.rules, self.stats, self.logged, self.lang = rules, stats, logged, lang
        self.t = GUIDE["labels"][lang]
        self.by_id = {rule["id"]: rule for rule in rules}
        self.groups = {code: [rule for rule in rules if rule["category"] == code] for code in CATEGORIES}

    def pages(self) -> dict[str, str]:
        return {"index.html": self._cover(), "log.html": self._log()} | {
            f"{code.lower()}.html": self._chapter(code) for code in CATEGORIES
        }

    def _page(self, filename: str, hero: str, body: str, current: str = "", script: str = "") -> str:
        t = self.t
        words = GUIDE["chapters"][current][self.lang] if current else {"name": "", "intro": t["lede"]}
        tabs = "".join(
            f'<a class="tab" href="{code.lower()}.html"{" aria-current=page" if code == current else ""}>'
            f"{esc(GUIDE['tabs'][code][self.lang])}</a>"
            for code in (*CATEGORIES, "LOG")
        )
        navigation = f'<nav class="tabs" aria-label="{esc(t["chapters"])}">{tabs}</nav>' if current else ""
        content = f"""{hero}
{navigation}
<main class="page">
{body}
</main>"""
        credit = (
            '\n  <p class="credit"><a href="https://tanzil.net" rel="noopener">' + esc(t["quran_credit"]) + "</a></p>"
        )
        return page(
            self.lang,
            f"rules/{filename}",
            content,
            title=f"{words['name']} | {t['title']}" if current else t["title"],
            description=words["intro"],
            card="rules",
            kind="reader" if current else "guide-index",
            credit=credit,
            script=script,
        )

    def _linked(self, text: str) -> str:
        def link(match: re.Match) -> str:
            rid = match[0]
            if rid not in self.by_id:
                return rid
            return f'<a class="ref" href="{rule_page(rid)}">{esc(rule_name(rid, self.lang))}</a>'

        return verses(RULE_ID.sub(link, esc(text)))

    def _evidence(self, items: list[dict]) -> str:
        if not items:
            return ""
        rows = []
        for item in items:
            text, citation = evidence_text(item, self.lang)
            quote, source = esc(text), esc(citation)
            if item["kind"] == "quran":
                quote = verses(quote)
            elif item.get("url"):
                source = f'<a href="{esc(item["url"])}" rel="noopener">{source}</a>'
            rows.append(
                f'<li><blockquote lang="ar" dir="rtl">{quote}</blockquote>'
                f'<p class="source">{source}</p><p class="shows">{esc(item["note"][self.lang])}</p></li>'
            )
        title = esc(self.t["evidence"])
        return f'<section class="aside evidence"><h4>{title}</h4><ol>{"".join(rows)}</ol></section>'

    def _stat(self, rule: dict) -> str:
        t, lang, stat = self.t, self.lang, self.stats["rules"][rule["id"]]
        if not stat["measured"]:
            return f'<div class="stat"><p class="stat-text">{esc(t["stat_new"])}</p></div>'
        if not stat["applies"]:
            return ""
        share, by_model, text = stat["share"], "", t["stat_zero"]
        if share:
            models = count(stat["models"], "models", lang) if lang == "ar" else stat["models"]
            text = t["stat"].format(m=models, total=self.stats["models"], pct=percent(share, lang))
            top = stat["by_model"][0][1]
            rows = "".join(
                f'<li>{model_label(model)}<span class="bar small" aria-hidden="true">'
                f'<span style="inline-size:{100 * value / top:.1f}%"></span></span>'
                f'<span class="num">{esc(percent(value, "en"))}</span></li>'
                for model, value in stat["by_model"]
            )
            by_model = f'<details class="by-model"><summary>{esc(t["by_model"])}</summary><ol>{rows}</ol></details>'
        bar = f'<span class="bar" aria-hidden="true"><span style="inline-size:{100 * share:.1f}%"></span></span>'
        return f'<div class="stat">{bar}<p class="stat-text">{esc(text)}</p>{by_model}</div>'

    def _pairs(self, examples: list[dict]) -> str:
        labels = self.t["dont"], self.t["do"]
        pairs = [pair(example["bad"], example["good"], labels) for example in examples]
        shown, rest = "".join(pairs[:EXAMPLES_SHOWN]), pairs[EXAMPLES_SHOWN:]
        if rest:
            label = esc(self.t["more"].format(n=len(rest)))
            shown += f'<details class="more"><summary>{label}</summary>{"".join(rest)}</details>'
        return shown

    def _entry(self, rule: dict) -> str:
        t, lang, rid = self.t, self.lang, rule["id"]
        tags = [GUIDE["severity"][lang][rule["severity"]]]
        if rule.get("report") in GUIDE["tier"][lang]:
            tags.append(GUIDE["tier"][lang][rule["report"]])
        tags.append(("، " if lang == "ar" else ", ").join(GUIDE["scope"][lang][scope] for scope in rule["scope"]))
        why = exceptions = related = ""
        if "rationale" in rule:
            reason = self._linked(rule["rationale"][lang])
            why = f'<section class="aside"><h4>{esc(t["why"])}</h4><p>{reason}</p></section>'
        if rule.get("exceptions"):
            items = "".join(f'<li lang="ar" dir="rtl">{self._linked(text)}</li>' for text in rule["exceptions"])
            exceptions = (
                f'<section class="aside"><h4>{esc(t["fine"])}</h4><ul class="exceptions">{items}</ul></section>'
            )
        if rule.get("related"):
            links = "".join(f"<li>{self._link(self.by_id[other])}</li>" for other in rule["related"])
            related = f'<nav class="see" aria-label="{esc(t["see"])}"><h4>{esc(t["see"])}</h4><ul>{links}</ul></nav>'
        return f"""<article class="entry" id="{rid}">
  <header class="entry-head">
    <a class="entry-id" href="#{rid}">{esc(rule_name(rid, lang))}</a>
    <ul class="tags">{"".join(f"<li>{esc(tag)}</li>" for tag in tags)}</ul>
    {self._share(rule)}
  </header>
  <h3>{esc(rule["title"][lang])}</h3>
  <p class="statement">{self._linked(rule["statement"][lang])}</p>
  <div class="pairs">{self._pairs(rule["examples"])}</div>
  {why}
  {self._evidence(rule.get("evidence", []))}
  {exceptions}
  {self._stat(rule)}
  {related}
</article>"""

    def _link(self, rule: dict, *, here: bool = False) -> str:
        rid = rule["id"]
        name = f'<span class="ref-name">{esc(rule_name(rid, self.lang))}</span>'
        return f'<a href="{f"#{rid}" if here else rule_page(rid)}">{name} {esc(rule["title"][self.lang])}</a>'

    def _share(self, rule: dict) -> str:
        t, quote = self.t, urllib.parse.quote
        url = f"{URL}rules/{folder(self.lang)}{rule_page(rule['id'])}"
        text = f"{rule['title'][self.lang]} | {t['title']}"
        targets = {
            "x": f"https://x.com/intent/post?text={quote(text)}&url={quote(url)}",
            "whatsapp": f"https://wa.me/?text={quote(text + ' ' + url)}",
            "linkedin": f"https://www.linkedin.com/sharing/share-offsite/?url={quote(url)}",
        }
        links = "".join(
            f'<li><a href="{esc(href)}" target="_blank" rel="noopener">{esc(t["share_to"][name])}</a></li>'
            for name, href in targets.items()
        )
        return (
            f'<details class="share" data-url="{esc(url)}" data-title="{esc(text)}">'
            f"<summary>{SHARE_ICON}<span>{esc(t['share'])}</span></summary>"
            f'<ul class="share-menu">{links}'
            f'<li><button type="button" class="copy" data-done="{esc(t["share_copied"])}">'
            f"{esc(t['share_copy'])}</button></li></ul></details>"
        )

    def _section(self, code: str, items: list[dict], noun: str, entries: str, following: str = "") -> tuple[str, str]:
        t, words = self.t, GUIDE["chapters"][code][self.lang]
        hero = f"""<header class="band chapter-head">
  <div class="band-inner">
    <p class="count">{esc(count(len(items), noun, self.lang))}</p>
    <h1>{esc(words["name"])}</h1>
    <p class="intro">{esc(words["intro"])}</p>
  </div>
</header>"""
        contents = "".join(f"<li>{self._link(item, here=True)}</li>" for item in items)
        body = f"""<nav class="contents" aria-label="{esc(t["contents"])}">
  <h2>{esc(t["contents"])}</h2>
  <ol>{contents}</ol>
</nav>
<div class="entries">{entries}</div>
<nav class="pager">
  <a href="index.html">{esc(t["home"])}</a>{following}
</nav>"""
        return hero, body

    def _chapter(self, code: str) -> str:
        after = CATEGORIES[(CATEGORIES.index(code) + 1) % len(CATEGORIES)]
        name = GUIDE["chapters"][after][self.lang]["name"]
        following = f'\n  <a class="next" href="{after.lower()}.html">{esc(self.t["next"])}: {esc(name)}</a>'
        group = self.groups[code]
        hero, body = self._section(code, group, "rules", "\n".join(map(self._entry, group)), following)
        return self._page(f"{code.lower()}.html", hero, body, code, "share.js")

    def _log(self) -> str:
        entries = "\n".join(
            f"""<article class="entry" id="{usage["id"]}">
  <header class="entry-head">
    <a class="entry-id" href="#{usage["id"]}">{esc(rule_name(usage["id"], self.lang))}</a>
  </header>
  <h3>{esc(usage["title"][self.lang])}</h3>
  <p class="statement">{self._linked(usage[self.lang])}</p>
  {self._evidence(usage["evidence"])}
</article>"""
            for usage in self.logged
        )
        hero, body = self._section("LOG", self.logged, "usages", entries)
        return self._page("log.html", hero, body, "LOG")

    def _row(self, code: str, items: list[dict], noun: str) -> str:
        words = GUIDE["chapters"][code][self.lang]
        return (
            f'<li class="chapter"><a class="chapter-link" href="{code.lower()}.html">'
            f'<div><div class="chapter-title"><h3>{esc(words["name"])}</h3>'
            f'<span class="count">{esc(count(len(items), noun, self.lang))}</span></div>'
            f'<p class="intro">{esc(words["intro"])}</p></div>{GO}</a></li>'
        )

    def _cover(self) -> str:
        t, lang = self.t, self.lang
        rows = "".join(self._row(code, group, "rules") for code, group in self.groups.items())
        rows += self._row("LOG", self.logged, "usages")
        names = "".join(f"<li>{self._link(rule)}</li>" for rule in self.rules)
        legend = "".join(
            f"<div><dt>{esc(item['term'])}</dt><dd>{esc(item['text'])}</dd></div>" for item in GUIDE["legend"][lang]
        )
        hero = f"""<section class="band cover">
  <div class="band-inner">
    <h1>{esc(t["title"])}</h1>
    <p class="lede">{esc(t["lede"])}</p>
  </div>
</section>"""
        body = f"""<section class="toc" aria-labelledby="toc-title">
  <h2 id="toc-title">{esc(t["chapters"])}</h2>
  <ol class="chapters">{rows}</ol>
  <ol class="matches" hidden>{names}</ol>
</section>
<section class="legend" aria-labelledby="legend-title">
  <h2 id="legend-title">{esc(t["how"])}</h2>
  <dl>{legend}</dl>
</section>"""
        return self._page("index.html", hero, body)


def stat_note(stats: dict, lang: str) -> str:
    return GUIDE["stat_note"][lang].format(
        outputs=f"{stats['outputs']:,}", models=stats["models"], prompts=stats["prompts"]
    )
