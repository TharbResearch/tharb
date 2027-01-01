import shutil
from pathlib import Path

from tharb.rules import CATEGORIES, acceptable, load
from tharb.site import landing, numbers, playground, ranking, skill
from tharb.site.discovery import write_discovery
from tharb.site.guide import Guide
from tharb.site.install import write_downloads
from tharb.site.text import LANGUAGES, STATIC, folder


def _private_files(directory: str, names: list[str]) -> set[str]:
    """Keep credentials, local metadata and links out of the public site."""
    root = Path(directory)
    return {
        name
        for name in names
        if name.startswith(".") or name.endswith((".env", ".pem", ".key")) or (root / name).is_symlink()
    }


def build(out: Path) -> int:
    rules = sorted(load(), key=lambda rule: (CATEGORIES.index(rule["category"]), rule["id"]))
    logged = acceptable()
    board, stats = numbers.board(rules), numbers.rule_stats(rules)
    if out.exists():
        shutil.rmtree(out)
    shutil.copytree(STATIC, out / "rules", ignore=_private_files)
    pages = {}
    for lang in LANGUAGES:
        here = folder(lang)
        playground.write_data(out / "rules", rules, lang)
        pages[f"{here}index.html"] = landing.render(rules, stats, logged, lang)
        pages[f"story/{here}index.html"] = landing.story_page(rules, stats, logged, lang)
        pages[f"bench/{here}index.html"] = ranking.render(rules, stats, board, lang)
        pages[f"skill/{here}index.html"] = skill.render(rules, stats, logged, lang)
        for name, content in Guide(rules, stats, logged, lang).pages().items():
            pages[f"rules/{here}{name}"] = content
    for name, content in pages.items():
        path = out / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
    (out / "bench" / ranking.CSV_NAME).write_text(ranking.ranking_csv(board), encoding="utf-8")
    write_downloads(out / "skill")
    write_discovery(out, pages, ranking.CSV_NAME)
    return len(pages)
