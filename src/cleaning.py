"""
Reusable Data Quality Audit, Privacy Pseudonymisation, and Cleaning Pipeline
for Duka Electronics Kenya (Track A Capstone).

Exposes:
    audit_raw_data(customers, products, orders, reporting_cutoff) -> pd.DataFrame
    clean_retail_data(customers, products, orders, reporting_cutoff, salt) -> tuple
"""

from __future__ import annotations

import hashlib
from typing import Tuple
import numpy as np
import pandas as pd


def _pseudonymise_id(raw_id: str, salt: str) -> str:
    """Return a deterministic 12-character salted SHA-256 customer token."""
    digest = hashlib.sha256(f"{salt}:{raw_id}".encode("utf-8")).hexdigest()
    return f"ANON-{digest[:10].upper()}"


def _parse_mixed_dates(series: pd.Series) -> pd.Series:
    """Parse ISO (YYYY-MM-DD) and slash (DD/MM/YYYY) date strings uniformly."""
    parsed_iso = pd.to_datetime(series, format="%Y-%m-%d", errors="coerce")
    mask_missing = parsed_iso.isna()
    if mask_missing.any():
        parsed_slash = pd.to_datetime(series[mask_missing], format="%d/%m/%Y", errors="coerce")
        parsed_iso.loc[mask_missing] = parsed_slash
    return parsed_iso


def audit_raw_data(
    customers: pd.DataFrame,
    products: pd.DataFrame,
    orders: pd.DataFrame,
    reporting_cutoff: str = "2026-06-30",
) -> pd.DataFrame:
    """
    Audit raw tables across all six data-quality dimensions:
    Completeness, Uniqueness, Validity, Consistency, Accuracy, and Timeliness.

    Returns a summary DataFrame documenting every detected issue.
    """
    cutoff_dt = pd.Timestamp(reporting_cutoff)
    parsed_dates = _parse_mixed_dates(orders["order_date"])

    # Normalize temporarily for audit checks
    branch_clean = orders["branch"].astype(str).str.strip().str.title()
    channel_clean = (
        orders["channel"]
        .astype(str)
        .str.strip()
        .str.lower()
        .replace({"in store": "In-store", "in-store": "In-store", "online": "Online"})
    )

    # Price check vs catalog list price
    ord_with_prod = orders.merge(products[["product_id", "list_price_kes"]], on="product_id", how="left")
    price_outliers = (
        (ord_with_prod["unit_price_kes"] <= 0)
        | (ord_with_prod["unit_price_kes"] > ord_with_prod["list_price_kes"] * 1.5)
        | (ord_with_prod["unit_price_kes"] < ord_with_prod["list_price_kes"] * 0.5)
    )

    # Chronological validity check against customer signup_date
    cust_signup = pd.to_datetime(customers.set_index("customer_id")["signup_date"], errors="coerce")
    mapped_signups = orders["customer_id"].map(cust_signup)
    pre_signup_mask = parsed_dates.notna() & mapped_signups.notna() & (parsed_dates < mapped_signups)

    issues = [
        {
            "Dimension": "Completeness",
            "Table": "customers",
            "Column": "email",
            "Issue": "Missing customer email addresses",
            "Rows_Affected": int(customers["email"].isna().sum()),
            "Action": "Drop PII column (email) during pseudonymisation",
        },
        {
            "Dimension": "Completeness",
            "Table": "orders",
            "Column": "payment_method",
            "Issue": "Null payment_method values",
            "Rows_Affected": int(orders["payment_method"].isna().sum()),
            "Action": "Impute missing values as 'Unknown'",
        },
        {
            "Dimension": "Completeness",
            "Table": "orders",
            "Column": "discount_pct",
            "Issue": "Null discount_pct values",
            "Rows_Affected": int(orders["discount_pct"].isna().sum()),
            "Action": "Impute null discount as 0.00 (no discount)",
        },
        {
            "Dimension": "Uniqueness",
            "Table": "orders",
            "Column": "order_id",
            "Issue": "Duplicate order_id rows from POS retry glitches",
            "Rows_Affected": int(orders.duplicated(subset=["order_id"], keep="first").sum()),
            "Action": "Drop duplicate order_id records keeping first occurrence",
        },
        {
            "Dimension": "Consistency",
            "Table": "orders",
            "Column": "branch",
            "Issue": "Mixed casing and trailing whitespace (e.g., 'nairobi ', 'NAIROBI')",
            "Rows_Affected": int((orders["branch"].astype(str) != branch_clean).sum()),
            "Action": "Strip whitespace and apply Title Case standardization",
        },
        {
            "Dimension": "Consistency",
            "Table": "orders",
            "Column": "channel",
            "Issue": "Inconsistent labels ('online', 'In Store', 'in-store')",
            "Rows_Affected": int((orders["channel"].astype(str) != channel_clean).sum()),
            "Action": "Map variants to canonical 'Online' and 'In-store'",
        },
        {
            "Dimension": "Consistency",
            "Table": "orders",
            "Column": "order_date",
            "Issue": "Mixed DD/MM/YYYY date strings alongside ISO YYYY-MM-DD",
            "Rows_Affected": int(orders["order_date"].astype(str).str.contains("/").sum()),
            "Action": "Parse all dates to standardized ISO YYYY-MM-DD",
        },
        {
            "Dimension": "Validity",
            "Table": "orders",
            "Column": "quantity",
            "Issue": "Non-positive quantities (<= 0, unprocessed returns/errors)",
            "Rows_Affected": int((orders["quantity"] <= 0).sum()),
            "Action": "Drop rows with quantity <= 0",
        },
        {
            "Dimension": "Validity",
            "Table": "orders",
            "Column": "discount_pct",
            "Issue": "Impossible discount rates (< 0 or > 0.50)",
            "Rows_Affected": int(
                orders["discount_pct"].notna().mul(
                    (orders["discount_pct"] < 0) | (orders["discount_pct"] > 0.50)
                ).sum()
            ),
            "Action": "Drop records with out-of-bounds discount rates",
        },
        {
            "Dimension": "Validity",
            "Table": "orders",
            "Column": "customer_id",
            "Issue": "Orphan customer_id foreign keys missing from customers table",
            "Rows_Affected": int((~orders["customer_id"].isin(customers["customer_id"])).sum()),
            "Action": "Drop orphan order records failing FK integrity",
        },
        {
            "Dimension": "Validity",
            "Table": "orders",
            "Column": "order_date",
            "Issue": "Order date strictly precedes customer signup_date",
            "Rows_Affected": int(pre_signup_mask.sum()),
            "Action": "Drop chronologically invalid pre-signup orders",
        },
        {
            "Dimension": "Accuracy",
            "Table": "orders",
            "Column": "unit_price_kes",
            "Issue": "Extreme price entry typos (0 KES or >1.5x / <0.5x catalog list price)",
            "Rows_Affected": int(price_outliers.sum()),
            "Action": "Drop price typo records outside +/-50% catalog tolerance",
        },
        {
            "Dimension": "Timeliness",
            "Table": "orders",
            "Column": "order_date",
            "Issue": f"Future-dated orders beyond cutoff ({reporting_cutoff})",
            "Rows_Affected": int((parsed_dates > cutoff_dt).sum()),
            "Action": "Drop out-of-window future typo dates",
        },
    ]

    return pd.DataFrame(issues)


def clean_retail_data(
    customers: pd.DataFrame,
    products: pd.DataFrame,
    orders: pd.DataFrame,
    reporting_cutoff: str = "2026-06-30",
    salt: str = "duka-ke-2026",
) -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """
    Apply deterministic data cleaning, schema validation, financial feature
    engineering, and PII pseudonymisation across all retail tables.

    Returns:
        (clean_customers, clean_products, clean_orders, cleaning_log)
    """
    log_entries = []

    def log_step(step_no: int, dimension: str, table: str, rule: str, before_n: int, after_n: int, notes: str):
        log_entries.append({
            "Step": step_no,
            "Dimension": dimension,
            "Table": table,
            "Rule_Applied": rule,
            "Rows_Before": before_n,
            "Rows_After": after_n,
            "Rows_Changed_or_Dropped": abs(before_n - after_n),
            "Notes": notes,
        })

    cust = customers.copy()
    prod = products.copy()
    ord_df = orders.copy()

    cutoff_dt = pd.Timestamp(reporting_cutoff)

    # 1. Deduplicate orders on order_id (Uniqueness)
    n0 = len(ord_df)
    ord_df = ord_df.drop_duplicates(subset=["order_id"], keep="first").reset_index(drop=True)
    log_step(1, "Uniqueness", "orders", "Drop duplicate order_id rows", n0, len(ord_df), "Removed POS double-submission retries")

    # 2. Standardize branch & channel strings (Consistency)
    dirty_branch_n = int((ord_df["branch"].astype(str) != ord_df["branch"].astype(str).str.strip().str.title()).sum())
    ord_df["branch"] = ord_df["branch"].astype(str).str.strip().str.title()
    log_step(2, "Consistency", "orders", "Standardize branch casing/whitespace", len(ord_df), len(ord_df), f"Normalized {dirty_branch_n} branch strings")

    chan_map = {"online": "Online", "in store": "In-store", "in-store": "In-store"}
    ord_df["channel"] = ord_df["channel"].astype(str).str.strip().str.lower().map(lambda x: chan_map.get(x, x.title()))
    log_step(3, "Consistency", "orders", "Canonicalize channel labels", len(ord_df), len(ord_df), "Standardized to 'Online' and 'In-store'")

    # 3. Parse mixed date formats & enforce timeliness cutoff (Consistency & Timeliness)
    ord_df["order_date_dt"] = _parse_mixed_dates(ord_df["order_date"])
    n0 = len(ord_df)
    ord_df = ord_df[ord_df["order_date_dt"].notna() & (ord_df["order_date_dt"] <= cutoff_dt)].copy()
    ord_df["order_date"] = ord_df["order_date_dt"].dt.strftime("%Y-%m-%d")
    log_step(4, "Timeliness", "orders", f"Enforce valid dates <= {reporting_cutoff}", n0, len(ord_df), "Parsed DD/MM/YYYY formats and removed future typos")

    # 4. Impute missing payment_method & discount_pct (Completeness)
    miss_pay = int(ord_df["payment_method"].isna().sum())
    ord_df["payment_method"] = ord_df["payment_method"].fillna("Unknown")
    miss_disc = int(ord_df["discount_pct"].isna().sum())
    ord_df["discount_pct"] = ord_df["discount_pct"].fillna(0.0)
    log_step(5, "Completeness", "orders", "Impute null payment_method & discount_pct", len(ord_df), len(ord_df), f"Imputed {miss_pay} payment_method='Unknown' and {miss_disc} discount_pct=0.0")

    # 5. Enforce valid quantity (> 0) and discount_pct in [0, 0.50] (Validity)
    n0 = len(ord_df)
    ord_df = ord_df[(ord_df["quantity"] > 0) & (ord_df["discount_pct"] >= 0.0) & (ord_df["discount_pct"] <= 0.50)].copy()
    log_step(6, "Validity", "orders", "Remove non-positive quantities & invalid discounts", n0, len(ord_df), "Dropped quantity <= 0 and discount_pct outside [0, 0.50]")

    # 6. Enforce referential integrity & chronological order >= signup_date (Validity)
    n0 = len(ord_df)
    cust["signup_date_dt"] = pd.to_datetime(cust["signup_date"])
    ord_df = ord_df.merge(cust[["customer_id", "signup_date_dt"]], on="customer_id", how="inner")
    ord_df = ord_df[ord_df["order_date_dt"] >= ord_df["signup_date_dt"]].copy()
    log_step(7, "Validity", "orders", "Enforce customer FK & order_date >= signup_date", n0, len(ord_df), "Removed orphan customer_ids and pre-signup transactions")

    # 7. Remove extreme unit price typos outside +/-50% of catalog list price (Accuracy)
    n0 = len(ord_df)
    ord_df = ord_df.merge(prod[["product_id", "list_price_kes", "unit_cost_kes"]], on="product_id", how="inner")
    valid_price_mask = (
        (ord_df["unit_price_kes"] >= ord_df["list_price_kes"] * 0.50)
        & (ord_df["unit_price_kes"] <= ord_df["list_price_kes"] * 1.50)
    )
    ord_df = ord_df[valid_price_mask].copy()
    log_step(8, "Accuracy", "orders", "Filter unit_price_kes within +/-50% list price", n0, len(ord_df), "Removed 0 KES and 10x price entry typos")

    # 8. Engineer commercial & margin metrics + time dimensions
    ord_df["gross_revenue_kes"] = (ord_df["quantity"] * ord_df["unit_price_kes"]).round(2)
    ord_df["discount_amount_kes"] = (ord_df["gross_revenue_kes"] * ord_df["discount_pct"]).round(2)
    ord_df["net_revenue_kes"] = (ord_df["gross_revenue_kes"] - ord_df["discount_amount_kes"]).round(2)
    ord_df["cogs_kes"] = (ord_df["quantity"] * ord_df["unit_cost_kes"]).round(2)
    ord_df["gross_profit_kes"] = (ord_df["net_revenue_kes"] - ord_df["cogs_kes"]).round(2)
    ord_df["order_month"] = ord_df["order_date_dt"].dt.strftime("%Y-%m")
    ord_df["order_quarter"] = ord_df["order_date_dt"].dt.to_period("Q").astype(str)

    # 9. Privacy & Pseudonymisation (Section 3.23)
    # Map customer_id to deterministic salted SHA-256 token and drop direct PII
    id_map = {cid: _pseudonymise_id(cid, salt) for cid in cust["customer_id"].unique()}
    cust["customer_id"] = cust["customer_id"].map(id_map)
    ord_df["customer_id"] = ord_df["customer_id"].map(id_map)

    pii_cols = [c for c in ["full_name", "email", "phone_number"] if c in cust.columns]
    cust_clean = cust.drop(columns=pii_cols + ["signup_date_dt"]).copy()
    log_step(
        9,
        "Privacy / Ethics",
        "customers & orders",
        "Drop PII (full_name, email, phone) & pseudonymise customer_id",
        len(cust_clean),
        len(cust_clean),
        f"Dropped {pii_cols}; applied salted SHA-256 token across tables",
    )

    # Select clean order columns
    order_cols = [
        "order_id", "order_date", "order_month", "order_quarter",
        "customer_id", "product_id", "branch", "channel",
        "quantity", "unit_price_kes", "discount_pct",
        "gross_revenue_kes", "discount_amount_kes", "net_revenue_kes",
        "cogs_kes", "gross_profit_kes", "payment_method", "promo_applied",
    ]
    orders_clean = ord_df[order_cols].sort_values(["order_date", "order_id"]).reset_index(drop=True)
    products_clean = prod.copy()

    # Add gross margin percentage on products catalog for reference
    products_clean["target_margin_pct"] = (
        (products_clean["list_price_kes"] - products_clean["unit_cost_kes"])
        / products_clean["list_price_kes"] * 100
    ).round(2)

    cleaning_log = pd.DataFrame(log_entries)
    return cust_clean, products_clean, orders_clean, cleaning_log
