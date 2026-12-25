"""Work out the audit results with the skill's own calculator. Needs only Python."""
import json, statistics, subprocess, sys
from pathlib import Path

HERE = Path(__file__).parent
COST = HERE.parent / "skills/truecost/scripts/cost.py"
STORES = ("amazon", "walmart", "best_buy", "target")


def real_costs(state, offers):
    out = subprocess.run([sys.executable, str(COST), "--json"], text=True, capture_output=True,
                         input=json.dumps({"state": state, "offers": offers}))
    if out.returncode:
        sys.exit(out.stderr)
    data = json.loads(out.stdout)
    return {o["name"]: o["final"] for o in data["ranked"]}


def load():
    data = json.loads((HERE / "data.json").read_text())
    rows = []
    for p in data["products"]:
        offers = [{"name": s, "price": p[s], "shipping": p.get(s + "_shipping", 0), "in_stock": True}
                  for s in STORES if p.get(s)]
        offers += [{"name": "tc_" + k, "price": p[k]["price"], "shipping": p[k]["shipping"], "in_stock": True}
                   for k in ("new", "good") if p.get(k)]
        c = real_costs(data["tax_state"], offers)
        big = min(c[s] for s in STORES if s in c)
        new = c["tc_new"]
        returnable = new if p["new"].get("returns") != "none" else big
        rows.append({"name": p["name"], "amazon": c.get("amazon"), "big": big, "new": new,
                     "best": min(new, c.get("tc_good", new)), "returnable": returnable})
    return data, rows


def pct(a, b):
    return 100 * (1 - b / a)


if __name__ == "__main__":
    data, rows = load()
    print(f"{'Product':32}{'Amazon':>9}{'Best of 4':>11}{'TrueCost':>10}{'saves':>7}{'any cond.':>11}{'saves':>7}")
    for r in rows:
        am = f"{r['amazon']:.2f}" if r["amazon"] else "-"
        print(f"{r['name']:32}{am:>9}{r['big']:11.2f}{r['new']:10.2f}{pct(r['big'], r['new']):6.0f}%"
              f"{r['best']:11.2f}{pct(r['big'], r['best']):6.0f}%")
    t = lambda k, rs=rows: sum(r[k] for r in rs)
    print(f"\nAll 12, delivered with tax: four stores {t('big'):.2f}, TrueCost new {t('new'):.2f} "
          f"({pct(t('big'), t('new')):.1f}% less), any good condition {t('best'):.2f} ({pct(t('big'), t('best')):.1f}% less)")
    print(f"New, only sellers that take returns: {t('returnable'):.2f} ({pct(t('big'), t('returnable')):.1f}% less), "
          f"cheaper on {sum(r['returnable'] < r['big'] for r in rows)}")
    print(f"New: cheaper on {sum(r['new'] < r['big'] for r in rows)}, tied on {sum(r['new'] == r['big'] for r in rows)}. "
          f"Median saving {statistics.median(pct(r['big'], r['new']) for r in rows):.0f}%")
    a = [r for r in rows if r["amazon"]]
    print(f"Amazon only ({len(a)} it had new): {t('amazon', a):.2f} vs {t('new', a):.2f} ({pct(t('amazon', a), t('new', a)):.1f}% less), "
          f"cheaper on {sum(r['new'] < r['amazon'] for r in a)}")
