"""Shared skill picker for the landing page and the skill guide."""

from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from tharb.rules import ROOT
from tharb.site.text import SITE, SKILL, SVG_TITLE, esc

ICONS = {
    "agent": '<path d="m8 6-6 6 6 6m8-12 6 6-6 6M14 3l-4 18"/>',
    "cli": '<rect x="2" y="4" width="20" height="16" rx="2"/><path d="m6 9 3 3-3 3m6 0h5"/>',
    "copy": '<rect x="8" y="8" width="13" height="13" rx="2"/><path d="M15 5V3H3v12h2"/>',
    "check": '<path d="m4 12 5 5L20 6"/>',
    "download": '<path d="M12 3v12m-5-5 5 5 5-5M3 15v6h18v-6"/>',
}


def _icon(name: str) -> str:
    if name in ("openai", "claude", "github"):
        svg = (SITE / "icons" / f"{name}.svg").read_text(encoding="utf-8")
        return SVG_TITLE.sub("", svg).replace('role="img"', 'aria-hidden="true" fill="currentColor"')
    return (
        '<svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
        f'stroke-width="1.8" stroke-linejoin="round" stroke-linecap="round">{ICONS[name]}</svg>'
    )


DOWNLOAD_ICON = _icon("download")


def write_downloads(out: Path) -> None:
    skill = ROOT / "skills" / "tharb"
    # Package only published skill resources. Keep local files and caches out.
    with ZipFile(out / "tharb.zip", "w") as archive:
        for pattern in ("SKILL.md", "LICENSE", "references/*.md", "scripts/*.py", "data/*.json"):
            for path in sorted(skill.glob(pattern)):
                if path.name.startswith(".") or not path.is_file() or skill not in path.resolve().parents:
                    continue
                info = ZipInfo(path.relative_to(skill.parent).as_posix())
                info.external_attr = 0o100644 << 16
                archive.writestr(info, path.read_bytes(), compress_type=ZIP_DEFLATED)


def _command(content: str, words: dict) -> str:
    label = esc(words["copy"])
    return f"""<div class="skill-code" dir="ltr">
      <code lang="en">{esc(content)}</code>
      <button type="button" hidden data-copied="{esc(words["copied"])}" data-fallback="{esc(words["manual"])}">
        {_icon("copy")}{_icon("check")}<span dir="auto" aria-live="polite">{label}</span>
      </button>
    </div>"""


def instructions(lang: str, up: str) -> str:
    words = SKILL[lang]
    tabs, panels = [], []
    cli = _command(SKILL["install"], words)
    for target in ("Codex", "Claude Code"):
        name = target.lower().replace(" ", "-")
        cli += f'<h4 lang="en">{target}</h4>' + _command(
            f"{SKILL['install']} --skill tharb -a {name}", words
        )
    cli += f'<p class="install-note">{esc(words["requires"])}</p>'
    download = (
        f'<a class="skill-download" href="{up}skill/tharb.zip" download>'
        f'{DOWNLOAD_ICON}{esc(words["download"])}<bdi>tharb.zip</bdi></a>'
    )
    chat = (
        _command(SKILL["chat_prompt"], words)
        + f'<p class="install-note">{esc(words["upload"])}</p>'
        + download
    )
    for key, icon, label, hint, action in (
        ("chatgpt", "openai", "ChatGPT", words["chat"], chat),
        ("claude", "claude", "Claude", words["claude"], download),
        ("agent", "agent", words["agent"], words["paste"], _command(SKILL["prompt"], words)),
        ("cli", "cli", words["terminal"], words["install"], cli),
    ):
        tabs.append(
            f'<button type="button" role="tab" id="via-{key}" aria-controls="setup-{key}" '
            f'aria-selected="{str(not tabs).lower()}" tabindex="{0 if not tabs else -1}">'
            f'{_icon(icon)}<bdi>{esc(label)}</bdi></button>'
        )
        panels.append(f"""<div id="setup-{key}" role="tabpanel" aria-labelledby="via-{key}">
      <h3>{esc(label)}</h3>
      <p>{esc(hint)}</p>
      {action}
    </div>""")
    return f"""<section class="install-skill" aria-labelledby="skill-install">
    <h2 id="skill-install">{esc(words["picker"])}</h2>
    <div class="install-tabs" role="tablist" aria-label="{esc(words["method"])}" hidden>{"".join(tabs)}</div>
    {"".join(panels)}
    <a class="install-source" href="{SKILL["source"]}">{_icon("github")}{esc(words["source"])}</a>
  </section>"""
