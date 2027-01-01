from hashlib import sha256

from tharb.site.discovery import URL, metadata
from tharb.site.text import ARTICLE, GO, GUIDE, LANDING, SKILL, STATIC, brand_icon, esc, folder


def card_line(card: str, lang: str) -> str:
    if card == "bench":
        return LANDING[lang]["bench_title"]
    if card == "landing":
        return f"{LANDING[lang]['headline']} {LANDING[lang]['second']}."
    if card == "story":
        return ARTICLE[lang]["title"]
    if card == "skill":
        return SKILL[lang]["title"]
    return GUIDE["labels"][lang]["title"]


def _card_url(card: str, lang: str) -> str:
    path = f"cards/{card}-{lang}.jpg"
    version = sha256((STATIC / path).read_bytes()).hexdigest()[:12]
    return f"{URL}rules/{path}?v={version}"


def _social(title: str, description: str, url: str, card: str, lang: str, image: str, kind: str) -> str:
    lab = GUIDE["labels"][lang]["lab"]
    alt = f"{lab}. {card_line(card, lang)}"
    tags = [
        ("property", "og:type", "article" if kind == "story-page" else "website"),
        ("property", "og:site_name", lab),
        ("property", "og:title", title),
        ("property", "og:description", description),
        ("property", "og:url", url),
        ("property", "og:locale", "ar_SA" if lang == "ar" else "en_GB"),
        ("property", "og:image", image),
        ("property", "og:image:type", "image/jpeg"),
        ("property", "og:image:width", "2400"),
        ("property", "og:image:height", "1260"),
        ("property", "og:image:alt", alt),
        ("name", "twitter:card", "summary_large_image"),
        ("name", "twitter:title", title),
        ("name", "twitter:description", description),
        ("name", "twitter:image", image),
        ("name", "twitter:image:alt", alt),
    ]
    return "\n".join(f'<meta {kind}="{key}" content="{esc(value)}">' for kind, key, value in tags)


def _masthead(lang: str, up: str, filename: str) -> str:
    labels, words = GUIDE["labels"][lang], LANDING[lang]
    here = folder(lang)
    other, switch = ("en", "en/") if lang == "ar" else ("ar", "../")
    home = f"{up}{here}index.html"
    return f"""<header class="masthead">
  <a class="brand" href="{home}">
    <img class="symbol" src="{up}rules/tharb.svg" alt="" width="40" height="40">
    <strong>{esc(labels["lab"])}</strong>
  </a>
  <nav class="site-nav" aria-label="{esc(labels["lab"])}">
    <div class="nav-pages">
      <a class="navlink" href="{up}rules/{here}index.html">{esc(words["nav_rules"])}</a>
      <a href="{up}bench/{here}index.html">{esc(words["nav_bench"])}</a>
      <a href="{up}skill/{here}index.html">{esc(words["nav_skill"])}</a>
      <a href="{up}story/{here}index.html">{esc(words["nav_articles"])}</a>
    </div>
    <div class="nav-tools">
      <a class="nav-icon" href="{GUIDE["repo"]}" aria-label="GitHub" title="GitHub">{brand_icon("github")}</a>
      <a class="nav-icon" href="{GUIDE["huggingface"]}" aria-label="Hugging Face" title="Hugging Face">
        {brand_icon("huggingface")}
      </a>
      <a class="switch" href="{switch}{filename}" lang="{other}" hreflang="{other}">{esc(labels["switch"])}</a>
    </div>
  </nav>
</header>"""


def repo_link(kind: str = "repo") -> str:
    return f'<a class="{kind}" href="{GUIDE["repo"]}" lang="en" rel="noopener">GitHub{GO}</a>'


def _footer(lang: str) -> str:
    labels = GUIDE["labels"][lang]
    before, after = labels["footer"].split("{lemon}")
    lemon = f'<a href="https://lemon.engineering" rel="noopener">{esc(labels["lemon"])}</a>'
    return f"<p>{esc(before)}{lemon}{esc(after)}</p>\n  {repo_link()}"


def page(
    lang: str,
    path: str,
    content: str,
    *,
    title: str,
    description: str,
    card: str,
    kind: str,
    share_title: str = "",
    credit: str = "",
    script: str = "",
) -> str:
    up = "../" * (path.count("/") + (lang == "en"))
    filename = path.rpartition("/")[2] or "index.html"
    image = _card_url(card, lang)
    url, tags = metadata(lang, path, title, description, image)
    loads = f'<script defer src="{up}rules/{script}"></script>\n' if script else ""
    fonts = ["alexandria-arabic", "jost"]
    if kind == "landing":
        fonts.append("noto-sans-arabic-400")
    preload = "\n".join(
        f'<link rel="preload" href="{up}rules/fonts/{font}.woff2" as="font" type="font/woff2" crossorigin>'
        for font in fonts
    )
    extra_style = ""
    if kind == "landing":
        extra_style = (
            f'<link rel="stylesheet" href="{up}rules/playground.css">\n'
            f'<link rel="preload" href="{up}rules/review-{lang}.json" as="fetch" crossorigin>'
        )
    return f"""<!doctype html>
<html lang="{lang}" dir="{"rtl" if lang == "ar" else "ltr"}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(description)}">
{tags}
{_social(share_title or title, description, url, card, lang, image, kind)}
<link rel="icon" href="{up}rules/tharb.svg" type="image/svg+xml">
{preload}
<link rel="stylesheet" href="{up}rules/booklet.css">
{extra_style}
<script defer src="{up}rules/edition.js"></script>
{loads}</head>
<body class="{kind}">
{_masthead(lang, up, filename)}
{content}
<footer class="colophon">
  {_footer(lang)}{credit}
</footer>
</body>
</html>
"""
