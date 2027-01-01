import csv
import io
from collections.abc import Callable

from tharb.site.guide import stat_note
from tharb.site.layout import page
from tharb.site.text import BENCH, GO, GUIDE, LANDING, SITE, SVG_TITLE, count, esc, folder, model_label, model_name

BEST_SHOWN = 5
CSV_NAME = "tharb-bench.csv"
DATASET_URL = "https://huggingface.co/datasets/TharbResearch/TharbBench"
HF_ICON = SVG_TITLE.sub("", (SITE / "icons" / "huggingface.svg").read_text(encoding="utf-8")).replace(
    'role="img"', 'aria-hidden="true" fill="currentColor"'
)
Value = Callable[[dict], float]
VIEWS: dict[str, Value] = {
    "all": lambda scores: scores["headline"],
    "write": lambda scores: scores["by_task"]["write"],
    "translate": lambda scores: scores["by_task"]["translate"],
}


def _table(models: dict, view: str, words: dict) -> str:
    rate, whole = VIEWS[view], view == "all"
    order = sorted(models.items(), key=lambda item: rate(item[1]))
    top = rate(order[-1][1]) or 1
    rows = []
    for place, (model, scores) in enumerate(order, 1):
        value, more = rate(scores), ""
        if whole:
            low, high = scores["ci95"]
            more = (
                f'<td class="range" data-label="{esc(words["range_short"])}">'
                f"{low:.2f} {esc(words['to'])} {high:.2f}</td>"
                f'<td class="clean" data-label="{esc(words["clean_short"])}">'
                f'<bdi dir="ltr">{scores["clean_outputs"]:.0%}</bdi></td>'
            )
        rows.append(
            f'<tr><td class="rank">{place}</td><th scope="row">{model_label(model)}'
            f'<span class="maker" dir="ltr">{esc(model_name(model)[1])}</span></th>'
            f'<td class="rate"><b>{value:.2f}</b><span class="bar">'
            f'<span style="inline-size:{100 * value / top:.1f}%"></span></span></td>{more}</tr>'
        )
    head = f'<th scope="col">{esc(words["range"])}</th><th scope="col">{esc(words["clean"])}</th>' if whole else ""
    return (
        f'<table class="view {view}"><caption class="sr">{esc(words["title"])}: {esc(words[view])}</caption><thead><tr>'
        f'<th scope="col" class="rank">#</th><th scope="col">{esc(words["model"])}</th>'
        f'<th scope="col">{esc(words["rate"])}</th>{head}</tr></thead><tbody>{"".join(rows)}</tbody></table>'
    )


def comparison(models: dict, words: dict) -> str:
    picks = "".join(
        f'<label><input type="radio" name="task" value="{view}"{" checked" if view == "all" else ""}>'
        f"<span>{esc(words[view])}</span></label>"
        for view in VIEWS
    )
    tables = "".join(_table(models, view, words) for view in VIEWS)
    return f"""<fieldset class="tasks"><legend>{esc(words["task"])}</legend>{picks}</fieldset>
    <div class="sheet">{tables}</div>"""


def _best(models: dict, words: dict) -> str:
    cards = []
    for key, value, form in (
        ("write", VIEWS["write"], ".2f"),
        ("translate", VIEWS["translate"], ".2f"),
        ("clean", lambda scores: scores["clean_outputs"], ".0%"),
    ):
        ranked = sorted(models.items(), key=lambda item: value(item[1]), reverse=key == "clean")[:BEST_SHOWN]
        top = max(value(scores) for _, scores in ranked) or 1
        columns = "".join(
            f'<li style="--v:{value(scores) / top:.3f}"><span class="val">{value(scores):{form}}</span>'
            f'<span class="stack"></span>{model_label(model)}</li>'
            for model, scores in ranked
        )
        cards.append(
            f'<article class="best"><h3>{esc(words[key])}</h3><p class="note">{esc(words[f"{key}_note"])}</p>'
            f"<ol>{columns}</ol></article>"
        )
    return f'<div class="bests">{"".join(cards)}</div>'


def _split(models: dict, words: dict) -> str:
    names = [name for name, _ in words["groups"]]
    parts = {
        model: [
            sum(scores["by_category"].get(category, 0) for category in categories.split())
            for _, categories in words["groups"]
        ]
        for model, scores in models.items()
    }
    top = max(map(sum, parts.values())) or 1
    legend = "".join(f'<li class="g{i}">{esc(name)}</li>' for i, name in enumerate(names))
    rows = []
    for model in sorted(models, key=lambda m: models[m]["headline"]):
        pieces = "".join(
            f'<span class="g{i}" style="inline-size:{100 * value / top:.2f}%" title="{esc(name)}: {value:.2f}">'
            f'<span class="sr">{esc(name)}: {value:.2f}. </span></span>'
            for i, (name, value) in enumerate(zip(names, parts[model], strict=True))
        )
        rows.append(f'<li>{model_label(model)}<span class="split">{pieces}</span><b>{sum(parts[model]):.2f}</b></li>')
    return f'<ul class="key">{legend}</ul><ol class="splits">{"".join(rows)}</ol>'


def ranking_csv(board: dict) -> str:
    out = io.StringIO()
    sheet = csv.writer(out)
    sheet.writerow(
        ["rank", "model", "maker", "breaks_per_100_words", "low_95", "high_95", "writing", "translation", "clean_texts"]
    )
    for place, (model, s) in enumerate(sorted(board["models"].items(), key=lambda item: item[1]["headline"]), 1):
        tasks = s["by_task"]["write"], s["by_task"]["translate"]
        sheet.writerow([place, *model_name(model), s["headline"], *s["ci95"], *tasks, s["clean_outputs"]])
    return out.getvalue()


def render(rules: list[dict], stats: dict, board: dict, lang: str) -> str:
    words, landing, models = BENCH[lang], LANDING[lang], board["models"]
    lede = next(tool["text"] for tool in landing["products"] if tool["key"] == "bench")
    up = "../" if lang == "ar" else "../../"
    scores = sorted(scores["headline"] for scores in models.values())
    bars = "".join(f'<span style="height:{100 * score / scores[-1]:.2f}%"></span>' for score in scores)
    content = f"""<section class="band cover">
  <div class="band-inner">
    <h1>{esc(landing["bench_title"])}</h1>
    <p class="lede">{esc(lede)}</p>
    <div class="score-range" aria-hidden="true">{bars}</div>
  </div>
</section>
<main class="page">
  <section class="arena" aria-labelledby="ranking-title">
    <header>
      <div>
        <h2 id="ranking-title">{esc(words["title"])}</h2>
        <p class="note">{esc(words["unit"])}</p>
      </div>
      <div class="bench-links">
        <a class="cta" href="{"" if lang == "ar" else "../"}{CSV_NAME}" download>{esc(words["csv"])}</a>
        <a class="cta" href="{DATASET_URL}">{HF_ICON}<span>{esc(words["dataset"])}</span>{GO}</a>
      </div>
    </header>
    {comparison(models, words)}
    <p class="note">{esc(words["range_note"])}</p>
  </section>
  <section class="arena" aria-labelledby="best-title">
    <h2 id="best-title">{esc(words["best"])}</h2>
    <p class="note">{esc(words["best_note"])}</p>
    {_best(models, words)}
  </section>
  <section class="arena" aria-labelledby="behind-title">
    <h2 id="behind-title">{esc(words["behind"])}</h2>
    <p class="note">{esc(words["behind_note"])}</p>
    {_split(models, words)}
    <h2>{esc(words["method"])}</h2>
    <p class="method">{esc(stat_note(stats, lang))} {esc(words["judge"])}</p>
    <div class="invite">
      <a class="cta dark" href="{up}rules/{folder(lang)}index.html">{esc(landing["cta"])}</a>
      <p>{esc(landing["cta_note"].format(rules=count(len(rules), "rules", lang)))}</p>
    </div>
  </section>
</main>"""
    return page(
        lang,
        "bench/",
        content,
        title=f"{landing['bench_title']} | {GUIDE['labels'][lang]['lab']}",
        description=lede,
        card="bench",
        kind="scores",
    )
