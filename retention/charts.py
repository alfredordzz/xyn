"""The four figures of the report. python3 charts.py, after analyze.py."""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
import psycopg2
from matplotlib.colors import LinearSegmentedColormap

HERE = Path(__file__).parent
R = json.loads((HERE / "results.json").read_text())
INK, SOFT, GRID, AXIS, BLUE, PALE = "#191919", "#666666", "#e7e7e7", "#c2c2c2", "#257de0", "#9dc8f7"
plt.rcParams.update({"font.family": "Liberation Sans", "font.size": 9, "axes.edgecolor": AXIS, "axes.labelcolor": SOFT, "xtick.color": SOFT, "ytick.color": INK,
                     "text.color": INK, "axes.spines.top": False, "axes.spines.right": False, "svg.fonttype": "none", "axes.axisbelow": True})


def save(fig, name):
    fig.savefig(HERE / f"charts/{name}.svg", bbox_inches="tight")
    fig.savefig(HERE / f"charts/{name}.png", dpi=160, bbox_inches="tight")
    plt.close(fig)


# 1. Retention by cohort
t = pd.read_sql("select cohort, customers, months_later, pct_active from shop.retention where months_later between 1 and 12", psycopg2.connect(dbname="retention"))
g = t.pivot(index="cohort", columns="months_later", values="pct_active").astype(float)
n = t.groupby("cohort").customers.first()
fig, ax = plt.subplots(figsize=(6.6, 4.6))
cmap = LinearSegmentedColormap.from_list("b", ["#f2f7fe", "#9dc8f7", "#257de0", "#0e3d7e"])
ax.pcolormesh(g.columns, range(len(g)), g, cmap=cmap, vmin=0, vmax=45, edgecolors="white", linewidth=1.5)
for i, (_, row) in enumerate(g.iterrows()):
    for m, v in row.items():
        if v == v:
            ax.text(m, i, f"{v:.0f}", ha="center", va="center", fontsize=7.5, color="white" if v > 24 else INK)
ax.set_yticks(range(len(g)), [f"{pd.Timestamp(c):%b %Y}  ({n[c]})" for c in g.index], fontsize=7.5)
ax.set_xticks(range(1, 13)); ax.invert_yaxis(); ax.tick_params(length=0)
ax.set_xlabel("Months after the first order"); ax.spines[:].set_visible(False)
save(fig, "1_retention")

# 2. Activation by size of the first basket
a = R["activation"]["by_products"]
fig, ax = plt.subplots(figsize=(3.3, 2.5))
ax.bar(range(4), [x["pct"] for x in a], width=.5, color=BLUE)
ax.errorbar(range(4), [x["pct"] for x in a], yerr=[[x["pct"] - x["low"] for x in a], [x["high"] - x["pct"] for x in a]], fmt="none", ecolor=INK, elinewidth=1, capsize=3)
for i, x in enumerate(a):
    ax.text(i, x["high"] + 1.2, f"{x['pct']:.0f}%", ha="center")
ax.set_xticks(range(4), [f"{x['from']}-{x['to']}" for x in a]); ax.set_ylim(0, 60); ax.set_yticks([0, 20, 40, 60], ["0", "20", "40", "60%"])
ax.grid(axis="y", color=GRID, lw=.8); ax.tick_params(length=0); ax.spines["left"].set_visible(False)
ax.set_xlabel("Different products in the first order")
save(fig, "2_activation")

# 3. Who comes back on their own
s = pd.DataFrame(R["silent"])
rows = [("up to 90 days", "Up to 90"), ("91 to 180 days", "91-180"), ("181 to 270 days", "181-270"), ("more than 270 days", "Over 270")]
fig, ax = plt.subplots(figsize=(3.3, 2.5))
for (o, c, name) in (("1", "#84b9f3", "1 order"), ("2 to 4", "#257de0", "2 to 4"), ("5 or more", "#0e3d7e", "5 or more")):
    v = [float(s[(s.silence == k) & (s.orders == o)].pct.iloc[0]) for k, _ in rows]
    ax.plot(range(4), v, color=c, lw=2, marker="o", ms=6, mec="white", mew=1.2)
    ax.text(-.12, v[0], name, ha="right", va="center", fontsize=8)
ax.set_xlim(-1.15, 3.2); ax.set_ylim(0, 90); ax.set_yticks([0, 30, 60, 90], ["0", "30", "60", "90%"]); ax.set_xticks(range(4), [b for _, b in rows], fontsize=8)
ax.grid(axis="y", color=GRID, lw=.8); ax.tick_params(length=0); ax.spines["left"].set_visible(False); ax.set_xlabel("Days since the last order")
save(fig, "3_silent")

# 4. The list against hindsight
b = R["benchmark"]["rules"]
order = ["Most recent order", "Most orders", "Repeat buyers, same season first", "Logistic model", "Most money spent", "Hindsight"]
v = [20.0] + [b[k]["pct_of_money"] for k in order]
fig, ax = plt.subplots(figsize=(6.6, 2.3))
ax.barh(range(7), v, height=.5, color=[PALE] + [PALE] * 4 + [BLUE, AXIS])
for i, x in enumerate(v):
    ax.text(x + 1, i, f"{x:.0f}%", va="center")
ax.set_yticks(range(7), ["Picked at random"] + order[:-1] + ["Hindsight (the ceiling)"]); ax.invert_yaxis()
ax.set_xlim(0, 100); ax.set_xticks([0, 25, 50, 75, 100], ["0", "25", "50", "75", "100%"]); ax.grid(axis="x", color=GRID, lw=.8); ax.tick_params(length=0); ax.spines["bottom"].set_visible(False)
ax.set_xlabel("Share of the money silent customers spent in the next 90 days")
save(fig, "4_benchmark")
