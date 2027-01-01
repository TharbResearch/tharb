"""Check Arabic against the Tharb rules, fix what has one right form, and count nouns.

    python3 scripts/tharb.py check --text "تم حفظ التغييرات بنجاح"
    python3 scripts/tharb.py check draft.md locales/ar.json --scope ui
    python3 scripts/tharb.py fix draft.md --scope technical --labels
    python3 scripts/tharb.py verify draft.md draft.fixed.md
    python3 scripts/tharb.py changes draft.md draft.fixed.md
    python3 scripts/tharb.py tells draft.md
    python3 scripts/tharb.py count 5 --noun ملف
    python3 scripts/tharb.py rule SYN-005
    python3 scripts/tharb.py list ui --reader

Python 3.9 or newer, no packages, and nothing is sent anywhere.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections.abc import Iterator
from dataclasses import asdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fixing
import rulebook
import tells

ARABIC = re.compile("[\u0600-\u06ff]")
INDIC = str.maketrans("0123456789", "٠١٢٣٤٥٦٧٨٩")
PROSE = {".txt", ".md", ".markdown", ".rst"}
SKIPPED = {".git", "node_modules", ".venv"}
TEXT_FILES = PROSE | {
    *(".json", ".yaml", ".yml", ".toml", ".xml", ".html", ".htm", ".vue", ".svelte", ".strings", ".stringsdict"),
    *(".po", ".pot", ".arb", ".properties", ".plist", ".resx", ".ini", ".csv", ".ts", ".tsx", ".js", ".jsx"),
    *(".mjs", ".cjs", ".swift", ".kt", ".kts", ".java", ".dart", ".py", ".rb", ".go", ".cs"),
}
COUNTED_MARKS = {
    "passive with no agent": "passive",
    "order, «، فـ», result": "order_fa",
    "any clause, «، فـ», result": "fa_result",
    "new clause after «، و»": "waw_clause",
    "of which turn to the reader": "turn",
    "clauses in a chain": "chain",
    "two halves joined by «، و»": "halves",
    "«تم» with a verbal noun": "tamma",
    "product name in Arabic letters": "translit",
    "20 words or more": "long",
    "a vowel mark written": "damma",
}
SENTENCES_SHOWN = ("order_fa", "fa_result", "turn", "chain", "halves", "passive")
LOST = {
    "number": "a number is missing",
    "English word": "an English word is missing",
    "bold span": "a bold span changed or went",
    "link": "a link is missing",
    "code": "code is missing",
    "heading": "a heading went",
}


def plural(n: int, noun: str) -> str:
    return f"{n} {noun}{'' if n == 1 else 's'}"


def dump(value: object) -> None:
    print(json.dumps(value, ensure_ascii=False, indent=1))


def read(path: Path) -> str:
    data = path.read_bytes()
    if data[:2] in (b"\xff\xfe", b"\xfe\xff"):
        return data.decode("utf-16")
    return data.decode("utf-8-sig", errors="replace")


def files(paths: list[str]) -> Iterator[Path]:
    for path in map(Path, paths):
        if not path.is_dir():
            yield path
            continue
        for file in sorted(path.rglob("*")):
            if file.is_file() and file.suffix.lower() in TEXT_FILES and not set(file.parts) & SKIPPED:
                yield file


def leaves(node: object, path: str = "") -> Iterator[tuple[str, str]]:
    if isinstance(node, dict):
        for key, value in node.items():
            yield from leaves(value, f"{path}.{key}" if path else key)
    elif isinstance(node, list):
        for number, value in enumerate(node):
            yield from leaves(value, f"{path}[{number}]")
    elif isinstance(node, str) and ARABIC.search(node):
        yield path, node


def pieces(path: Path) -> Iterator[tuple[str, str]]:
    text = read(path)
    if path.suffix.lower() == ".json":
        try:
            yield from ((f"{path}: {key}", leaf) for key, leaf in leaves(json.loads(text)))
            return
        except ValueError:
            pass
    yield str(path), text


def inputs(args: argparse.Namespace) -> list[tuple[str, str]]:
    if getattr(args, "text", None):
        return [("text", args.text)]
    if args.paths:
        return [piece for path in files(args.paths) for piece in pieces(path)]
    return [("stdin", sys.stdin.read())]


def check(args: argparse.Namespace) -> int:
    chosen = rulebook.options(args)
    texts = inputs(args)
    report = [{"text": name, "findings": rulebook.findings(text, chosen)} for name, text in texts]
    broken = any(item["findings"] for item in report)
    if args.json:
        dump({"scope": sorted(chosen.scopes), "texts": report})
        return int(args.fail and broken)
    for item in report:
        if item["findings"]:
            print(f"\n{item['text']}: {plural(len(item['findings']), 'finding')}")
        for rid, group in rulebook.by_rule(item["findings"]).items():
            _print_group(rid, group, args.max)
    if not broken:
        print("No rule with a fixed wording is broken.")
    applying = [rid for rid, rule in rulebook.rules().items() if rulebook.in_scope(rule, chosen.scopes)]
    covered = sum(bool(rulebook.patterns(rid)) for rid in applying)
    print(f"\nPatterns cover {covered} of the rules that apply here; {len(applying) - covered} more need a reader:")
    print(f"python3 scripts/tharb.py list {'' if args.scope == 'all' else args.scope + ' '}--reader")
    quoted = 0 if args.quotes else sum(len(rulebook.QUOTED.findall(text)) for _, text in texts)
    if quoted:
        print(f"{plural(quoted, 'quotation')} left out; --quotes checks them too.")
    labels = sum(len(fixing.LABEL.findall(text)) for _, text in texts) if args.labels else 0
    if labels:
        print(f"{plural(labels, 'bold label')} left out as the screen's wording.")
    return int(args.fail and broken)


def _print_group(rid: str, group: list[dict], most: int) -> None:
    first = group[0]
    print(f"  {rid} ({first['severity']}): {first['title']['ar']}")
    print(f"    {first['title']['en']}")
    print(f"    ar: {first['statement']['ar']}")
    print(f"    en: {first['statement']['en']}")
    if first["example"]:
        print(f"    ✗ {first['example']['bad']}   ✓ {first['example']['good']}")
    note = rulebook.marks().get(rid, {}).get("note")
    if note:
        print(f"    {note}")
    for finding in group[:most]:
        context = f"   {finding['context']}" if first["example"] else ""
        print(f"    line {finding['line']}: «{finding['matched']}»{context}")
    if len(group) > most:
        print(f"    ... {len(group) - most} more")


def tells_command(args: argparse.Namespace) -> int:
    named = tells.Named(tuple(args.actor), tuple(args.term))
    for name, raw in inputs(args):
        text = raw.translate(rulebook.DIRECTION_MARKS)
        found = tells.sentences(text)
        if not found:
            print(f"{name}: no Arabic sentence of three words or more")
            continue
        total = tells.measure(text, named)
        print(f"\n{name}: {plural(len(found), 'sentence')}, {total['words'] / len(found):.1f} words a sentence")
        notes = {
            "passive": len(found) >= 20 and total["passive"] * 10 >= len(found) and "over the line of STY-023",
            "order_fa": total["order_fa"] and "a mark of machine-written instructions",
            "halves": tells.halves_over(text) and "a habit at this number: TELL-HALVES",
        }
        for label, mark in COUNTED_MARKS.items():
            share, note = 100 * total[mark] / len(found), notes.get(mark)
            print(f"  {label:<31}{total[mark]:4d} {share:6.1f}%" + (f"   {note}" if note else ""))
        if total["tour_open"]:
            print("  the text opens on the screen: TELL-TOUR")
        if named.actors:
            print(f"  a named actor as the doer of a verb: {total['actor_doer']}")
            print(f"  the same name, two sentences in a row: {total['same_actor']}")
            print(f"  three sentences in a row that open on a name: {total['actor_run']}")
        for mark in SENTENCES_SHOWN:
            _print_sentences(mark, [s for s in found if tells.marks(s, named)[mark]], args.max)
    return 0


def _print_sentences(mark: str, found: list[str], most: int) -> None:
    if found:
        print(f"  [{mark}]")
    for sentence in found[:most]:
        print(f"    {sentence[:200]}")
    if len(found) > most:
        print(f"    ... {len(found) - most} more")


def fix(args: argparse.Namespace) -> int:
    chosen = rulebook.options(args)
    if args.text:
        fixed, changes = _fixed(args.text, args, chosen)
        left = rulebook.by_rule(rulebook.findings(fixed, chosen))
        if args.json:
            dump({"fixed": fixed, "changes": [asdict(change) for change in changes], "left": left})
        else:
            print(fixed, flush=True)
            _print_fixes("text", "text", changes, left, args.max)
        return int(args.fail and bool(left))
    if not args.paths:
        raise SystemExit("fix needs a file, or --text")
    remaining = False
    for source in map(Path, args.paths):
        if source.suffix.lower() not in PROSE:
            raise SystemExit(f"{source}: fix works on {', '.join(sorted(PROSE))}; change other files by hand")
        target = source if args.in_place else source.with_name(f"{source.stem}.fixed{source.suffix}")
        if target.exists() and not args.in_place and not args.force:
            raise SystemExit(f"{target} exists: --force writes over it, --in-place changes {source.name} itself")
        fixed, changes = _fixed(read(source), args, chosen)
        target.write_text(fixed, encoding="utf-8")
        left = rulebook.by_rule(rulebook.findings(fixed, chosen))
        remaining = remaining or bool(left)
        if args.json:
            dump({"file": str(target), "changes": [asdict(change) for change in changes], "left": left})
        else:
            _print_fixes(str(source), str(target), changes, left, args.max)
    return int(args.fail and remaining)


def _fixed(text: str, args: argparse.Namespace, chosen: rulebook.Options) -> tuple[str, list[fixing.Change]]:
    return fixing.fix_text(
        text, rulebook.load("rules"), set(chosen.scopes), labels=args.labels, turn=args.split == "turn"
    )


def _print_fixes(source: str, target: str, changes: list[fixing.Change], left: dict, most: int) -> None:
    def say(line: str) -> None:
        print(line, file=sys.stderr)

    say(f"\n{source} → {target}")
    say(f"  fixed: {plural(len(changes), 'place')}")
    grouped: dict[str, list[fixing.Change]] = {}
    for change in changes:
        grouped.setdefault(change.rule, []).append(change)
    for rid, group in grouped.items():
        say(f"  {rid:<11}{len(group)}")
        for change in group[:most]:
            say(f"    «{change.before[:50]}» → «{change.after[:50]}»")
    say(f"  left for a reader: {plural(sum(map(len, left.values())), 'finding')}")
    for rid, group in left.items():
        lines = ", ".join(str(finding["line"]) for finding in group[:6]) + (" …" if len(group) > 6 else "")
        say(f"  {rid:<11}{len(group):<4}lines {lines}   «{group[0]['matched'][:60]}»")


def verify(args: argparse.Namespace) -> int:
    verdict = fixing.verify(read(Path(args.before)), read(Path(args.after)))
    counts = verdict["counts"]
    kept = not verdict["lost"] and all(after >= before for before, after in counts.values())
    if args.json:
        dump(verdict)
        return int(not kept)
    print(f"{args.before} → {args.after}: {'kept' if kept else 'NOT kept'}")
    if kept:
        print("  " + ", ".join(plural(after, kind) for kind, (_, after) in counts.items()))
    for kind, item in verdict["lost"]:
        print(f"  {LOST[kind]}: {item}")
    for kind, (before, after) in counts.items():
        if after < before:
            print(f"  {kind}s: {before} → {after}")
    for _, item in verdict["added"]:
        print(f"  added: {item}")
    return int(not kept)


def changes(args: argparse.Namespace) -> int:
    chosen = rulebook.options(args)
    before, after = read(Path(args.before)), read(Path(args.after))
    old, new = tells.measure(before, chosen.named), tells.measure(after, chosen.named)
    first, second = (rulebook.by_rule(rulebook.findings(text, chosen)) for text in (before, after))
    titles = {rid: entry["title"]["en"] for rid, entry in {**rulebook.rules(), **rulebook.marks()}.items()}
    rows = [
        ("sentences", old["sentences"], new["sentences"]),
        ("words", old["words"], new["words"]),
        ("passive with no agent (STY-023)", old["passive"], new["passive"]),
        *(
            (f"{rid}, {titles[rid]}", len(first.get(rid, [])), len(second.get(rid, [])))
            for rid in dict.fromkeys([*first, *second])
        ),
    ]
    pairs = [(a.replace("|", "\\|"), b.replace("|", "\\|")) for a, b in fixing.table(before, after)]
    lines = [f"# Changes: {args.before} → {args.after}", "", "| | before | after |", "|---|---:|---:|"]
    lines += [f"| {label} | {a} | {b} |" for label, a, b in rows]
    lines += ["", f"## {plural(len(pairs), 'sentence')} changed", "", "| ✗ before | ✓ after |", "|---|---|"]
    lines += [f"| {a} | {b} |" for a, b in pairs]
    print("\n".join(lines))
    return 0


def counted(number: int, forms: list[str], *, oblique: bool = False) -> str:
    zero, one, two, two_oblique, few, many, hundred = forms
    dual = two_oblique if oblique else two
    if number < 3:
        return (zero, one, dual)[number]
    last = number % 100
    if last in (1, 2):
        return f"{number} {(one, dual)[last - 1]}"
    if 3 <= last <= 10:
        return f"{number} {few}"
    return f"{number} {many if last else hundred}"


def count(args: argparse.Namespace) -> int:
    if args.noun not in fixing.NOUNS:
        raise SystemExit(f"{args.noun} is not a noun the tool knows: {'، '.join(fixing.NOUNS)}")
    forms = fixing.NOUNS[args.noun]
    if args.number is None:
        print(f"zero: {forms[0]}\none: {forms[1]}")
        print(f"two: {forms[2]} (nominative) / {forms[3]} (accusative, genitive)")
        print(f"few (3 to 10): N {forms[4]}\nmany (11 to 99): N {forms[5]}\nother (100 and more): N {forms[6]}")
        return 0
    if args.number < 0:
        raise SystemExit("the number must be zero or more")
    written = counted(args.number, forms, oblique=args.oblique)
    print(written.translate(INDIC) if args.arabic_indic else written)
    return 0


def rule_id(written: str) -> str:
    match = re.fullmatch(r"\s*([a-z]{3})[- ]?(\d{1,3})\s*", written, re.IGNORECASE)
    return f"{match[1].upper()}-{int(match[2]):03d}" if match else written.strip().upper()


def show(args: argparse.Namespace) -> int:
    for number, rid in enumerate(map(rule_id, args.ids)):
        if number:
            print()
        if rid in rulebook.marks():
            _print_mark(rulebook.marks()[rid])
        elif rid in rulebook.rules():
            _print_rule(rulebook.rules()[rid], short=args.short)
        elif rid in rulebook.usages():
            _print_usage(rulebook.usages()[rid])
        else:
            raise SystemExit(f"no rule {rid}")
    return 0


def _print_texts(entry: dict) -> None:
    print(f"ar: {entry['ar']}\nen: {entry['en']}")


def _print_evidence(items: list[dict]) -> None:
    for item in items:
        text = f"﴿{item['text']}﴾" if item["kind"] == "quran" else f"«{item['text']}»"
        print(f"  evidence: {text} ({item['source']}). {item['note']['ar']}")


def _print_mark(mark: dict) -> None:
    print(f"{mark['rule']}: {mark['title']['ar']}\n{mark['title']['en']}")
    print(f"A mark of machine writing, not a rule. Reported {mark['where']}.")
    _print_texts(mark["statement"])
    print(f"  why: {mark['why']}")


def _print_rule(rule: dict, *, short: bool) -> None:
    print(f"{rule['id']}: {rule['title']['ar']}\n{rule['title']['en']}")
    print(f"{rule['severity']}, {', '.join(rule['scope'])}, {'pattern' if rulebook.patterns(rule['id']) else 'reader'}")
    _print_texts(rule["statement"])
    for example in rule["examples"][:1] if short else rule["examples"]:
        print(f"  ✗ {example['bad']}\n  ✓ {example['good']}")
    if short:
        return
    for exception in rule["exceptions"]:
        print(f"  fine: {exception}")
    print("why:")
    _print_texts(rule["rationale"])
    _print_evidence(rule["evidence"])
    if not rule["evidence"]:
        print("  evidence: none cited, a convention of modern usage")
    if rule["id"] in rulebook.usages():
        print(f"  acceptable: {rulebook.usages()[rule['id']]['ar']}")


def _print_usage(usage: dict) -> None:
    print(f"{usage['id']}: {usage['title']['ar']}\n{usage['title']['en']}")
    print("Acceptable Arabic, not a mistake:")
    _print_texts(usage)
    _print_evidence(usage["evidence"])


def list_rules(args: argparse.Namespace) -> int:
    chosen = [
        rule
        for rule in rulebook.rules().values()
        if (
            rulebook.in_scope(rule, {args.what})
            if args.what in rulebook.SCOPES
            else rule["category"] == args.what.upper()
        )
        and not (args.reader and rulebook.patterns(rule["id"]))
    ]
    if not chosen:
        raise SystemExit(f"{args.what} is neither a scope ({', '.join(rulebook.SCOPES)}) nor a chapter")
    print(plural(len(chosen), "rule"))
    for category in dict.fromkeys(rule["category"] for rule in chosen):
        print(f"\n{category}")
        for rule in chosen:
            if rule["category"] == category:
                print(f"  {rule['id']}  {rule['title']['ar']}  ({rule['title']['en']})")
    return 0


def parser() -> argparse.ArgumentParser:
    main_parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = main_parser.add_subparsers(dest="command", required=True)

    def command(name: str, run, about: str) -> argparse.ArgumentParser:
        added = commands.add_parser(name, help=about)
        added.set_defaults(run=run)
        return added

    def scoped(added: argparse.ArgumentParser) -> None:
        added.add_argument("--scope", default="all", help=f"comma list of {', '.join(rulebook.SCOPES)}")
        added.add_argument("--labels", action="store_true", help="bold spans are the screen's labels: leave them out")

    def names(added: argparse.ArgumentParser) -> None:
        added.add_argument("--actor", action="append", default=[], help="a name to report as the doer of verbs")
        added.add_argument("--term", action="append", default=[], help="another product name in Arabic letters")

    see = command("check", check, "find the rules of a fixed wording that a text breaks")
    see.add_argument("paths", nargs="*", help="files or folders; standard input when none is named")
    see.add_argument("--text", help="a text to check instead of files")
    see.add_argument("--quotes", action="store_true", help="check quotations too")
    see.add_argument("--max", type=int, default=5, help="places shown for each rule")
    see.add_argument("--json", action="store_true")
    see.add_argument("--fail", action="store_true", help="exit with 1 on a finding")
    scoped(see)
    names(see)

    mend = command("fix", fix, "fix what has one right form and list the rest")
    mend.add_argument("paths", nargs="*", help="prose files, each written beside itself as <name>.fixed<suffix>")
    mend.add_argument("--text", help="a text to fix instead of files")
    mend.add_argument(
        "--split", choices=("turn", "none"), default="none", help="end a sentence that turns to the reader"
    )
    mend.add_argument("--in-place", action="store_true", help="change the file itself")
    mend.add_argument("--force", action="store_true", help="write over an older .fixed file")
    mend.add_argument("--max", type=int, default=3, help="changes shown for each rule")
    mend.add_argument("--json", action="store_true")
    mend.add_argument("--fail", action="store_true", help="exit with 1 when something is left for a reader")
    scoped(mend)

    marks = command("tells", tells_command, "count the marks of machine writing")
    marks.add_argument("paths", nargs="*", help="files or folders; standard input when none is named")
    marks.add_argument("--max", type=int, default=12, help="sentences shown for each mark")
    names(marks)

    sure = command("verify", verify, "check that a rewrite kept every number, English word, label, link and code")
    sure.add_argument("before")
    sure.add_argument("after")
    sure.add_argument("--json", action="store_true")

    diff = command("changes", changes, "set a text beside its rewrite, sentence by sentence")
    diff.add_argument("before")
    diff.add_argument("after")
    scoped(diff)

    number = command("count", count, "write a number with its counted noun, or a noun's six forms")
    number.add_argument("number", nargs="?", type=int)
    number.add_argument("--noun", required=True)
    number.add_argument("--oblique", action="store_true", help="the dual in the accusative or genitive")
    number.add_argument("--arabic-indic", action="store_true", help="write the digits as ٠١٢٣٤٥٦٧٨٩")

    one = command("rule", show, "print rules with their examples, exceptions and evidence")
    one.add_argument("ids", nargs="+")
    one.add_argument("--short", action="store_true", help="the statement and the first example only")

    every = command("list", list_rules, "list the rules of a scope or a chapter")
    every.add_argument("what", nargs="?", default="all")
    every.add_argument("--reader", action="store_true", help="only the rules no pattern finds")
    return main_parser


def main(argv: list[str] | None = None) -> int:
    args = parser().parse_args(argv)
    return args.run(args)


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8")
    sys.exit(main())
