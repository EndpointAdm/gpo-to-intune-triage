import sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parents[1]))
from gpo_triage import parse_report, classify
SAMPLE = Path(__file__).parents[1] / "examples" / "sample-gpo-report.xml"
class TestTriage(unittest.TestCase):
    def test_sample_rows(self):
        rows = parse_report(SAMPLE); self.assertEqual(len(rows), 5)
    def test_buckets(self):
        rows = {r["setting"]: r for r in parse_report(SAMPLE)}
        self.assertEqual(rows["Minimum password length"]["heuristic_bucket"], "Likely supported")
        self.assertEqual(rows["Logon script"]["heuristic_bucket"], "Needs alternative")
        self.assertEqual(rows["Turn off Autoplay"]["heuristic_bucket"], "Unknown — review")
    def test_decision_blank(self):
        self.assertTrue(all(r["decision"] == "" for r in parse_report(SAMPLE)))
    def test_classify_unknown(self):
        self.assertEqual(classify("Mystery setting", "")[0], "Unknown — review")
if __name__ == "__main__": unittest.main()
