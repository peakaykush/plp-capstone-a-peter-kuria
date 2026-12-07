# PLP Data Analytics Capstone (Track A): Duka Electronics Kenya — Omnichannel Retail & E-Commerce Performance

**Author:** Peter Kuria  
**Cohort:** 1 milliondevs 2026 Data Analytics  
**Email:** peakaykush@gmail.com  
**GitHub:** [peakaykush](https://github.com/peakaykush)  
**Repository:** [plp-capstone-a-peter-kuria](https://github.com/peakaykush/plp-capstone-a-peter-kuria)

---

## 1. Business Problem

**Duka Electronics Kenya** operates five regional retail branches (`Nairobi`, `Mombasa`, `Kisumu`, `Nakuru`, `Eldoret`) alongside an expanding `Online` e-commerce channel. Following rapid revenue scaling across 2025–2026, the **Chief Commercial Officer (CCO)** needed unified visibility into net realized margins, customer retention vs. churn, regional channel dynamics, and promotional ROI to guide Q3–Q4 2026 budget allocation.

**Big Idea:** Hardware volume leaders (`Laptops` and `Smartphones`) generate **73.9%** of top-line revenue yet only **54.6%** of gross profit due to thin 13%–14% margins, while blanket promotional discounts compress realized margin by **8.77 percentage points**. Redirecting promos toward high-margin `Audio & Wearables` (`37.4%` margin) and `Accessories` (`42.0%` margin) bundles—paired with upcountry Online fulfillment and At-Risk VIP win-back campaigns—unlocks **KES 14.5M–19.0M** in incremental annual gross profit.

---

## 2. Key Findings

1. **The Category Margin Paradox:** Across **15,625 validated orders** (`KES 781.75M` Net Revenue, `KES 143.64M` Gross Profit, `18.37%` blended margin), `Laptops` (`42.38%` revenue share, `13.01%` margin) and `Smartphones` (`31.51%` share, `14.33%` margin) dominate volume, whereas `Audio & Wearables` (`37.44%` margin) and `Accessories` (`42.00%` margin) generate **35.45% of total gross profit** (`KES 50.93M`) on just **16.82%** of revenue.
2. **Online Baskets Outperform In-Store (`+14.33%` AOV, $p = 1.78 \times 10^{-15}$):** Welch's two-sample t-test confirms Online Average Order Value (`KES 54,102.60`, $n=6,246$) significantly exceeds In-store AOV (`KES 47,321.08`, $n=9,379$) by **`+KES 6,781.52`** (`95% CI: [KES 5,113, KES 8,450]`).
3. **Regional Digital Divide ($\chi^2 = 169.48$, $p = 1.35 \times 10^{-35}$):** Nairobi (`44.02%` of orders; `47.73%` of revenue) and Mombasa (`44.13%` of orders) lead Online adoption, while Eldoret (`32.57%`), Kisumu (`33.29%`), and Nakuru (`34.88%`) trail by ~10 percentage points. **M-Pesa** accounts for **60.14%** of all payments.
4. **Blanket Promos Dilute Realized Margin (`-8.77` pts, $p = 6.69 \times 10^{-183}$):** Promotional orders average `18.50%` order-level gross margin vs. `27.27%` for standard orders, without increasing in-store unit attachment (`1.56` units/order in both cohorts).
5. **RFM Revenue Concentration & Win-Back Opportunity:** `Champions` (`27.97%` of buyers, $n=688$) drive **55.52%** of revenue (`KES 434.06M`). Meanwhile, `280` **At-Risk (High Value)** customers (`avg spend KES 292,752`, inactive `~173` days) hold `KES 81.97M` in historical purchasing power.

---

## 3. Tools & Technologies

* **Data Processing & Analysis:** Python 3.12, `pandas`, `numpy`, `scipy` (Welch's t-test, Mann-Whitney U, Chi-Square)
* **Database & Querying:** SQLite (`data/duka_retail.db`), SQL (`JOIN`, `GROUP BY ... HAVING`, CTEs, `LAG()`, `RANK()`)
* **Visualization & Reporting:** `matplotlib`, `seaborn`, `openpyxl` (filterable Excel workbook), multi-page PDF Executive Summary, Visual Report & Slide Deck

---

## 4. Dashboard & Visual Report

* **Interactive-Style Visual Report (PDF):** [`reports/visual_report.pdf`](reports/visual_report.pdf)
* **Executive Summary (2-Page PDF):** [`reports/executive_summary.pdf`](reports/executive_summary.pdf)
* **Demo Day Presentation (10 Slides):** [`reports/slides.pdf`](reports/slides.pdf)
* **Filterable Excel Workbook:** [`reports/stakeholder_summary.xlsx`](reports/stakeholder_summary.xlsx)

![Duka Electronics Kenya Performance Dashboard](reports/dashboard.png)

*(To publish interactively in Google Looker Studio, upload `data/clean/orders.csv`, `data/clean/products.csv`, and `data/clean/customers.csv` after running `notebooks/01_cleaning.ipynb`.)*

---

## 5. Live Video Presentation

Watch the full 10-minute Demo Day presentation (executive story + live code & SQL walk-through) on Loom:

* **Video Link:** [Duka Electronics Kenya Capstone Presentation (Loom)](https://www.loom.com/share/0fb005aa34ea47b7849a17918d9d303b)
* **Direct URL:** https://www.loom.com/share/0fb005aa34ea47b7849a17918d9d303b

---

## 6. Repository Structure

```text
plp-capstone-a-peter-kuria/
├── README.md                        # Project overview, key findings, dashboard & run instructions
├── requirements.txt                 # Exact Python library dependencies
├── .gitignore                       # Excludes *.db, raw/clean generated CSVs, caches
├── data/
│   ├── README.md                    # Data source, licence, schema grain & Ethics/Privacy Statement
│   └── generate_data.py             # Reproducible multi-table retail data generator (seed 202601)
├── src/
│   ├── __init__.py
│   └── cleaning.py                  # Reusable 6-dimension audit & SHA-256 pseudonymisation pipeline
├── notebooks/
│   ├── 01_cleaning.ipynb            # 6-dimension audit, cleaning log, PII removal & SQLite load
│   ├── 02_eda.ipynb                 # Univariate, bivariate, 18-mo time series & RFM segmentation
│   └── 03_analysis.ipynb            # SQL execution via pd.read_sql, KPI scorecard & hypothesis tests
├── sql/
│   └── queries.sql                  # 7 commented SQL queries (JOIN, GROUP BY HAVING, CTE, Window)
├── figures/                         # High-resolution PNG charts exported from notebooks
└── reports/
    ├── executive_summary.pdf        # 2-page executive decision summary
    ├── visual_report.pdf            # Single-page visual KPI & analytics dashboard
    ├── dashboard.png                # Dashboard preview image embedded above
    ├── slides.pdf                   # 10-slide Demo Day presentation deck
    └── stakeholder_summary.xlsx     # Multi-tab AutoFilter Excel workbook for stakeholders
```

---

## 7. How to Run Reproducibly

```bash
# 1. Clone the repository
git clone https://github.com/peakaykush/plp-capstone-a-peter-kuria.git
cd plp-capstone-a-peter-kuria

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run notebooks in order (automatically generates data, cleans PII, builds SQLite DB, and executes SQL/stats)
jupyter nbconvert --to notebook --execute --inplace notebooks/01_cleaning.ipynb
jupyter nbconvert --to notebook --execute --inplace notebooks/02_eda.ipynb
jupyter nbconvert --to notebook --execute --inplace notebooks/03_analysis.ipynb
```

---

## 8. Author Details

* **Name:** Peter Kuria
* **Cohort:** 1 milliondevs 2026 Data Analytics
* **Email:** peakaykush@gmail.com
* **GitHub:** [https://github.com/peakaykush](https://github.com/peakaykush)
