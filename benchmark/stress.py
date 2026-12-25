"""Try to break the audit: how do the results change under stricter rules? Needs only Python."""
import random
from summarize import SMALL, STORES, load, pct, real_costs, total

data, rows = load()
products = data["products"]
store = total(rows, "big")


def strict(min_ratings, need_returns):
    """Wins and dollars saved if marketplace sellers must clear a higher bar."""
    wins, saved = 0, 0
    for p, r in zip(products, rows):
        costs = []
        for o in (p["new"], p.get("new_returnable")):
            if o and o["store"] == "eBay":
                ratings = int(o["seller"].split(" of ")[1].replace(",", ""))
                if ratings >= min_ratings and (o["returns"] != "none" or not need_returns):
                    offer = {"name": "o", "price": o["price"], "shipping": o["shipping"], "in_stock": True}
                    costs.append(real_costs(data["tax_state"], [offer])["o"])
        if costs and r["big"] - min(costs) >= SMALL:
            wins, saved = wins + 1, saved + r["big"] - min(costs)
    return wins, saved


def calculator_changed_winner():
    """Products where the lowest sticker price and the lowest delivered cost pick different offers."""
    names = []
    for p in products:
        offers = [(p[s], p.get(s + "_shipping", 0)) for s in STORES if p.get(s)] + [(p["new"]["price"], p["new"]["shipping"])]
        if sum(min(offers)) != min(sum(o) for o in offers):
            names.append(p["name"])
    return names


def saving_range():
    """95% range for the basket saving, from resampling the products."""
    rng, runs = random.Random(1), []
    for _ in range(10000):
        sample = [rng.choice(rows) for _ in rows]
        runs.append(pct(total(sample, "big"), total(sample, "new")))
    runs.sort()
    return runs[250], runs[9750]


if __name__ == "__main__":
    for label, args in (("As published", (100, False)), ("1,000+ ratings", (1000, False)),
                        ("Takes returns", (100, True)), ("1,000+ ratings and takes returns", (1000, True))):
        wins, saved = strict(*args)
        print(f"{label}: cheaper on {wins}, saves ${saved:.0f} ({100 * saved / store:.0f}%)")
    print("Wins without eBay:", sum(p["new"]["store"] != "eBay" and r["new"] < r["big"] for p, r in zip(products, rows)))
    print("Calculator changed the winner on:", calculator_changed_winner() or "none")
    print("Plausible range for the overall saving: {:.0f}% to {:.0f}%".format(*saving_range()))
