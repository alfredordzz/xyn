"""The main numbers again, from the raw file and without SQL. Two ways of counting that agree are harder to get wrong."""
import json
from pathlib import Path

import pandas as pd
import psycopg2
import pytest

HERE = Path(__file__).parent


@pytest.fixture(scope="module")
def orders():
    t = pd.read_csv(HERE / "data/transactions.csv", parse_dates=["InvoiceDate"], dtype={"Invoice": str, "StockCode": str})
    jump = t.index[t.InvoiceDate.diff() < -pd.Timedelta(days=1)][0]
    t = t[(t.index >= jump) | (t.InvoiceDate < t.InvoiceDate[jump].normalize())]
    t = t[t.StockCode.str.match(r"(?:\d{5}|DCGS\d+)") & (t.Price > 0)].dropna(subset="CustomerID").reset_index(drop=True)
    t["StockCode"] = t.StockCode.str.upper()
    t["kept"] = t.Quantity
    buys = {k: g for k, g in t[~t.Invoice.str.startswith("C") & (t.Quantity > 0)].groupby(["CustomerID", "StockCode"])}
    back = pd.Series(0, index=t.index)
    for c in t[t.Invoice.str.startswith("C") & (t.Quantity < 0)].itertuples():
        g = buys.get((c.CustomerID, c.StockCode))
        if g is None:
            continue
        g = g[(g.InvoiceDate <= c.InvoiceDate) & (g.Quantity >= -c.Quantity)]
        if len(g):
            back[g.sort_values(["InvoiceDate", "row_id"]).index[-1]] -= c.Quantity
    t["kept"] = t.Quantity - back
    t = t[~t.Invoice.str.startswith("C") & (t.kept > 0)]
    t["day"], t["amount"] = t.InvoiceDate.dt.normalize(), t.kept * t.Price
    return t.groupby(["CustomerID", "day"], as_index=False).agg(amount=("amount", "sum"), products=("StockCode", "nunique"))


def sql(q):
    with psycopg2.connect(dbname="retention") as db, db.cursor() as c:
        c.execute(q)
        return c.fetchall()


def test_orders(orders):
    n, customers, amount = sql("select count(*), count(distinct customer_id), sum(amount) from shop.orders")[0]
    assert (len(orders), orders.CustomerID.nunique()) == (n, customers) and abs(orders.amount.sum() - float(amount)) < 1


def test_retention(orders):
    m = orders.day.dt.to_period("M")
    first = m.groupby(orders.CustomerID).transform("min")
    later = (m - first).map(lambda x: x.n)
    active = orders.assign(first=first, later=later).groupby(["first", "later"]).CustomerID.nunique()
    for cohort, n, k in sql("select cohort, months_later, active from shop.retention"):
        assert active.get((pd.Period(cohort, "M"), n), 0) == k


def test_activation(orders):
    o = orders.sort_values(["CustomerID", "day"]).assign(next=lambda d: d.groupby("CustomerID").day.shift(-1))
    f = o.groupby("CustomerID").head(1)
    f = f[(f.day >= "2010-06-01") & (f.day <= pd.Timestamp("2011-12-09") - pd.Timedelta(days=90))]
    assert (len(f), int(((f.next - f.day).dt.days <= 90).sum())) == sql("select count(*), count(*) filter (where activated) from shop.new_customers")[0]


def test_who_came_back(orders):
    d = pd.Timestamp("2011-09-01")
    past, later = orders[orders.day < d], orders[(orders.day >= d) & (orders.day < d + pd.Timedelta(days=90))]
    silent = (d - past.groupby("CustomerID").day.max()).dt.days
    ids = silent[(silent >= 91) & (silent <= 365)].index
    top = past[past.CustomerID.isin(ids)].groupby("CustomerID").amount.sum().sort_values(ascending=False).index[: len(ids) // 5]
    came = set(later.CustomerID)
    got = sql("select max(candidates), count(*) filter (where came_back), count(*) filter (where came_back and most_spent <= candidates / 5) from shop.ranked where as_of = '2011-09-01'")[0]
    assert (len(ids), sum(i in came for i in ids), sum(i in came for i in top)) == got


def test_no_number_in_the_report_is_stale():
    assert json.loads((HERE / "results.json").read_text())["data"]["orders"] == sql("select count(*) from shop.orders")[0][0]
