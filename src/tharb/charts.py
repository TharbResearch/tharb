"""Draw the leaderboard as SVG charts, in light and dark colours."""

from html import escape
from pathlib import Path

WIDTH = 760
LEFT = 190
STEP = 24
STYLE = """<style>
  svg { --surface: #fcfcfb; --ink: #0b0b0b; --ink-2: #52514e; --grid: #e4e3df;
        --s1: #2a78d6; --s2: #eb6834; font-family: -apple-system, 'Segoe UI', system-ui, sans-serif; }
  @media (prefers-color-scheme: dark) {
    svg { --surface: #1a1a19; --ink: #f0efec; --ink-2: #c3c2b7; --grid: #34332f; --s1: #3987e5; --s2: #d95926; }
  }
  .bg { fill: var(--surface); } .t { fill: var(--ink); font-size: 15px; font-weight: 600; }
  .lab { fill: var(--ink); font-size: 12px; } .sub { fill: var(--ink-2); font-size: 11px; }
  .grid { stroke: var(--grid); stroke-width: 1; } .ci { stroke: var(--ink-2); stroke-width: 2; stroke-linecap: round; }
  .s1 { fill: var(--s1); } .s2 { fill: var(--s2); }
  .link { stroke: var(--grid); stroke-width: 2; } .ring { stroke: var(--surface); stroke-width: 2; }
</style>"""


class Axis:
    def __init__(self, right: int, high: float) -> None:
        self.right, self.last = right, int(high) + 1

    def x(self, value: float) -> float:
        return LEFT + value / self.last * (self.right - LEFT)

    def draw(self, top: int, bottom: int, caption: str) -> list[str]:
        lines = []
        for tick in range(self.last + 1):
            x = f"{self.x(tick):.1f}"
            lines.append(f'<line class="grid" x1="{x}" y1="{top}" x2="{x}" y2="{bottom}"/>')
            lines.append(f'<text class="sub" x="{x}" y="{bottom + 16}" text-anchor="middle">{tick}</text>')
        middle = (LEFT + self.right) // 2
        return [*lines, f'<text class="sub" x="{middle}" y="{bottom + 34}" text-anchor="middle">{caption}</text>']


def _svg(height: int, title: str, subtitle: str, body: list[str]) -> str:
    head = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WIDTH} {height}" width="{WIDTH}" '
        f'height="{height}" role="img" aria-label="{escape(title)}">',
        f"<title>{escape(title)}</title>",
        STYLE,
        f'<rect class="bg" width="{WIDTH}" height="{height}" rx="8"/>',
        f'<text class="t" x="20" y="28">{escape(title)}</text>',
        f'<text class="sub" x="20" y="46">{escape(subtitle)}</text>',
    ]
    return "\n".join([*head, *body, "</svg>"]) + "\n"


def _label(model: str, y: int) -> str:
    return f'<text class="lab" x="{LEFT - 10}" y="{y + 4}" text-anchor="end">{escape(model.split("/", 1)[1])}</text>'


def leaderboard(board: dict) -> str:
    models = board["models"]
    top = 70
    bottom = top + STEP * len(models) + 6 * (len(board["tiers"]) - 1)
    axis = Axis(WIDTH - 90, max(s["ci95"][1] for s in models.values()))
    body = axis.draw(top - 10, bottom, "breaks per 100 words, lower is better; the line is the 95% interval")
    y = top + 4
    for number, tier in enumerate(board["tiers"], 1):
        if number > 1:
            body.append(f'<line class="grid" x1="20" y1="{y - 15}" x2="{WIDTH - 20}" y2="{y - 15}"/>')
            y += 6
        body.append(f'<text class="sub" x="{WIDTH - 24}" y="{y + 4}" text-anchor="end">Tier {number}</text>')
        for model in tier:
            score = models[model]["headline"]
            low, high = (axis.x(value) for value in models[model]["ci95"])
            body += [
                _label(model, y),
                f'<line class="ci" x1="{low:.1f}" y1="{y}" x2="{high:.1f}" y2="{y}"/>',
                f'<circle class="s1 ring" cx="{axis.x(score):.1f}" cy="{y}" r="5"/>',
                f'<text class="sub" x="{high + 8:.1f}" y="{y + 4}">{score:.2f}</text>',
            ]
            y += STEP
    subtitle = f"{len(models)} models, {board['prompts']} prompts; the best models of two tiers differ significantly"
    return _svg(bottom + 50, "Rule breaks per 100 words", subtitle, body)


def tasks(board: dict) -> str:
    models = board["models"]
    top = 92
    bottom = top + STEP * len(models)
    axis = Axis(WIDTH - 40, max(rate for s in models.values() for rate in s["by_task"].values()))
    body = [
        *axis.draw(top - 10, bottom, "breaks per 100 words, lower is better"),
        '<circle class="s1" cx="26" cy="62" r="5"/><text class="lab" x="36" y="66">Writing in Arabic</text>',
        '<circle class="s2" cx="170" cy="62" r="5"/><text class="lab" x="180" y="66">Translating from English</text>',
    ]
    for y, (model, summary) in zip(range(top + 4, bottom + 4, STEP), models.items(), strict=True):
        write, translate = (f"{axis.x(summary['by_task'][task]):.1f}" for task in ("write", "translate"))
        body += [
            _label(model, y),
            f'<line class="link" x1="{write}" y1="{y}" x2="{translate}" y2="{y}"/>',
            f'<circle class="s1 ring" cx="{write}" cy="{y}" r="5"/>',
            f'<circle class="s2 ring" cx="{translate}" cy="{y}" r="5"/>',
        ]
    return _svg(bottom + 50, "Writing and translation", "the same models, in leaderboard order", body)


def write(board: dict, folder: Path) -> None:
    (folder / "leaderboard.svg").write_text(leaderboard(board), encoding="utf-8")
    (folder / "tasks.svg").write_text(tasks(board), encoding="utf-8")
