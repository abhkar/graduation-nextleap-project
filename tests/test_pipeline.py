"""Offline smoke test of the whole pipeline on SYNTHETIC items.

No network, no API key. The texts below are invented for testing only and are
never part of the research findings.

    python -m unittest discover -s tests
"""
import csv
import json
import os
import subprocess
import sys
import tempfile
import types
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

SYNTHETIC = [
    ("play_store", 1, "Worst service, the AC stopped cooling again after two days and nobody fixed it properly."),
    ("play_store", 1, "Professional came two hours late and was rude, will never book again on this app."),
    ("play_store", 2, "Way too expensive compared to the local salon near my house, extra charges added at the end."),
    ("play_store", 3, "No slots available for the whole week, app keeps showing payment failed error."),
    ("play_store", 4, "Good cleaning but I only need deep cleaning once a year so I rarely open the app."),
    ("play_store", 5, "I book the same beautician every month, very reliable and consistent, love it."),
    ("play_store", 5, "nice app"),
    ("app_store", 2, "Customer care is just a chatbot, my refund is still pending after three weeks."),
    ("app_store", 5, "Honestly I forgot about the app until my friend reminded me, then booked again."),
    ("reddit", None, "I used urban company for AC service but then just called the local guy from my society directly."),
    ("reddit", None, "Didn't know urban company also does plumbing, I only used it for salon at home."),
    ("reddit", None, "Not comfortable letting strangers in, safety at home is a concern for my parents with urban company."),
]


class PipelineTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.env = {**os.environ, "DISCOVERY_DATA_DIR": self.tmp.name}
        raw = Path(self.tmp.name) / "raw"
        raw.mkdir(parents=True)
        by_src = {}
        for i, (src, rating, text) in enumerate(SYNTHETIC):
            by_src.setdefault(src, []).append({"id": f"{src}:{i}", "source": src, "text": text, "rating": rating,
                                               "date": "2025-06-01", "author_hash": None, "url": None, "meta": {}})
        for src, rows in by_src.items():
            (raw / f"source_{src}.jsonl").write_text("\n".join(json.dumps(r) for r in rows) + "\n")
        (raw / "play_store_histogram.json").write_text(json.dumps({"histogram": [100, 20, 30, 150, 700]}))

    def tearDown(self):
        self.tmp.cleanup()

    def run_cli(self, *args):
        r = subprocess.run([sys.executable, "-m", "discovery", *args], cwd=ROOT, env=self.env,
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        return r

    def test_end_to_end_rules_only(self):
        self.run_cli("clean")
        self.run_cli("classify", "--rules-only")
        self.run_cli("report")
        out = Path(self.tmp.name) / "discovery"
        md = (out / "report.md").read_text()
        self.assertIn("theme shares", md)
        rows = list(csv.DictReader((out / "theme_shares.csv").open()))
        self.assertAlmostEqual(sum(float(r["final_share"]) for r in rows), 1.0, places=3)

        self.run_cli("golden", "--n", "6")
        gpath = out / "golden_set.csv"
        rows = list(csv.DictReader(gpath.open()))
        self.assertEqual(len(rows), 6)
        self.assertNotIn("ai", rows[0])  # blind: no AI labels in the sheet
        for r in rows:
            r["human_primary_theme"] = "SERVICE_QUALITY"
            r["human_rebook_signal"] = "UNCLEAR"
        with gpath.open("w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0]))
            w.writeheader(); w.writerows(rows)
        res = json.loads(self.run_cli("agree").stdout)
        self.assertEqual(res["n_labelled"], 6)
        self.assertTrue((out / "golden_disagreements.md").exists())

    def test_low_info_and_redaction(self):
        sys.path.insert(0, str(ROOT))
        from discovery.clean import is_low_info, redact
        self.assertTrue(is_low_info("nice app"))
        self.assertFalse(is_low_info(SYNTHETIC[0][2]))
        self.assertEqual(redact("call me 9876543210 or a@b.com"), "call me [phone] or [email]")

    def test_llm_batch_parsing_with_fake_client(self):
        sys.path.insert(0, str(ROOT))
        from discovery import classify_llm
        captured = {}

        def create(**kw):
            captured.update(kw)
            body = {"labels": [{"index": 0, "primary_theme": "PRICE_VALUE", "secondary_themes": ["PRICE_VALUE", "LOCAL_ALTERNATIVE"],
                                "rebook_signal": "UNCLEAR", "service_category": "salon_women", "sentiment": "negative",
                                "confidence": "high", "evidence": "Way too expensive"}]}
            return types.SimpleNamespace(stop_reason="end_turn", stop_details=None, model="test-model",
                                         content=[types.SimpleNamespace(type="text", text=json.dumps(body))])

        fake = types.SimpleNamespace(beta=types.SimpleNamespace(messages=types.SimpleNamespace(create=create)))
        out = classify_llm._label_batch(fake, [{"id": "x:1", "source": "play_store", "rating": 2, "text": SYNTHETIC[2][2]}])
        self.assertEqual(out["x:1"]["primary_theme"], "PRICE_VALUE")
        self.assertEqual(out["x:1"]["secondary_themes"], ["LOCAL_ALTERNATIVE"])  # primary removed from secondary
        self.assertEqual(captured["model"], "claude-opus-5-5")
        self.assertEqual(captured["output_config"]["format"]["type"], "json_schema")


if __name__ == "__main__":
    unittest.main()
