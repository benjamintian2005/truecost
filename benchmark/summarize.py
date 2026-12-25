"""Work out the audit results with the skill's own calculator. Needs only Python."""
import json, statistics, subprocess, sys
from pathlib import Path

HERE = Path(__file__).parent
COST = HERE.parent / "skills/truecost/scripts/cost.py"
STORES = ("amazon", "walmart", "best_buy", "target")
SMALL = 5  # Below this saving the skill recommends the trusted store, so it counts as a tie


def real_costs(state, offers):
    out = subprocess.run([sys.executable, str(COST), "--json"], text=True, capture_output=True,
                         input=json.dumps({"state": state, "offers": offers}))
    if out.returncode:
        sys.exit(out.stderr)
    return {o["name"]: o["final"] for o in json.loads(out.stdout)["ranked"]}


def load():
    """Return the raw data and one row per product: cheapest store price against TrueCost, both new."""
    data = json.loads((HERE / "data.json").read_text(encoding="utf-8"))
    rows = []
    for p in data["products"]:
        offers = [{"name": s, "price": p[s], "shipping": p.get(s + "_shipping", 0), "in_stock": True}
                  for s in STORES if p.get(s)]
        offers += [{"name": k, "price": p[k]["price"], "shipping": p[k]["shipping"], "in_stock": True}
                   for k in ("new", "new_returnable") if p.get(k)]
        c = real_costs(data["tax_state"], offers)
        big = min(c[s] for s in STORES if s in c)
        pick = lambda cost: cost if big - cost >= SMALL else big
        returns = "new_returnable" if p.get("new_returnable") else "new" if p["new"].get("returns") != "none" else None
        rows.append({"name": p["name"], "round": p["round"], "amazon": c.get("amazon"), "big": big,
                     "new": pick(c["new"]), "returnable": pick(c[returns]) if returns else big})
    return data, rows


def pct(a, b):
    return 100 * (1 - b / a)


def total(rows, key):
    return sum(r[key] for r in rows)


if __name__ == "__main__":
    _, rows = load()
    print(f"{'Product':32}{'Best store':>11}{'TrueCost':>10}{'saves':>7}")
    for r in rows:
        print(f"{r['name']:32}{r['big']:11.2f}{r['new']:10.2f}{pct(r['big'], r['new']):6.0f}%")
    amazon = [r for r in rows if r["amazon"]]
    for label, rs, base, key in (("All 30", rows, "big", "new"),
                                 ("Round 1", [r for r in rows if r["round"] == 1], "big", "new"),
                                 ("Round 2", [r for r in rows if r["round"] == 2], "big", "new"),
                                 ("Only sellers taking returns", rows, "big", "returnable"),
                                 ("Against Amazon alone", amazon, "amazon", "new")):
        a, b = total(rs, base), total(rs, key)
        print(f"{label}: {sum(r[key] < r[base] for r in rs)} of {len(rs)} cheaper, "
              f"{a:.2f} to {b:.2f}, saves {a - b:.2f} ({pct(a, b):.1f}%), "
              f"median {statistics.median(pct(r[base], r[key]) for r in rs):.0f}%")
