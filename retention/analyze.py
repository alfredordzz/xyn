"""The statistics SQL does not do: intervals, tests, a model to compare with, and the size of the next experiment.

    python3 analyze.py            # needs the views from sql/; connects with the usual PG* variables

Writes results.json, which the report and the charts read, so no number is typed by hand.
"""
from __future__ import annotations

import json
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
import psycopg2
import statsmodels.api as sm
from statsmodels.stats.power import NormalIndPower
from statsmodels.stats.proportion import proportion_confint, proportion_effectsize

HERE = Path(__file__).parent
warnings.filterwarnings("ignore", message="pandas only supports SQLAlchemy")
db = psycopg2.connect(dbname="retention")


def read(sql: str) -> pd.DataFrame:
    return pd.read_sql(sql, db)


def share(yes: pd.Series) -> dict[str, float]:
    low, high = proportion_confint(int(yes.sum()), len(yes), method="wilson")
    return {"n": len(yes), "pct": 100 * yes.mean(), "low": 100 * low, "high": 100 * high}


out: dict[str, object] = {}

# ---------------------------------------------------------------- the data
out["data"] = read("""
    select (select count(*) from raw.transactions)::int                               as raw_rows,
           (select count(*) from raw.transactions t, shop.second_extract s where t.row_id < s.starts_at and t.invoiced_at >= s.first_day)::int as repeated_rows,
           (select count(*) from shop.lines)::int                                     as lines,
           (select count(*) from shop.orders)::int                                    as orders,
           (select count(distinct customer_id) from shop.orders)::int                 as customers,
           (select round(sum(amount)) from shop.orders)::float                        as amount,
           (select 100.0 * sum(amount) filter (where customer_id is null) / sum(amount) from shop.lines where not is_cancellation)::float as pct_amount_no_customer
""").iloc[0].to_dict()

# ---------------------------------------------------------------- activation
new = read("select * from shop.new_customers")
new["group"] = pd.qcut(new.first_products.rank(method="first"), 4, labels=False)
out["activation"] = {"all": share(new.activated), "by_products": [
    {"from": int(g.first_products.min()), "to": int(g.first_products.max()), **share(g.activated)} for _, g in new.groupby("group")]}

# Bigger first orders also come at certain times of the year and from bigger customers. Does the number of products still
# matter with those held equal? Quarters go in one by one because the 90 days after a summer order fall in the autumn peak.
x = pd.DataFrame({"doubling the products": np.log2(new.first_products), "doubling the amount": np.log2(new.first_amount.astype(float)), "UK": new.is_uk.astype(float)})
x = pd.concat([x, pd.get_dummies(new.quarter.astype(str), drop_first=True, dtype=float)], axis=1)
fit = sm.Logit(new.activated.astype(float), sm.add_constant(x)).fit(disp=0)
ci = np.exp(fit.conf_int())
out["activation_model"] = {k: {"odds": float(np.exp(fit.params[k])), "low": float(ci.loc[k, 0]), "high": float(ci.loc[k, 1]), "p": float(fit.pvalues[k])} for k in list(x.columns)[:3]}
early, late = new[new.first_day.astype(str).str[5:7].isin(["07", "08", "09"])], new[~new.first_day.astype(str).str[5:7].isin(["07", "08", "09"])]
out["activation_summer"] = {"summer": share(early.activated), "rest": share(late.activated)}

# ---------------------------------------------------------------- reactivation
# One date per customer count would mix the same person several times, so intervals use one snapshot.
s = read("select * from shop.silent_customers where as_of = '2011-09-01'")
s["orders_group"] = pd.cut(s.orders, [0, 1, 4, 10_000], labels=["1", "2 to 4", "5 or more"])
out["silent"] = [{"silence": a[3:], "orders": str(b), **share(g.came_back)} for (a, b), g in s.groupby(["silence", "orders_group"], observed=True)]

# ---------------------------------------------------------------- whom to contact
c = read("select * from shop.ranked").astype({"spent": float, "average_order": float, "next_amount": float})
FEATURES = ["log_orders", "log_spent", "days_silent", "bought_same_season"]
c["log_orders"], c["log_spent"] = np.log(c.orders), np.log(c.spent)
c["bought_same_season"] = c.bought_same_season.astype(float)
dates = sorted(c.as_of.unique())
c["model"] = np.nan
for i, d in enumerate(dates[1:], 1):
    # trained only on earlier lists, whose 90 days had ended by then
    past, now = c[c.as_of < d], c.as_of == d
    m = sm.Logit(past.came_back.astype(float), sm.add_constant(past[FEATURES])).fit(disp=0)
    c.loc[now, "model"] = m.predict(sm.add_constant(c.loc[now, FEATURES], has_constant="add")).rank(ascending=False, method="first")
RULES = {"most_recent": "Most recent order", "most_spent": "Most money spent", "most_orders": "Most orders", "repeat_then_season": "Repeat buyers, same season first", "model": "Logistic model", "hindsight": "Hindsight"}
test = c[c.as_of > dates[0]].copy()
test["size"] = test.candidates // 5


def score(t: pd.DataFrame, rule: str) -> tuple[float, float, float]:
    """Across the three dates: percent of the list that came back, percent of all returns it holds, and of their money."""
    on = t[rule] <= t["size"]
    return 100 * t.came_back[on].mean(), 100 * t.came_back[on].sum() / t.came_back.sum(), 100 * t.next_amount[on].sum() / t.next_amount.sum()


out["benchmark"] = {"dates": [str(d) for d in dates[1:]], "candidates": len(test), "contacted": int((test.most_recent <= test["size"]).sum()), "random": 100 * test.came_back.mean(),
                    "rules": {RULES[r]: dict(zip(("pct_back", "pct_of_returns", "pct_of_money"), score(test, r))) for r in RULES}}
# The same customer can be on several dates: resample customers, not rows.
r = np.random.default_rng(0)
ids = test.customer_id.unique()
cols = {k: i for i, k in enumerate(RULES)}
flag = np.stack([(test[k] <= test["size"]).to_numpy(float) for k in RULES], 1)
back, money = test.came_back.to_numpy(float), test.next_amount.to_numpy(float)
code = pd.factorize(test.customer_id)[0]
boot = []
for _ in range(4000):
    w = np.bincount(r.integers(0, len(ids), len(ids)), minlength=len(ids))[code].astype(float)
    n = w @ flag
    boot.append(np.concatenate([100 * ((w * back) @ flag) / n, 100 * ((w * money) @ flag) / (w @ money)]))
B = np.array(boot)
k = len(RULES)
def gap(a: str, b: str, of: int) -> dict[str, float]:
    d = B[:, of * k + cols[a]] - B[:, of * k + cols[b]]
    return {"low": float(np.quantile(d, .025)), "high": float(np.quantile(d, .975))}
out["benchmark"]["gaps"] = {"season rule minus most orders, pct back": gap("repeat_then_season", "most_orders", 0), "season rule minus most recent, pct back": gap("repeat_then_season", "most_recent", 0),
                            "model minus season rule, pct back": gap("model", "repeat_then_season", 0), "most spent minus season rule, pct of money": gap("most_spent", "repeat_then_season", 1)}

# ---------------------------------------------------------------- the experiment that is missing
last = test[test.as_of == dates[-1]]
base_all, base_list = last.came_back.mean(), last.came_back[last.repeat_then_season <= last["size"]].mean()
def detectable(p: float, per_group: int) -> float:
    lifts = np.arange(.001, .4, .0005)
    power = [NormalIndPower().power(proportion_effectsize(p + z, p), per_group, .05) for z in lifts]
    return float(100 * lifts[np.argmax(np.array(power) >= .8)])
out["experiment"] = {"all_candidates": {"per_group": len(last) // 2, "base": 100 * base_all, "detects_points": detectable(base_all, len(last) // 2)},
                     "list_only": {"per_group": int(last["size"].iloc[0]) // 2, "base": 100 * base_list, "detects_points": detectable(base_list, int(last["size"].iloc[0]) // 2)}}
(HERE / "results.json").write_text(json.dumps(out, indent=1, default=float))
print(json.dumps(out, indent=1, default=float))
