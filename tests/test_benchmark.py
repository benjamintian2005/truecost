import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "benchmark"))
import summarize


class PublishedAuditNumbers(unittest.TestCase):
    """Fails if the README's audit numbers stop matching the data."""

    def test_totals_and_wins(self):
        _, rows = summarize.load()
        self.assertEqual(len(rows), 30)
        self.assertEqual([round(summarize.total(rows, k)) for k in ("big", "new", "returnable")], [6955, 6200, 6558])
        for number, wins in ((1, 9), (2, 12)):
            self.assertEqual(sum(r["new"] < r["big"] for r in rows if r["round"] == number), wins)
        self.assertEqual(sum(r["returnable"] < r["big"] for r in rows), 10)

    def test_stress_numbers(self):
        import stress
        results = [(w, round(s)) for w, s in (stress.strict(1000, False), stress.strict(100, True), stress.strict(1000, True))]
        self.assertEqual(results, [(13, 530), (10, 397), (9, 365)])
        self.assertEqual(stress.calculator_changed_winner(), [])

    def test_marketplace_sellers_meet_the_rule(self):
        data, _ = summarize.load()
        for p in data["products"]:
            for pick in (p["new"], p.get("good"), p.get("new_returnable")):
                if pick and pick["store"] == "eBay":
                    percent, count = pick["seller"].split("% of ")
                    self.assertGreaterEqual(float(percent), 98, p["name"])
                    self.assertGreaterEqual(int(count.replace(",", "")), 100, p["name"])


if __name__ == "__main__":
    unittest.main()
