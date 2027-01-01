import shutil
import subprocess
import tempfile
from pathlib import Path

from tharb.site.layout import URL, card_line
from tharb.site.text import GUIDE, LANGUAGES, STATIC, esc, folder

BROWSERS = (
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Brave Browser.app/Contents/MacOS/Brave Browser",
    "chromium",
    "google-chrome",
)
STYLE = """
@font-face { font-family: Alexandria; src: url("fonts/alexandria-arabic.woff2"); font-weight: 100 900; }
@font-face { font-family: Jost; src: url("fonts/jost.woff2"); font-weight: 100 900; }
* { margin: 0; box-sizing: border-box; }
html, body { inline-size: 1200px; block-size: 630px; overflow: hidden; }
body { display: grid; grid-template-columns: 570px 630px; }
body { background: #faf7ef; color: #141414; font-family: Jost, sans-serif; }
.text { display: flex; flex-direction: column; padding: 64px 56px 56px; }
.brand { display: flex; align-items: center; gap: 20px; font-size: 34px; font-weight: 500; }
.brand img { inline-size: 46px; block-size: 46px; }
h1 { margin-block: auto; font-size: 52px; font-weight: 600; line-height: 1.12; }
h1 { letter-spacing: -0.015em; text-wrap: balance; }
.foot { border-block-start: 3px solid #141414; padding-block-start: 26px; }
.foot { font: 500 24px Jost, sans-serif; direction: ltr; }
.art { background: #171717 url("weave.svg") center / contain no-repeat; }
:lang(ar) body { font-family: Alexandria, sans-serif; }
:lang(ar) h1 { font-size: 54px; line-height: 1.45; letter-spacing: 0; }
:lang(ar) .foot { text-align: right; }
"""


def _card(kind: str, lang: str) -> str:
    url = URL.split("://")[-1] + ("" if kind == "landing" else f"{kind}/") + folder(lang)
    return f"""<!doctype html>
<html lang="{lang}" dir="{"rtl" if lang == "ar" else "ltr"}">
<head><meta charset="utf-8"><style>{STYLE}</style></head>
<body>
<div class="text">
  <div class="brand"><img src="tharb.svg" alt="">{esc(GUIDE["labels"][lang]["lab"])}</div>
  <h1>{esc(card_line(kind, lang))}</h1>
  <div class="foot">{esc(url)}</div>
</div>
<div class="art"></div>
</body>
</html>
"""


def render() -> None:
    browser = next((name for name in BROWSERS if shutil.which(name)), None)
    if browser is None:
        raise SystemExit("rendering the cards needs Chrome, Brave or Chromium")
    with tempfile.TemporaryDirectory() as folder_name:
        work = Path(folder_name)
        shutil.copytree(STATIC, work, dirs_exist_ok=True)
        for kind in ("landing", "rules", "bench"):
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
