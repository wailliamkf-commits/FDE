"""Regression cases for private, offline analysis using synthetic input only."""
import csv
import importlib.util
import json
from pathlib import Path
import re
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
GUIDE = ROOT / "docs/field-guide"
SCRIPT = ROOT / "tools/query_review.py"
SPEC = importlib.util.spec_from_file_location("query_review", SCRIPT)
tool = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(tool)
SAMPLE = (ROOT / "examples/query-review.synthetic.csv").read_bytes()
HEADER, ONE, *_ = SAMPLE.splitlines()


class FieldGuide(unittest.TestCase):
    def test_routes_and_sources(self):
        catalog = json.loads((ROOT / "catalog.json").read_text())
        entry, = [p for p in catalog["reference_packs"] if p["name"] == "fde-field-guide"]
        self.assertFalse(entry["native_skill"])
        index = json.loads((ROOT / entry["source_index"]).read_text())
        self.assertFalse(index["production_executor"])
        intro = (ROOT / entry["path"]).read_text()
        self.assertEqual([x["id"] for x in index["routes"]], [f"F{i:02}" for i in range(1, 13)])
        for row in index["routes"]:
            self.assertIn(row["id"] + " " + row["topic"], intro)
            self.assertTrue(row["receipt"] and row["stop"])
            self.assertIn(row["path"], index["references"])
            for skill in row["skills"]:
                self.assertIn("docs/field-guide/", (ROOT / "skills" / skill / "SKILL.md").read_text())
        for file, links in index["references"].items():
            self.assertTrue(links)
            self.assertEqual(set(re.findall(r'\]\((https://[^)]+)\)', (GUIDE / file).read_text())), set(links))

    def test_local_links(self):
        for doc in GUIDE.glob("*.md"):
            for link in re.findall(r"\]\(([^)]+)\)", doc.read_text()):
                if link.startswith("https://"):
                    continue
                path = (doc.parent / link.split("#")[0]).resolve()
                self.assertTrue(path.is_relative_to(ROOT) and path.is_file(), link)

    def test_groups_and_weighted_position(self):
        result = tool.review(b"\xef\xbb\xbf" + SAMPLE)
        self.assertEqual((result["rows"], result["observed_days"]), (5, 2))
        desktop, mobile, other_country = result["groups"]
        self.assertFalse(desktop["review_multiple_pages"])
        self.assertFalse(other_country["review_multiple_pages"])
        self.assertTrue(mobile["review_multiple_pages"])
        product, guide = mobile["pages"]
        self.assertEqual(product["position"], 8)
        self.assertEqual(product["observed_days"], 2)
        self.assertTrue(product["review_zero_clicks_4_to_20"])
        self.assertFalse(guide["review_zero_clicks_4_to_20"])
        self.assertEqual(guide["ctr"], .04)

    def test_bad_inputs_are_not_zero(self):
        for row in [b"", b",", ONE.replace(b",90,", b",0,"), ONE.replace(b",90,", b",-1,"),
                    ONE.replace(b"-09-", b"-13-"), ONE.replace(b"MOBILE", b"ALL"),
                    ONE.replace(b"gbr", b""), ONE.replace(b"custom gasket supplier", b""),
                    ONE.replace(b"https://", b"https://name@"), ONE.replace(b",6", b",NaN"),
                    ONE.replace(b",6", b",0"), ONE + b"\n" + ONE, b'"bad', b"\xff"]:
            with self.subTest(row=row), self.assertRaises((ValueError, csv.Error)):
                tool.review(HEADER + b"\n" + row)

    def test_rounding_does_not_decide_threshold(self):
        for p, flag in [(b"3.99999", False), (b"4", True), (b"20", True), (b"20.00001", False)]:
            data = HEADER + b"\n" + ONE.replace(b",6", b"," + p)
            self.assertEqual(tool.review(data)["groups"][0]["pages"][0]["review_zero_clicks_4_to_20"], flag)

    def test_precision_and_daily_anomalies(self):
        x = ONE.replace(b",90,6", b",999999999999,20")
        y = ONE.replace(b",90,6", b",1,20.0000000000000001").replace(b"-01,", b"-02,")
        result = tool.review(b"\n".join([HEADER, x, y]))
        self.assertFalse(result["groups"][0]["pages"][0]["review_zero_clicks_4_to_20"])
        result = tool.review(b"\n".join([HEADER, x, y.replace(b",0,1,", b",2,1,")]))
        page = result["groups"][0]["pages"][0]
        self.assertTrue(page["review_click_totals"])
        self.assertEqual(page["clicks"], 2)

    def test_malformed_page(self):
        for bad in (b"bad host.invalid", b"x.invalid:xxx", b"x.invalid:70000", b"x.invalid:"):
            with self.subTest(host=bad), self.assertRaises(ValueError):
                tool.review(HEADER + b"\n" + ONE.replace(b"example.invalid", bad))

    def test_cli_no_partial_or_private_error_output(self):
        proc = subprocess.run([sys.executable, "-I", "-B", str(SCRIPT)], input=SAMPLE + ONE,
                              capture_output=True, timeout=10)
        self.assertEqual(proc.returncode, 2)
        self.assertFalse(proc.stdout)
        self.assertNotIn(b"gasket", proc.stderr)
        self.assertIn("error", json.loads(proc.stderr))
