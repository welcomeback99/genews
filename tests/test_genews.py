import json
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from genews.cli import main
from genews.digest import build_digest
from genews.render import render_html, render_json, render_markdown

FIXTURE = os.path.join(os.path.dirname(__file__), "..", "fixtures", "sample.json")


def load_fixture():
    with open(FIXTURE, encoding="utf-8") as fh:
        return json.load(fh)


class DigestTests(unittest.TestCase):
    def test_top_gainer_and_loser_lead_the_stories(self):
        digest = build_digest(load_fixture())
        headlines = [s["headline"] for s in digest["stories"]]
        self.assertIn("Sample Moon", headlines[0])
        self.assertTrue(any("Sample Dump" in h for h in headlines))

    def test_every_story_cites_endpoint_values(self):
        digest = build_digest(load_fixture())
        for story in digest["stories"]:
            self.assertTrue(story["citations"])
            for citation in story["citations"]:
                self.assertTrue(citation["endpoint"].startswith("GET /"))
                self.assertIn("value", citation)

    def test_snapshot_and_wire_present(self):
        digest = build_digest(load_fixture())
        self.assertEqual(digest["snapshot"]["active_cryptocurrencies"], 21095)
        self.assertEqual(len(digest["new_pools_wire"]), 2)
        self.assertEqual(len(digest["trending"]), 2)

    def test_renderers_emit_all_sections(self):
        digest = build_digest(load_fixture())
        for text in (render_markdown(digest), render_html(digest)):
            self.assertIn("Top stories", text)
            self.assertIn("Market snapshot", text)
            self.assertIn("New Solana pools wire", text)
            self.assertIn("CoinGecko", text)
        self.assertEqual(json.loads(render_json(digest))["date"], digest["date"])

    def test_cli_fixture_end_to_end(self):
        with tempfile.TemporaryDirectory() as tmp:
            code = main(["--fixture", FIXTURE, "--out", tmp])
            self.assertEqual(code, 0)
            files = os.listdir(tmp)
            self.assertEqual(sorted(f.rsplit(".", 1)[-1] for f in files), ["html", "json", "md"])


if __name__ == "__main__":
    unittest.main()
