# Dataset Documentation & Privacy Statement

## 1. Data Source, Licence & Access Information

* **Dataset Name:** Extended Duka Electronics Kenya Omnichannel Retail Dataset
* **Track:** Track A — Retail and E-commerce Performance
* **Source:** Reproducible synthetic enterprise retail generator (`data/generate_data.py`, fixed seed `202601`), extending the PLP Data Analytics Duka Electronics schema into a multi-table 18-month relational dataset.
* **Date Accessed / Generated:** `2026-12-07`
* **Licence:** MIT / Educational Open Data Licence (all names, emails, phone numbers, and transaction figures are 100% synthetic and generated for educational portfolio analytics).
* **How to Generate:**
  ```bash
  python data/generate_data.py
  ```
  Running `notebooks/01_cleaning.ipynb` also invokes `data/generate_data.py` automatically if `data/raw/*.csv` files are not already present.

---

## 2. Relational Schema & Table Grain

| Table | File Path | Grain (1 Row Represents) | Raw Rows | Clean Rows | Primary Key | Foreign Keys |
| :--- | :--- | :--- | :---: | :---: | :--- | :--- |
| **customers** | `data/clean/customers.csv` | One unique registered retail customer | 2,500 | 2,500 | `customer_id` (pseudonymised) | None |
| **products** | `data/clean/products.csv` | One catalog electronics SKU | 24 | 24 | `product_id` | None |
| **orders** | `data/clean/orders.csv` | One validated order line-item (`2025-01-01` to `2026-06-30`) | 16,220 | 15,625 | `order_id` | `customer_id`, `product_id` |

### Key Analytical Fields Used
* **`customers`:** `customer_id` (salted SHA-256 token), `county`, `signup_date`, `acquisition_source`
* **`products`:** `product_id`, `product_name`, `category`, `unit_cost_kes`, `list_price_kes`, `target_margin_pct`
* **`orders`:** `order_id`, `order_date`, `order_month`, `order_quarter`, `customer_id`, `product_id`, `branch`, `channel`, `quantity`, `unit_price_kes`, `discount_pct`, `gross_revenue_kes`, `discount_amount_kes`, `net_revenue_kes`, `cogs_kes`, `gross_profit_kes`, `payment_method`, `promo_applied`

---

## 3. Ethics and Privacy Statement (Section 3.23 Compliance)

In accordance with data protection best practices and the **Kenya Data Protection Act (2019)** principles of data minimization and pseudonymisation:

1. **Personal & Sensitive Fields Identified in Raw Data:**
   * Direct personal identifiers present in `data/raw/customers.csv`: `full_name`, `email`, `phone_number`, and raw sequential account identifier `customer_id` (`CUST-0001`..`CUST-2500`).
   * Indirect quasi-identifiers: `county` combined with `signup_date` and transaction timestamps.
2. **Fields Removed or Pseudonymised in `src/cleaning.py`:**
   * **Removed (Dropped):** `full_name`, `email`, and `phone_number` are permanently stripped before any analytical tables, SQLite databases, or clean CSV files are written.
   * **Pseudonymised:** Raw `customer_id` values are transformed consistently across `customers` and `orders` using a one-way salted SHA-256 hash (`ANON-<10-hex-chars>`), preserving relational `JOIN` integrity for cohort and RFM analytics while preventing reverse lookup without the private salt.
   * **Excluded from Version Control:** Both `data/raw/*.csv` (containing synthetic PII) and `data/duka_retail.db` are excluded via `.gitignore`.
3. **Protection Against Re-Identification in Published Outputs:**
   * All charts, executive summaries (`reports/executive_summary.pdf`), visual dashboards (`reports/visual_report.pdf`), slide decks (`reports/slides.pdf`), and Excel workbooks (`reports/stakeholder_summary.xlsx`) report strictly **aggregated metrics** (by category, SKU, branch, channel, month, or RFM tier).
   * No individual customer rows, hashes, or single-person county-date slices are exposed in stakeholder deliverables, ensuring zero risk of individual identification.
