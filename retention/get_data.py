"""Turns the public dataset into data/transactions.csv.

    git clone --depth 1 https://github.com/allanvc/onlineretail2 data/src
    python3 get_data.py

The same data is at https://doi.org/10.24432/C5CG6D (Chen, D., Online Retail II, UCI, CC BY 4.0) as an .xlsx file.
Nothing is cleaned here: every decision about the data is in sql/, where it can be read.
"""
from pathlib import Path

import pyreadr

DATA = Path(__file__).parent / "data"

df = pyreadr.read_r(str(DATA / "src/data/onlineretail2.rda"))["onlineretail2"]
df["CustomerID"] = df["CustomerID"].astype("Int64")
df["Quantity"] = df["Quantity"].astype("int64")
df.insert(0, "row_id", range(1, len(df) + 1))
df.to_csv(DATA / "transactions.csv", index=False)
print(f"{len(df):,} rows, {df.InvoiceDate.min()} to {df.InvoiceDate.max()}")
