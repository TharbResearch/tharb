"""Build tharb.ai: uv run python -m tharb.site"""

import argparse
from pathlib import Path

from tharb.rules import ROOT
from tharb.site import cards
from tharb.site.build import build


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=ROOT / "build" / "site")
    parser.add_argument("--cards", action="store_true", help="draw the share cards first, with a local Chrome")
    args = parser.parse_args()
    if args.cards:
        cards.render()
    print(f"{build(args.out)} pages in {args.out}")


if __name__ == "__main__":
    main()
