import json
import subprocess
import sys
import unittest
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).parent.parent
SCRIPT = ROOT / "skills/truecost/scripts/cost.py"
sys.path.insert(0, str(SCRIPT.parent))
import cost  # noqa: E402


def run(*offers, **order):
    return cost.calculate({"offers": list(offers), **order})


def top(*offers, **order):
    return run(*offers, **order)["ranked"][0]


def offer(**fields):
    return {"name": "x", "price": 100, "shipping": 0, "in_stock": True, **fields}


class CostTest(unittest.TestCase):
    def same(self, value, expected):
        self.assertEqual(value, Decimal(str(expected)))

    def test_every_state_is_covered(self):
        states = set(cost.DATA["sales_tax"])
        self.assertEqual(len(states), 51)
        for key in ("shipping_not_taxed", "shipping_tax_uncertain", "clothing_exempt"):
            self.assertLessEqual(set(cost.DATA[key]), states)

    def test_tax_on_item_and_shipping(self):
        self.same(top(offer(shipping=10), state="TX")["final"], 119.02)  # 110 * 8.20%
        self.same(top(offer(shipping=10), state="VA")["final"], 115.77)  # shipping not taxed
        self.same(top(offer(shipping=10), state="OR")["final"], 110)
        self.same(top(offer(), state="TX", tax_percent=6.25)["final"], 106.25)

    def test_clothing_rules(self):
        def tax(price, state, units=1):
            return top(offer(price=price, units=units), state=state, category="clothing")["tax"]
        self.same(tax(100, "PA"), 0)
        self.same(tax(109, "NY"), 0)
        self.same(tax(110, "NY"), 9.39)
        self.same(tax(200, "NY", units=2), 0)
        self.same(tax(200, "MA"), 1.56)  # only the $25 above $175
        self.same(tax(100, "TX"), 8.20)
        self.same(top(offer(shipping=10), state="PA", category="clothing")["tax"], 0)

    def test_coupon_lowers_tax_and_can_lose_free_shipping(self):
        self.same(top(offer(coupon={"percent": 10, "confirmed": True}), state="TX")["final"], 97.38)
        row = top({"name": "x", "store": "Target", "price": 36, "in_stock": True,
                   "coupon": {"amount": 5, "confirmed": True}})
        self.same(row["final"], 36)  # using the coupon would cost 31 + 5.99

    def test_store_shipping_rules(self):
        walmart = {"name": "x", "store": "Walmart", "price": 17.98, "in_stock": True}
        self.same(top(walmart)["final"], 24.97)
        self.same(top(walmart, memberships=["Walmart+"])["final"], 17.98)
        self.same(top({**walmart, "price": 40})["final"], 40)
        self.same(top({**walmart, "marketplace": True})["shipping"], 7.99)
        self.assertTrue(top(walmart)["estimated"])

    def test_savings_stack_safely(self):
        deals = {"gift_card": {"percent": 8, "confirmed": True}, "cashback": {"percent": 5, "confirmed": True}}
        row = top(offer(**deals))
        self.same(row["final"], 92)
        self.same(row["possible"], 87)
        self.same(top(offer(**deals, savings_stack=True))["final"], 87)

    def test_gift_card_then_credit_card(self):
        row = top(offer(gift_card={"percent": 10, "face_value": 50, "confirmed": True},
                        card={"percent": 2, "confirmed": True}))
        self.same(row["final"], 94)  # 5 off the gift card, then 2% of the other 50

    def test_unconfirmed_never_lowers_the_cost(self):
        row = top(offer(coupon={"percent": 50}))
        self.same(row["final"], 100)
        self.same(row["possible"], 50)

    def test_imports_parts_and_packs(self):
        self.same(top(offer(price=20, import_duty_percent=20, import_fees=2.5, shipping=3))["final"], 29.5)
        result = run(offer(name="bare", price=80, missing_parts=75), offer(name="full", price=120))
        self.assertEqual(result["ranked"][0]["name"], "full")
        self.same(top(offer(units=4))["each"], 25)

    def test_rejections(self):
        result = run(offer(name="ok"), offer(name="gone", price=5, in_stock=False),
                     offer(name="fake", price=5, fake_risk="high"), offer(name="bad", price=5, problem="Broken"))
        self.assertEqual([r["name"] for r in result["ranked"]], ["ok"])
        self.assertEqual(len(result["rejected"]), 3)

    def test_max_offer_beats_the_best(self):
        result = run(offer(name="best", price=90), offer(price=100, shipping=5, condition="used", notes="or best offer"),
                     state="TX")
        limit = result["make_offers"][0]["offer_at_most"]
        best = result["ranked"][0]["final"]
        self.assertLess(top(offer(price=limit, shipping=5), state="TX")["final"], best)
        self.assertGreaterEqual(top(offer(price=limit + Decimal("0.02"), shipping=5), state="TX")["final"], best)

    def test_waiting(self):
        wait = run(offer(), state="TX", wait_for_price=60)["wait"]
        self.same(wait["cost"], 64.92)
        self.same(wait["saves"], 43.28)

    def test_bad_input(self):
        for bad in ({}, {"offers": []}, {"offers": [{}]}, {"offers": [offer(price=-1)]}, {"offers": [offer(price="abc")]},
                    {"offers": [offer(units=0)]}, {"offers": [offer(typo=1)]}, {"offers": [offer()], "state": "ZZ"},
                    {"offers": [offer(coupon={"confirmed": True})]}, {"offers": [offer(price="NaN")]}):
            with self.assertRaises(cost.InputError, msg=str(bad)):
                cost.calculate(bad)

    def test_command_line(self):
        def call(*args, text=None):
            return subprocess.run([sys.executable, str(SCRIPT), *args], input=text, capture_output=True, text=True)
        done = call(str(ROOT / "examples/beanie.json"))
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertIn("Not counted", done.stdout)
        self.assertTrue(json.loads(call("--json", text='{"offers":[{"price":5}]}').stdout)["ranked"])
        self.assertEqual(call(text="nope").returncode, 1)


if __name__ == "__main__":
    unittest.main()
