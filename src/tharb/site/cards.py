import shutil
import subprocess
import tempfile
from pathlib import Path

from tharb.site.layout import URL, card_line
from tharb.site.text import GUIDE, LANDING, LANGUAGES, STATIC, esc, folder

BROWSERS = (
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Brave Browser.app/Contents/MacOS/Brave Browser",
    "chromium",
    "google-chrome",
)
MOTIFS = {"landing": "weave", "bench": "bench", "rules": "book", "skill": "skill", "story": "weave"}

STYLE = """
html, body, article { width: 1200px; height: 630px; overflow: hidden; margin: 0; padding: 0; }
header { display: flex; align-items: center; justify-content: space-between; padding: 0 68px; height: 148px; }
.brand { font-size: 59px; }
header span { font: 500 36px/1 Jost; }
.band { height: 482px; display: flex; align-items: center; padding: 0 68px; }
.name:lang(ar) { font-size: 94px; line-height: 1.29; font-weight: 600; }
.name:lang(en) { font-size: 91px; line-height: 1.07; }
article:not(.landing) .name { width: 535px; text-wrap: balance; }
.bench .name:lang(ar) { font-size: 87px; }
.rules .name:lang(ar) { font-size: 65px; line-height: 1.4; }
.rules .name:lang(en) { font-size: 75px; line-height: 1.12; }
.story .name:lang(ar) { font-size: 88px; }
.story .name:lang(en) { font-size: 80px; }
.rules .band { background: #e5d7fa; color: var(--ink); }
.bench .band { background: #d4e6e7; color: var(--ink); }
.skill .band { background: #ffceaf; color: var(--ink); }
.motif { width: 562px; position: absolute; inset-inline-end: 25px; top: 50%; transform: translateY(-50%); }
"""


def _card(kind: str, lang: str) -> str:
    name = esc(GUIDE["labels"][lang]["lab"])
    url = URL.split("://")[-1].rstrip("/")
    title = esc(card_line(kind, lang))
    if kind == "landing":
        words = LANDING[lang]
        title = f'{esc(words["headline"])}<br>{esc(words["second"])}<i>.</i>'
    else:
        url += f"/{kind}/" + folder(lang)
    return f"""<!doctype html>
<html lang="{lang}" dir="{"rtl" if lang == "ar" else "ltr"}">
<head><meta charset="utf-8"><link rel="stylesheet" href="booklet.css"><style>{STYLE}</style></head>
<body>
  <article class="{kind}">
    <header>
      <div class="brand"><img class="symbol" src="tharb.svg" alt=""><strong>{name}</strong></div>
      <span dir="ltr">{esc(url)}</span>
    </header>
    <section class="band">
      <h1 class="name">{title}</h1>
      <img class="motif" src="{MOTIFS[kind]}.svg" alt="">
    </section>
  </article>
</body>
</html>
"""


def render(kinds: tuple[str, ...] = tuple(MOTIFS)) -> None:
    browser = next((name for name in BROWSERS if shutil.which(name)), None)
    if browser is None:
        raise SystemExit("rendering the cards needs Chrome, Brave or Chromium")
    with tempfile.TemporaryDirectory() as folder_name:
        work = Path(folder_name)
        shutil.copytree(STATIC, work, dirs_exist_ok=True)
        for kind in kinds:
            for lang in LANGUAGES:
                source = work / f"{kind}-{lang}.html"
                source.write_text(_card(kind, lang), encoding="utf-8")
                subprocess.run(
                    [
                        browser,
                        "--headless=new",
                        "--hide-scrollbars",
                        "--force-device-scale-factor=2",
                        "--window-size=1200,630",
                        "--virtual-time-budget=8000",
                        f"--screenshot={STATIC / 'cards' / f'{kind}-{lang}.jpg'}",
                        source.as_uri(),
                    ],
                    check=True,
                    capture_output=True,
                )
