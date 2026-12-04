"""Genews CLI: build today's digest in fixture or live mode.

Usage:
  python3 -m genews.cli --fixture fixtures/sample.json --out out/
  COINGECKO_API_KEY=... python3 -m genews.cli --live --out out/
"""
import argparse
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from genews.client import CoinGeckoClient
from genews.digest import build_digest
from genews.render import render_html, render_json, render_markdown


def main(argv=None):
    parser = argparse.ArgumentParser(prog="genews", description="Genews daily crypto digest")
    parser.add_argument("--fixture", help="Path to a bundled sample payload (offline mode)")
    parser.add_argument("--live", action="store_true", help="Fetch live data from CoinGecko")
    parser.add_argument("--out", default="out", help="Output directory")
    args = parser.parse_args(argv)

    if args.fixture:
        with open(args.fixture, encoding="utf-8") as fh:
            data = json.load(fh)
    elif args.live:
        if not os.environ.get("COINGECKO_API_KEY"):
            print("COINGECKO_API_KEY is not set; live mode needs it in the environment.", file=sys.stderr)
            return 2
        data = CoinGeckoClient().fetch_all()
    else:
        parser.error("choose --fixture or --live")

    digest = build_digest(data)
    os.makedirs(args.out, exist_ok=True)
    stem = os.path.join(args.out, f"genews-{digest['date']}")
    with open(stem + ".html", "w", encoding="utf-8") as fh:
        fh.write(render_html(digest))
    with open(stem + ".md", "w", encoding="utf-8") as fh:
        fh.write(render_markdown(digest))
    with open(stem + ".json", "w", encoding="utf-8") as fh:
        fh.write(render_json(digest))
    print(f"Genews {digest['date']}: {len(digest['stories'])} stories, "
          f"{len(digest['trending'])} trending, {len(digest['new_pools_wire'])} new pools -> {stem}.html/.md/.json")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
