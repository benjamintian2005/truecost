"""Draw the audit chart. Needs matplotlib. Run: python3 benchmark/chart.py"""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from summarize import load, pct

plt.rcParams["font.family"] = ["Inter", "DejaVu Sans"]
plt.rcParams["text.parse_math"] = False
data, rows = load()
rows.sort(key=lambda r: (-pct(r["big"], r["new"]), -pct(r["big"], r["best"])))
no_returns = {p["name"] for p in data["products"] if p["new"].get("returns") == "none"}
big, new, best = (sum(r[k] for r in rows) for k in ("big", "new", "best"))
wins = sum(r["new"] < r["big"] for r in rows)

THEMES = {
    "light": dict(bg="#ffffff", ink="#191919", dim="#666666", grid="#e8e8e8", bar="#257de0", extra="#b5d4f7"),
    "dark": dict(bg="#191919", ink="#efefef", dim="#a6a6a6", grid="#333333", bar="#338ced", extra="#234a75"),
}


def draw(mode, c):
    fig = plt.figure(figsize=(12, 10.6), dpi=160, facecolor=c["bg"])
    T = lambda x, y, s, size=12, color="ink", **k: fig.text(x, y, s, fontsize=size, color=c[color], **k)
    T(.04, .945, f"TrueCost beat the best big-store price on {wins} of {len(rows)} products", 23, weight="bold")
    T(.04, .915, "Real delivered cost compared with the cheapest new price at Amazon, Walmart, Best Buy or Target. "
      "Products drawn at random.", 12, "dim")
    for x, value, label in ((.04, f"{wins} wins, {len(rows) - wins} ties", "brand new vs the four stores"),
                            (.36, f"${big - new:,.0f} saved", f"brand new, all 12 items: ${big:,.0f} to ${new:,.0f}"),
                            (.68, f"${big - best:,.0f} saved", f"with good open-box and refurbished: ${best:,.0f}")):
        T(x, .848, value, 24, weight="bold")
        T(x, .823, label, 11.5, "dim")

    ax = fig.add_axes([.265, .125, .54, .625], facecolor=c["bg"])
    ax.set_xlim(0, 50); ax.set_ylim(len(rows) - .45, -.55)
    for g in (10, 20, 30, 40, 50):
        ax.axvline(g, color=c["grid"], lw=1, zorder=0)
    ax.axvline(0, color=c["dim"], lw=1.2, zorder=4)
    for i, r in enumerate(rows):
        n, b = pct(r["big"], r["new"]), pct(r["big"], r["best"])
        h = .54
        if n > 0:
            ax.add_patch(Rectangle((0, i - h / 2), n, h, color=c["bar"], lw=0, zorder=3))
        if b - n > .5:
            ax.add_patch(Rectangle((n + (.2 if n else 0), i - h / 2), b - n - (.2 if n else 0), h, color=c["extra"], lw=0, zorder=3))
        name = r["name"] + (" †" if r["name"] in no_returns else "")
        ax.text(-1, i, name, ha="right", va="center", fontsize=12.5, color=c["ink"])
        if n > 0:
            ax.text(n - .6, i, f"{n:.0f}%", ha="right", va="center", fontsize=12, weight="bold", color="#ffffff", zorder=5)
        end = f"{b:.0f}%" if b - n > .5 else ("" if n else "Tie")
        ax.text(max(b, n) + .7, i, ("Tie when new, " + end) if not n and end != "Tie" else end,
                va="center", fontsize=12, color=c["ink"] if end != "Tie" else c["dim"])
        ax.text(56.5, i, f"${r['big']:,.0f}", ha="right", va="center", fontsize=12, color=c["dim"], clip_on=False)
        ax.text(62.5, i, f"${r['new']:,.0f}", ha="right", va="center", fontsize=12, weight="bold", color=c["ink"], clip_on=False)
    ax.text(56.5, -.85, "Best store", ha="right", fontsize=10.5, color=c["dim"], clip_on=False)
    ax.text(62.5, -.85, "TrueCost", ha="right", fontsize=10.5, color=c["dim"], clip_on=False)
    ax.set_xticks([0, 10, 20, 30, 40, 50], ["0%", "10%", "20%", "30%", "40%", "50%"], fontsize=11, color=c["dim"])
    ax.tick_params(length=0, pad=6); ax.set_yticks([])
    for s in ax.spines.values():
        s.set_visible(False)

    fig.patches.append(Rectangle((.265, .777), .014, .011, transform=fig.transFigure, color=c["bar"], lw=0))
    T(.285, .777, "Saved, brand new", 11.5)
    fig.patches.append(Rectangle((.435, .777), .014, .011, transform=fig.transFigure, color=c["extra"], lw=0))
    T(.455, .777, "Saved with open-box, refurbished or cosmetic flaws", 11.5)

    T(.04, .058, "† The new item's seller takes no returns. Counting only sellers that do, TrueCost was cheaper on "
      f"{sum(r['returnable'] < r['big'] for r in rows)} items and saved ${big - sum(r['returnable'] for r in rows):,.0f}.", 10.5, "dim")
    T(.04, .038, "TrueCost also checks the four stores, so its worst possible result is a tie. The savings came from vetted eBay listings.", 10.5, "dim")
    T(.04, .018, "One day of prices, December 24, 2026. Costs include Texas average sales tax. Dollar columns are for new items.", 10.5, "dim")
    fig.savefig(Path(__file__).parent / f"savings-{mode}.png", facecolor=c["bg"])
    plt.close(fig)


for mode, colors in THEMES.items():
    draw(mode, colors)
