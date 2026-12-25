"""Draw the audit chart. Needs matplotlib. Run: python3 benchmark/chart.py"""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from summarize import load, pct, total

plt.rcParams["font.family"] = ["Inter", "DejaVu Sans"]
plt.rcParams["text.parse_math"] = False
_, rows = load()
wins = sorted((r for r in rows if r["new"] < r["big"]), key=lambda r: -pct(r["big"], r["new"]))
ties = [r for r in rows if r["new"] == r["big"]]
store, ours = total(rows, "big"), total(rows, "new")
SHORT = {"Bose QC Ultra (2nd gen)": "Bose QC Ultra", "Theragun Mini (3rd gen)": "Theragun Mini",
         "Levi's 501 jeans 32x32": "Levi's 501 jeans", "Kindle Paperwhite 16GB (2026)": "Kindle Paperwhite",
         "Xbox Series X 1TB (disc)": "Xbox Series X", "DeWalt DCD771C2 drill": "DeWalt drill",
         "Stanley Quencher 40 oz": "Stanley Quencher", "Apple Watch SE 3 40mm": "Apple Watch SE 3",
         "Ray-Ban Wayfarer RB2140": "Ray-Ban Wayfarer", "Shark Navigator NV352": "Shark Navigator"}
short = lambda r: SHORT.get(r["name"], r["name"])

THEMES = {
    "light": dict(bg="#ffffff", ink="#191919", dim="#5c5c5c", bar="#257de0"),
    "dark": dict(bg="#191919", ink="#efefef", dim="#adadad", bar="#338ced"),
}
W, ROW, TOP, BOTTOM = 10, .43, 2.15, 1.75


def draw(mode, c):
    H = TOP + ROW * len(wins) + BOTTOM
    fig = plt.figure(figsize=(W, H), dpi=180, facecolor=c["bg"])
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, W); ax.set_ylim(H, 0); ax.axis("off")

    def text(x, y, s, size, color="ink", **k):
        ax.text(x, y, s, fontsize=size, color=c[color], **{"va": "center", **k})

    text(.4, .52, f"TrueCost was cheaper on {len(wins)} of {len(rows)} products", 25, weight="bold")
    text(.4, 1.05, "Compared with the best new price at Amazon, Walmart, Best Buy or Target", 15, "dim")
    text(8.05, 1.75, "Best store", 13, "dim", ha="right")
    text(9.6, 1.75, "TrueCost", 13, "dim", ha="right")

    left, scale = 3.25, 3.0 / pct(wins[0]["big"], wins[0]["new"])
    for i, r in enumerate(wins):
        y, saved = TOP + ROW * i, pct(r["big"], r["new"])
        text(left - .15, y, short(r), 14.5, ha="right")
        ax.add_patch(Rectangle((left, y - .145), saved * scale, .29, color=c["bar"], lw=0))
        text(left + saved * scale + .1, y, f"{saved:.0f}%", 14.5, weight="bold")
        text(8.05, y, f"${r['big']:,.0f}", 14.5, "dim", ha="right")
        text(9.6, y, f"${r['new']:,.0f}", 14.5, weight="bold", ha="right")

    y = TOP + ROW * len(wins) + .05
    ax.plot([.4, 9.6], [y, y], color=c["dim"], lw=.8, alpha=.5)
    text(.4, y + .34, f"All {len(rows)} together", 15.5, weight="bold")
    text(left, y + .34, f"{pct(store, ours):.0f}% saved", 15.5, weight="bold")
    text(8.05, y + .34, f"${store:,.0f}", 15.5, "dim", ha="right")
    text(9.6, y + .34, f"${ours:,.0f}", 15.5, weight="bold", ha="right")
    names = [short(r) for r in ties]
    text(.4, y + .83, f"Tied on {len(ties)}: " + ", ".join(names[:5]) + ",", 12, "dim")
    text(.4, y + 1.07, ", ".join(names[5:]), 12, "dim")
    text(.4, y + 1.38, "New items, delivered, with Texas average sales tax. Savings came from vetted eBay listings. Dec 24 and 25, 2026.", 12, "dim")
    fig.savefig(Path(__file__).parent / f"savings-{mode}.png", facecolor=c["bg"])
    plt.close(fig)


for mode, colors in THEMES.items():
    draw(mode, colors)
