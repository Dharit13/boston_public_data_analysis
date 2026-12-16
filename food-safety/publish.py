"""Build or check the food briefing using only the saved aggregate JSON."""
import argparse
import json
import os
from pathlib import Path

from publish_food import publish


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Check tracked copies without writing")
    args = parser.parse_args()
    here = Path(__file__).resolve().parent
    output = Path(os.environ.get("BOSTON_ANALYSIS_OUT", here / "outputs")).expanduser()
    stats = json.loads((output / "food_stats.json").read_text(encoding="utf-8"))
    publish(stats, check=args.check)


if __name__ == "__main__":
    main()
