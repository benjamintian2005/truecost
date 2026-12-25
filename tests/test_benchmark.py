import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "benchmark"))
import summarize


class PublishedAuditNumbers(unittest.TestCase):
    """Fails if the README's audit numbers stop matching the data."""

    def test_totals_and_wins(self):
        data, rows = summarize.load()
        total = lambda key: round(sum(r[key] for r in rows))
        self.assertEqual((total("big"), total("new"), total("returnable"), total("best")), (2898, 2571, 2738, 2424))
        self.assertEqual(sum(r["new"] < r["big"] for r in rows), 9)
        self.assertEqual(sum(r["new"] == r["big"] for r in rows), 3)

    def test_marketplace_sellers_meet_the_rule(self):
        data, _ = summarize.load()
        for p in data["products"]:
            for pick in (p["new"], p.get("good")):
                if pick and pick["store"] == "eBay":
                    percent, count = pick["seller"].split("% of ")
                    self.assertGreaterEqual(float(percent), 98, p["name"])
                    self.assertGreaterEqual(int(count.replace(",", "")), 100, p["name"])


if __name__ == "__main__":
    unittest.main()
