"""Checks the calculator against a separately written version of the documented rules, on random orders."""
import itertools
import json
import random
import sys
import unittest
from fractions import Fraction as F
from pathlib import Path

ROOT = Path(__file__).parent.parent / "skills" / "truecost"
sys.path.insert(0, str(ROOT / "scripts"))
import cost

D = json.loads((ROOT / "data" / "us.json").read_text(encoding="utf-8"))


def rnd(x):  # Half up, to the cent
    n=F(x)*100; return F((2*n.numerator+n.denominator)//(2*n.denominator),100)
f=lambda v:F(str(v))
def mine(o,st,cat,mem,rate):
    kinds=[k for k in('coupon','gift_card','cashback','card') if k in o and o[k].get('confirmed')]
    best=None
    for mask in itertools.product([0,1],repeat=len(kinds)):
        use={k for k,m in zip(kinds,mask) if m}
        if 'cashback' in use and use&{'coupon','gift_card'} and not o.get('savings_stack'): continue
        P=f(o['price'])
        def val(d,b,lim):
            if b<f(d.get('min_spend',0)): return F(0)
            v=b*f(d['percent'])/100 if 'percent' in d else f(d['amount'])
            if 'max' in d: v=min(v,f(d['max']))
            return rnd(min(v,lim))
        c=val(o['coupon'],P,P) if 'coupon' in use else F(0)
        it=P-c
        if 'shipping' in o: s=f(o['shipping'])
        else:
            pol=D['store_shipping'].get(o.get('store','').lower())
            if pol and not o.get('marketplace'):
                s=F(0) if set(pol.get('free_with',[]))&set(mem) or it>=pol['free_at'] else f(pol['fee'] if pol['fee'] is not None else 7.99)
            else: s=f('7.99')
        u=o.get('units',1); tb=it
        if cat=='exempt': tb=F(0)
        if cat=='clothing':
            e=it/u
            if st in('MN','NJ','PA','VT'): tb=F(0)
            if st=='NY' and e<110: tb=F(0)
            if st=='MA': tb=max(F(0),e-175)*u
            if st=='RI': tb=max(F(0),e-250)*u
        if tb>0 and st not in D['shipping_not_taxed']: tb+=s
        tax=rnd(tb*f(rate)/100); duty=rnd(it*f(o.get('import_duty_percent',0))/100)
        chk=it+s+tax+duty+f(o.get('import_fees',0))+f(o.get('other_fees',0)); back=F(0); gf=F(0)
        if 'gift_card' in use:
            gf=min(chk,f(o['gift_card'].get('face_value',10**9))); back+=val(o['gift_card'],gf,gf)
        if 'cashback' in use: back+=val(o['cashback'],it,it)
        if 'card' in use: back+=val(o['card'],chk-gf,chk-gf)
        t=chk+f(o.get('missing_parts',0))-back
        best=t if best is None else min(best,t)
    return best


def random_offer(rng):
    m = lambda a, b: round(rng.uniform(a, b), 2)
    offer = {"name": "x", "price": m(1, 900), "in_stock": True, "units": rng.randint(1, 4)}
    if rng.random() < .5:
        offer["shipping"] = m(0, 40)
    else:
        offer["store"] = rng.choice(["Amazon", "Target", "Walmart", "Best Buy", "Etsy"])
    for key, most in (("import_duty_percent", 30), ("import_fees", 20), ("other_fees", 10), ("missing_parts", 50)):
        if rng.random() < .2:
            offer[key] = m(0, most)
    for key in ("coupon", "gift_card", "cashback", "card"):
        if rng.random() < .35:
            deal = {"confirmed": rng.random() < .7, rng.choice(["percent", "amount"]): m(1, 40)}
            if rng.random() < .3:
                deal["min_spend"] = m(1, 300)
            if rng.random() < .3:
                deal["max"] = m(1, 40)
            if key == "gift_card" and rng.random() < .3:
                deal["face_value"] = m(10, 300)
            offer[key] = deal
    if rng.random() < .2:
        offer["savings_stack"] = True
    return offer


class IndependentCheck(unittest.TestCase):
    def test_random_orders_match(self):
        rng, states = random.Random(7), sorted(D["sales_tax"])
        for i in range(5000):
            state, category = states[i % len(states)], rng.choice(["general", "clothing", "exempt"])
            members, offer = rng.sample(["prime", "walmart+"], rng.randint(0, 2)), random_offer(rng)
            got = cost.calculate({"state": state, "category": category, "memberships": members, "offers": [offer]})
            want = mine(offer, state, category, members, D["sales_tax"][state])
            self.assertEqual(F(str(got["ranked"][0]["final"])), want, (state, category, members, offer))


if __name__ == "__main__":
    unittest.main()
