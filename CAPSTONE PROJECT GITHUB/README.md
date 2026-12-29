# Restaurant Chain Profitability Analytics — Capstone Project

## Business problem
A 5-outlet restaurant chain in Ahmedabad needs to know which outlets are
heading toward profit and which are heading toward loss, what's driving
their margins, and which menu items to promote, reprice, or drop.

## Dataset (simulated, v2 — bigger & deeper)
Synthetic data modeled on realistic Indian casual-dine / fine-dine / QSR
cost structures, single city (Ahmedabad), 5 outlets, ~24 months
(Aug 2024 – Jul 2026). Built-in patterns give the analysis real findings
to uncover:

- **Outlet C (Vastrapur)** — food cost % rises from ~29% to ~43% over the
  last 6 months, **and** its average customer rating falls from ~4.1 to
  ~3.0 over the same window — a cost-cutting-hurts-quality story with
  two independent data sources confirming it
- **Outlet A (MG Road)** — average order value jumps ~18% after month 10
  (simulated dessert/beverage upsell program)
- **Outlet B (Satellite)** — labor cost creeping up in the last 6 months,
  trending toward break-even
- **Seasonality** — weekend uplift (+35%) and monsoon dip (Jun–Sep, -15%)
  across all outlets
- **Menu items** — 20 items spread across all 4 menu-engineering quadrants
  (star / plow-horse / puzzle / dog), now driven by real daily unit sales
  rather than a pre-aggregated table

## Files
| File | Rows | Description |
|---|---|---|
| `outlets.csv` | 5 | Outlet master data |
| `daily_sales.csv` | 3,615 | Daily revenue, covers, AOV per outlet |
| `expenses.csv` | 720 | Monthly cost by category per outlet |
| `menu_items.csv` | 20 | Menu item cost/selling price/margin |
| `daily_item_sales.csv` | ~72,000 | **Item-level sales, per day, per outlet** |
| `staff.csv` | ~53 | Staff roster, role, salary, hire date per outlet |
| `customer_reviews.csv` | ~7,300 | Daily review records with rating (1–5) |
| `deliveries.csv` | ~52,000 | Order-level delivery data (Zomato/Swiggy/In-house) |
| `restaurant_analytics.db` | — | SQLite DB, all 8 tables pre-loaded |
| `schema.sql` | — | Table definitions + 6 example starter queries |
| `generate_data_v2.py` | — | The generation script itself, editable |

Total: **~136,000 rows** across 8 tables.

## How to use
1. **SQL**: open `restaurant_analytics.db` in DB Browser for SQLite, or
   `sqlite3 restaurant_analytics.db`. Starter queries are in `schema.sql`.
2. **Python**: load CSVs with pandas, or connect to the `.db` file with
   `sqlite3`/`sqlalchemy` for feature engineering and modeling. With
   ~72k rows in `daily_item_sales`, this is enough volume to do proper
   time-series and clustering work, not just a toy table.
3. **Power BI**: connect directly to `restaurant_analytics.db` (via ODBC)
   or import the CSVs.

## Suggested next steps
1. Run the cost-variance, rating-trend, and delivery-platform queries in
   `schema.sql`
2. Build the menu-engineering quadrant classification in Python using
   `daily_item_sales` aggregated by item
3. Train a model to flag "at-risk" outlets (declining margin + declining
   rating trend together — a stronger signal than either alone)
4. Build the Power BI dashboard: portfolio overview → outlet drill-through
   → menu matrix → delivery platform performance → risk/growth insights

## Findings & Recommendation
*(Fill in after running your analysis — see the project chat for the
write-up structure: Business Problem → Approach → Findings → Insight)*
