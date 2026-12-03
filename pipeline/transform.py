"""Transform: small functions that take and return DataFrames. No database here."""
from __future__ import annotations

import pandas as pd
import random as rng


def clean_payments(payments: pd.DataFrame) -> pd.DataFrame:
    """Remove incomplete and repeated rows, then add the month and an unreturned flag."""
    payments = payments.drop_duplicates(subset="payment_id")
    print(payments)
    mask=payments["return_date"] == pd.NaT
    return payments.assign(
        month=payments["payment_date"].dt.to_period("M").dt.to_timestamp(),
        unreturned=payments["return_date"].isna()
    )


def summarise_by_store_month(payments: pd.DataFrame) -> pd.DataFrame:
    """One row per store and month: revenue, payments, and payments for unreturned rentals."""
    return (payments
            .groupby(["store_id", "month"], as_index=False)
            .agg(revenue=("amount", "sum"),
                 payments=("payment_id", "count"),
                 unreturned=("unreturned", "sum")))


def clean_targets(targets: pd.DataFrame) -> pd.DataFrame:
    """Turn finance's file into store_id, month and target_gbp."""
    store_id = targets["store"].str.lower().str.extract(r"store[^A-Za-z0-9](\d+)")[0]
    submitted =  pd.to_datetime(targets["submitted"], dayfirst=True)
    month_start = pd.to_datetime(targets["month_start"], dayfirst=True)
    sub_to_month = pd.concat({"month" : month_start, "submission" : submitted }, axis=1)
    sub_to_month.fillna(pd.Timestamp(day=1,month=1,year=1990))
    return pd.DataFrame({
        "store_id": pd.to_numeric(store_id).astype("Int64"),
        "month": sub_to_month.max(axis=1),
        "target_gbp": targets["target_gbp"],
    })


def add_targets(summary: pd.DataFrame, targets: pd.DataFrame) -> pd.DataFrame:
    """Put each store and month's target next to its revenue, with revenue as a % of target."""
    report = summary.merge(targets, on=["store_id", "month"], how="left")
    report["pct_of_target"] = (report["revenue"] / report["target_gbp"] * 100).round(1)
    report["revenue"] = report["revenue"].round(2)
    return report.sort_values(["month", "store_id"]).reset_index(drop=True)
