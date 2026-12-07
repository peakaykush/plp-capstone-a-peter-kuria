"""
Extended Duka Electronics Kenya Dataset Generator (Capstone Track A).
Generates three relational tables (customers, products, orders) covering 18 months
(Jan 2025 - Jun 2026) with realistic seasonal retail dynamics, margin structures,
synthetic PII fields (for privacy/pseudonymisation workflows), and controlled
data-quality anomalies across all six dimensions.

Usage:
    python data/generate_data.py
"""

from pathlib import Path
import numpy as np
import pandas as pd


def generate_all(output_dir: str | Path | None = None, seed: int = 202601) -> dict[str, Path]:
    """Generate raw customers, products, and orders CSV files reproducibly."""
    rng = np.random.default_rng(seed)

    if output_dir is None:
        raw_dir = Path(__file__).resolve().parent / "raw"
    else:
        raw_dir = Path(output_dir)
    raw_dir.mkdir(parents=True, exist_ok=True)

    # ------------------------------------------------------------------
    # 1. PRODUCTS TABLE (24 SKUs across 5 Categories)
    # ------------------------------------------------------------------
    catalog = [
        # (product_id, product_name, category, unit_cost_kes, list_price_kes, weight)
        ("SKU-101", "HP ProBook 450 G10", "Laptops", 66000, 78000, 0.060),
        ("SKU-102", "Lenovo ThinkPad E14", "Laptops", 71000, 84000, 0.050),
        ("SKU-103", "Dell Inspiron 15 3520", "Laptops", 53000, 63000, 0.055),
        ("SKU-104", "Apple MacBook Air M2", "Laptops", 118000, 138000, 0.025),
        ("SKU-105", "Asus VivoBook 15", "Laptops", 46000, 55000, 0.045),

        ("SKU-106", "Samsung Galaxy A55 5G", "Smartphones", 38500, 46000, 0.075),
        ("SKU-107", "Tecno Camon 30", "Smartphones", 23500, 28500, 0.085),
        ("SKU-108", "Xiaomi Redmi Note 13", "Smartphones", 20500, 25000, 0.090),
        ("SKU-109", "iPhone 15 128GB", "Smartphones", 96000, 114000, 0.025),
        ("SKU-110", "Infinix Note 40 Pro", "Smartphones", 26500, 32000, 0.065),

        ("SKU-111", "Sony WH-1000XM5 Headphones", "Audio & Wearables", 24000, 39000, 0.030),
        ("SKU-112", "JBL Flip 6 Speaker", "Audio & Wearables", 9200, 15500, 0.050),
        ("SKU-113", "Oraimo FreePods 4", "Audio & Wearables", 2100, 3800, 0.075),
        ("SKU-114", "Samsung Galaxy Watch 6", "Audio & Wearables", 20500, 33000, 0.025),
        ("SKU-115", "Amazfit GTS 4 Mini", "Audio & Wearables", 7800, 12500, 0.035),

        ("SKU-116", "Anker PowerCore 20,000mAh", "Accessories", 2900, 5200, 0.065),
        ("SKU-117", "Logitech MX Master 3S", "Accessories", 7600, 13000, 0.030),
        ("SKU-118", "TP-Link Archer AX23 Router", "Accessories", 4500, 7800, 0.040),
        ("SKU-119", "SanDisk 128GB USB-C Flash", "Accessories", 1100, 2200, 0.055),
        ("SKU-120", "Ugreen 65W GaN Fast Charger", "Accessories", 2300, 4200, 0.050),

        ("SKU-121", "LG 55-inch 4K Smart TV", "Home Electronics", 54000, 68000, 0.025),
        ("SKU-122", "Hisense 43-inch FHD TV", "Home Electronics", 26500, 34000, 0.035),
        ("SKU-123", "Ramtons 20L Microwave", "Home Electronics", 9200, 12500, 0.030),
        ("SKU-124", "Mika 4-Burner Cooker", "Home Electronics", 28000, 36000, 0.020),
    ]
    # Normalize weights just in case
    weights = np.array([row[5] for row in catalog], dtype=float)
    weights /= weights.sum()

    products_df = pd.DataFrame(
        [row[:5] for row in catalog],
        columns=["product_id", "product_name", "category", "unit_cost_kes", "list_price_kes"],
    )

    # ------------------------------------------------------------------
    # 2. CUSTOMERS TABLE (2,500 Customers with Synthetic PII)
    # ------------------------------------------------------------------
    n_customers = 2500
    first_names = [
        "Wanjiku", "Kamau", "Otieno", "Achieng", "Kiprop", "Chebet", "Mutua", "Njoroge",
        "Omondi", "Wambui", "Muthoni", "Kariuki", "Hassan", "Fatuma", "Mwangi", "Nyambura",
        "Barasa", "Nekesa", "Kiplagat", "Juma", "Ochieng", "Wanjiru", "Gathoni", "Cheruiyot"
    ]
    last_names = [
        "Kuria", "Muriuki", "Odhiambo", "Kibet", "Ndegwa", "Kimani", "Mohamed", "Abdi",
        "Wafula", "Simiyu", "Maina", "Karanja", "Naliaka", "Ruto", "Bett", "Mwendwa",
        "Ngugi", "Waweru", "Onyango", "Okello", "Korir", "Makori", "Gichuki", "Mutiso"
    ]
    counties = ["Nairobi", "Mombasa", "Kisumu", "Nakuru", "Eldoret"]
    county_probs = [0.40, 0.22, 0.14, 0.14, 0.10]
    acq_sources = ["Organic Search", "Social Media", "Referral", "Walk-In", "Email"]
    acq_probs = [0.24, 0.26, 0.20, 0.22, 0.08]

    cust_ids = [f"CUST-{i:04d}" for i in range(1, n_customers + 1)]
    fn_sample = rng.choice(first_names, n_customers)
    ln_sample = rng.choice(last_names, n_customers)
    full_names = [f"{fn} {ln}" for fn, ln in zip(fn_sample, ln_sample)]
    emails = [
        f"{fn.lower()}.{ln.lower()}{idx}@example-ke.co.ke"
        for idx, (fn, ln) in enumerate(zip(fn_sample, ln_sample), start=1)
    ]
    phones = [
        f"+2547{rng.integers(10, 99)}{rng.integers(100000, 999999)}"
        for _ in range(n_customers)
    ]
    cust_counties = rng.choice(counties, n_customers, p=county_probs)
    cust_sources = rng.choice(acq_sources, n_customers, p=acq_probs)

    # Signups span Sep 2024 to May 2026
    signup_offsets = rng.integers(0, 638, n_customers)
    signup_dates = (pd.Timestamp("2024-09-01") + pd.to_timedelta(signup_offsets, unit="D")).strftime("%Y-%m-%d")

    customers_df = pd.DataFrame({
        "customer_id": cust_ids,
        "full_name": full_names,
        "email": emails,
        "phone_number": phones,
        "county": cust_counties,
        "signup_date": signup_dates,
        "acquisition_source": cust_sources,
    })

    # Assign latent customer propensity (VIP repeaters vs occasional shoppers) for realistic RFM skew
    vip_mask = rng.random(n_customers) < 0.18
    cust_weights = np.where(vip_mask, 4.2, 1.0)
    # Dormant subset whose activity stops before Dec 2025 (creates genuine 'At Risk' / 'Hibernating')
    churned_mask = (~vip_mask) & (rng.random(n_customers) < 0.22)
    cust_weights /= cust_weights.sum()

    # ------------------------------------------------------------------
    # 3. ORDERS TABLE (16,000 Clean Core Orders + Controlled Anomalies)
    # ------------------------------------------------------------------
    n_base_orders = 16000
    date_range = pd.date_range("2025-01-01", "2026-06-30", freq="D")

    # Realistic seasonal weighting + YoY growth (~18% growth in H1 2026 vs H1 2025)
    month_multipliers = {
        (2025, 1): 1.05, (2025, 2): 0.95, (2025, 3): 0.92, (2025, 4): 1.10,
        (2025, 5): 0.96, (2025, 6): 0.80, (2025, 7): 0.92, (2025, 8): 0.98,
        (2025, 9): 1.02, (2025, 10): 1.08, (2025, 11): 1.45, (2025, 12): 1.60,
        (2026, 1): 1.24, (2026, 2): 1.14, (2026, 3): 1.12, (2026, 4): 1.32,
        (2026, 5): 1.16, (2026, 6): 0.95,
    }
    day_weights = np.array([
        month_multipliers[(d.year, d.month)] * (1.18 if d.day_of_week in (4, 5) else 1.0)
        for d in date_range
    ])
    day_weights /= day_weights.sum()

    chosen_cust_idx = rng.choice(n_customers, n_base_orders, p=cust_weights)
    order_cust_ids = customers_df["customer_id"].iloc[chosen_cust_idx].values
    cust_county_lookup = customers_df["county"].iloc[chosen_cust_idx].values
    cust_signup_lookup = pd.to_datetime(customers_df["signup_date"].iloc[chosen_cust_idx].values)

    # Sample order dates respecting signup date + churn window
    raw_order_dates_arr = rng.choice(date_range.to_numpy(), n_base_orders, p=day_weights).copy()
    for i in range(n_base_orders):
        s_date = cust_signup_lookup[i]
        cur_dt = pd.Timestamp(raw_order_dates_arr[i])
        if churned_mask[chosen_cust_idx[i]] and cur_dt > pd.Timestamp("2025-11-15"):
            cur_dt = pd.Timestamp("2025-01-01") + pd.Timedelta(days=int(rng.integers(0, 310)))
        if cur_dt < s_date:
            # Shift forward into valid range after signup
            max_days = max(1, (pd.Timestamp("2026-06-30") - s_date).days)
            cur_dt = s_date + pd.Timedelta(days=int(rng.integers(0, max_days + 1)))
        raw_order_dates_arr[i] = cur_dt.to_datetime64()
    raw_order_dates = pd.DatetimeIndex(raw_order_dates_arr)

    # Channel assignment: Online share grows over time and is higher in Nairobi/Mombasa
    is_2026 = (raw_order_dates.year == 2026)
    is_hub = np.isin(cust_county_lookup, ["Nairobi", "Mombasa"])
    online_prob = 0.30 + np.where(is_2026, 0.11, 0.0) + np.where(is_hub, 0.08, -0.04)
    channels = np.where(rng.random(n_base_orders) < online_prob, "Online", "In-store")

    # Product sampling: Online slightly more inclined toward Laptops/Accessories bundles
    prod_indices = rng.choice(len(catalog), n_base_orders, p=weights)
    prod_ids = products_df["product_id"].iloc[prod_indices].values
    base_prices = products_df["list_price_kes"].iloc[prod_indices].values.astype(float)
    prod_cats = products_df["category"].iloc[prod_indices].values

    # Quantities: higher for Accessories & Audio; mostly 1-2 for Laptops/TVs
    quantities = np.where(
        np.isin(prod_cats, ["Accessories", "Audio & Wearables"]),
        rng.choice([1, 2, 3, 4], n_base_orders, p=[0.42, 0.32, 0.16, 0.10]),
        rng.choice([1, 2, 3], n_base_orders, p=[0.74, 0.20, 0.06]),
    )
    # Online orders occasionally order +1 extra unit (bundle behavior)
    online_qty_boost = (channels == "Online") & (rng.random(n_base_orders) < 0.24)
    quantities = quantities + online_qty_boost.astype(int)

    # Promo campaign (15% targeted promo mostly Online & Q4/Q1)
    promo_prob = np.where(channels == "Online", 0.32, 0.14)
    promo_applied = (rng.random(n_base_orders) < promo_prob).astype(int)

    # Discount percentage
    discounts = np.where(
        promo_applied == 1,
        rng.choice([0.05, 0.10, 0.15, 0.20], n_base_orders, p=[0.20, 0.40, 0.30, 0.10]),
        rng.choice([0.00, 0.05], n_base_orders, p=[0.88, 0.12]),
    )

    # Minor realistic price variance +/- 3% around list price
    unit_prices = np.round(base_prices * rng.uniform(0.98, 1.02, n_base_orders) / 50) * 50

    # Payment method: M-Pesa dominates Online; Cash appears mainly In-store
    payment_methods = np.empty(n_base_orders, dtype=object)
    for i in range(n_base_orders):
        if channels[i] == "Online":
            payment_methods[i] = rng.choice(["M-Pesa", "Card", "Bank Transfer"], p=[0.72, 0.20, 0.08])
        else:
            payment_methods[i] = rng.choice(["M-Pesa", "Cash", "Card", "Bank Transfer"], p=[0.54, 0.26, 0.15, 0.05])

    orders_df = pd.DataFrame({
        "order_id": [f"ORD-{100001 + i}" for i in range(n_base_orders)],
        "order_date": raw_order_dates.strftime("%Y-%m-%d"),
        "customer_id": order_cust_ids,
        "product_id": prod_ids,
        "branch": cust_county_lookup,
        "channel": channels,
        "quantity": quantities,
        "unit_price_kes": unit_prices,
        "discount_pct": discounts,
        "payment_method": payment_methods,
        "promo_applied": promo_applied,
    })

    # ------------------------------------------------------------------
    # 4. INJECT CONTROLLED DATA-QUALITY ANOMALIES (ALL 6 DIMENSIONS)
    # ------------------------------------------------------------------
    # Dimension 1: Completeness (missing values in customers & orders)
    miss_email_idx = rng.choice(n_customers, 25, replace=False)
    customers_df.loc[miss_email_idx, "email"] = np.nan

    miss_pay_idx = rng.choice(n_base_orders, 360, replace=False)
    orders_df.loc[miss_pay_idx, "payment_method"] = np.nan

    miss_disc_idx = rng.choice(n_base_orders, 240, replace=False)
    orders_df.loc[miss_disc_idx, "discount_pct"] = np.nan

    # Dimension 2: Consistency (casing, whitespace, synonyms, mixed date strings)
    branch_dirty_idx = rng.choice(n_base_orders, 480, replace=False)
    for idx in branch_dirty_idx[:240]:
        orders_df.loc[idx, "branch"] = str(orders_df.loc[idx, "branch"]).lower() + " "
    for idx in branch_dirty_idx[240:]:
        orders_df.loc[idx, "branch"] = str(orders_df.loc[idx, "branch"]).upper()

    chan_dirty_idx = rng.choice(n_base_orders, 400, replace=False)
    for idx in chan_dirty_idx:
        val = orders_df.loc[idx, "channel"]
        orders_df.loc[idx, "channel"] = "online" if val == "Online" else rng.choice(["In Store", "in-store"])

    date_slash_idx = rng.choice(n_base_orders, 320, replace=False)
    orders_df.loc[date_slash_idx, "order_date"] = pd.to_datetime(
        orders_df.loc[date_slash_idx, "order_date"]
    ).dt.strftime("%d/%m/%Y")

    # Dimension 3: Validity (negative/zero quantities, impossible discounts, orphan customers, pre-signup dates)
    neg_qty_idx = rng.choice(n_base_orders, 115, replace=False)
    orders_df.loc[neg_qty_idx[:90], "quantity"] = -rng.integers(1, 3, 90)
    orders_df.loc[neg_qty_idx[90:], "quantity"] = 0

    bad_disc_idx = rng.choice(n_base_orders, 45, replace=False)
    orders_df.loc[bad_disc_idx[:25], "discount_pct"] = 0.85  # Unrealistic >60%
    orders_df.loc[bad_disc_idx[25:], "discount_pct"] = -0.10

    orphan_idx = rng.choice(n_base_orders, 70, replace=False)
    orders_df.loc[orphan_idx, "customer_id"] = "CUST-9999"

    # Pre-signup order date anomalies (chronology error)
    presignup_idx = rng.choice(n_base_orders, 85, replace=False)
    for idx in presignup_idx:
        if idx not in orphan_idx and idx not in date_slash_idx:
            cid = orders_df.loc[idx, "customer_id"]
            s_dt = pd.Timestamp(customers_df.loc[customers_df["customer_id"] == cid, "signup_date"].values[0])
            bad_dt = s_dt - pd.Timedelta(days=int(rng.integers(5, 45)))
            orders_df.loc[idx, "order_date"] = bad_dt.strftime("%Y-%m-%d")

    # Dimension 4: Accuracy (price entry typos: 10x or 0 KES)
    bad_price_idx = rng.choice(n_base_orders, 36, replace=False)
    orders_df.loc[bad_price_idx[:20], "unit_price_kes"] *= 10
    orders_df.loc[bad_price_idx[20:], "unit_price_kes"] = 0.0

    # Dimension 5: Timeliness (future typo dates beyond 2026-06-30 reporting cutoff)
    future_idx = rng.choice(n_base_orders, 28, replace=False)
    orders_df.loc[future_idx, "order_date"] = rng.choice(["2026-08-14", "2026-11-03", "2027-01-19"], 28)

    # Dimension 6: Uniqueness (220 duplicate POS retry rows)
    dup_rows = orders_df.sample(n=220, random_state=seed)
    orders_df = pd.concat([orders_df, dup_rows], ignore_index=True)

    # Shuffle orders so anomalies are naturally distributed
    orders_df = orders_df.sample(frac=1.0, random_state=seed).reset_index(drop=True)

    # Export raw CSVs
    cust_path = raw_dir / "customers.csv"
    prod_path = raw_dir / "products.csv"
    ord_path = raw_dir / "orders.csv"

    customers_df.to_csv(cust_path, index=False)
    products_df.to_csv(prod_path, index=False)
    orders_df.to_csv(ord_path, index=False)

    print(f"Generated raw datasets in {raw_dir}:")
    print(f"  customers.csv : {len(customers_df):,} rows")
    print(f"  products.csv  : {len(products_df):,} rows")
    print(f"  orders.csv    : {len(orders_df):,} rows")

    return {"customers": cust_path, "products": prod_path, "orders": ord_path}


if __name__ == "__main__":
    generate_all()
