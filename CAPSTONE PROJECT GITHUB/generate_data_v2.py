"""
V2: Bigger, deeper dataset for the restaurant capstone project.
Same 5 outlets, single city (Ahmedabad). Adds:
  - daily_item_sales   : item-level sales PER DAY (not aggregated) -> ~73k rows
  - staff               : headcount per outlet with roles/salaries
  - customer_reviews    : daily review records, Outlet C rating declines
                           in step with its food-cost creep (quality tie-in)
  - deliveries           : order-level delivery data across platforms

Keeps the same built-in stories from v1:
  - Outlet C food cost creep (29%->43%) + now also a rating decline
  - Outlet A AOV lift from month 10 (upsell program)
  - Outlet B labor cost creep -> trending to break-even
  - Weekend uplift, monsoon dip
"""
import numpy as np
import pandas as pd
from datetime import date

np.random.seed(42)

START = date(2024, 8, 1)
END = date(2026, 7, 24)
all_dates = pd.date_range(START, END, freq="D")
n_days = len(all_dates)

# ---------------- Outlets (single city) ----------------
outlets = pd.DataFrame([
    {"outlet_id": 1, "outlet_name": "Outlet A - MG Road",      "city": "Ahmedabad", "type": "Casual Dine", "seating_capacity": 60, "opening_date": "2021-03-15"},
    {"outlet_id": 2, "outlet_name": "Outlet B - Satellite",     "city": "Ahmedabad", "type": "Casual Dine", "seating_capacity": 45, "opening_date": "2021-09-01"},
    {"outlet_id": 3, "outlet_name": "Outlet C - Vastrapur",     "city": "Ahmedabad", "type": "Fine Dine",   "seating_capacity": 50, "opening_date": "2022-01-10"},
    {"outlet_id": 4, "outlet_name": "Outlet D - Prahlad Nagar", "city": "Ahmedabad", "type": "QSR",         "seating_capacity": 30, "opening_date": "2022-06-20"},
    {"outlet_id": 5, "outlet_name": "Outlet E - SG Highway",    "city": "Ahmedabad", "type": "Casual Dine", "seating_capacity": 55, "opening_date": "2023-02-01"},
])
outlets.to_csv("outlets.csv", index=False)

# ---------------- Daily Sales (outlet-level summary, kept from v1) ----------------
base_covers = {1: 180, 2: 130, 3: 150, 4: 220, 5: 160}
base_aov    = {1: 650, 2: 520, 3: 900, 4: 320, 5: 560}

daily_rows = []
for oid in outlets.outlet_id:
    for i, d in enumerate(all_dates):
        dow = d.dayofweek
        month = d.month
        weekend_mult = 1.35 if dow >= 5 else 1.0
        monsoon_mult = 0.85 if month in (6, 7, 8, 9) else 1.0
        growth_mult = 1 + (i / n_days) * 0.15
        noise = np.random.normal(1, 0.08)

        covers = max(10, base_covers[oid] * weekend_mult * monsoon_mult * growth_mult * noise)

        aov = base_aov[oid]
        if oid == 1 and i > 300:
            aov *= 1.18
        aov *= np.random.normal(1, 0.05)

        revenue = covers * aov
        daily_rows.append((oid, d.date().isoformat(), round(covers), round(revenue, 2), round(aov, 2)))

daily_sales = pd.DataFrame(daily_rows, columns=["outlet_id", "sale_date", "covers", "revenue", "avg_order_value"])
daily_sales.to_csv("daily_sales.csv", index=False)

# ---------------- Monthly Expenses (kept from v1) ----------------
months = pd.period_range(START, END, freq="M")
categories = ["food_cost", "labor", "rent", "utilities", "marketing", "maintenance"]

base_pct = {
    1: {"food_cost": 0.29, "labor": 0.22, "rent": 0.10, "utilities": 0.05, "marketing": 0.03, "maintenance": 0.02},
    2: {"food_cost": 0.30, "labor": 0.24, "rent": 0.11, "utilities": 0.05, "marketing": 0.02, "maintenance": 0.02},
    3: {"food_cost": 0.29, "labor": 0.23, "rent": 0.13, "utilities": 0.06, "marketing": 0.03, "maintenance": 0.02},
    4: {"food_cost": 0.32, "labor": 0.20, "rent": 0.09, "utilities": 0.04, "marketing": 0.03, "maintenance": 0.02},
    5: {"food_cost": 0.30, "labor": 0.22, "rent": 0.10, "utilities": 0.05, "marketing": 0.03, "maintenance": 0.02},
}

monthly_revenue = (
    daily_sales.assign(month=pd.to_datetime(daily_sales.sale_date).dt.to_period("M"))
    .groupby(["outlet_id", "month"])["revenue"].sum().reset_index()
)

last_6_months = months[-6:]
exp_rows = []
for _, r in monthly_revenue.iterrows():
    oid, month, rev = r.outlet_id, r.month, r.revenue
    pct = dict(base_pct[oid])

    if oid == 3 and month in last_6_months:
        idx = list(last_6_months).index(month)
        pct["food_cost"] = 0.29 + (0.41 - 0.29) * (idx + 1) / 6

    if oid == 2 and month in last_6_months:
        idx = list(last_6_months).index(month)
        pct["labor"] = 0.24 + 0.06 * (idx + 1) / 6

    for cat in categories:
        amt = rev * pct[cat] * np.random.normal(1, 0.04)
        exp_rows.append((oid, str(month), cat, round(amt, 2)))

expenses = pd.DataFrame(exp_rows, columns=["outlet_id", "month", "category", "amount"])
expenses.to_csv("expenses.csv", index=False)

# ---------------- Menu Items ----------------
menu_items = pd.DataFrame([
    {"item_id": 1,  "item_name": "Paneer Tikka",          "category": "Starter",  "cost_price": 90,  "selling_price": 260},
    {"item_id": 2,  "item_name": "Veg Biryani",            "category": "Main",     "cost_price": 110, "selling_price": 280},
    {"item_id": 3,  "item_name": "Butter Naan",            "category": "Bread",    "cost_price": 15,  "selling_price": 60},
    {"item_id": 4,  "item_name": "Dal Makhani",            "category": "Main",     "cost_price": 60,  "selling_price": 220},
    {"item_id": 5,  "item_name": "House Mocktail",         "category": "Beverage", "cost_price": 35,  "selling_price": 190},
    {"item_id": 6,  "item_name": "Chocolate Lava Cake",    "category": "Dessert",  "cost_price": 55,  "selling_price": 210},
    {"item_id": 7,  "item_name": "Masala Papad",           "category": "Starter",  "cost_price": 20,  "selling_price": 90},
    {"item_id": 8,  "item_name": "Veg Manchurian",         "category": "Starter",  "cost_price": 75,  "selling_price": 240},
    {"item_id": 9,  "item_name": "Paneer Butter Masala",   "category": "Main",     "cost_price": 100, "selling_price": 300},
    {"item_id": 10, "item_name": "Jeera Rice",              "category": "Main",     "cost_price": 40,  "selling_price": 150},
    {"item_id": 11, "item_name": "Cold Coffee",             "category": "Beverage", "cost_price": 30,  "selling_price": 160},
    {"item_id": 12, "item_name": "Gulab Jamun (2pc)",       "category": "Dessert",  "cost_price": 25,  "selling_price": 120},
    {"item_id": 13, "item_name": "Tandoori Platter",        "category": "Starter",  "cost_price": 220, "selling_price": 520},
    {"item_id": 14, "item_name": "Veg Fried Rice",          "category": "Main",     "cost_price": 70,  "selling_price": 220},
    {"item_id": 15, "item_name": "Fresh Lime Soda",         "category": "Beverage", "cost_price": 12,  "selling_price": 80},
    {"item_id": 16, "item_name": "Cheese Garlic Bread",     "category": "Starter",  "cost_price": 65,  "selling_price": 210},
    {"item_id": 17, "item_name": "Rajma Chawal",            "category": "Main",     "cost_price": 55,  "selling_price": 190},
    {"item_id": 18, "item_name": "Brownie with Ice Cream",  "category": "Dessert",  "cost_price": 70,  "selling_price": 230},
    {"item_id": 19, "item_name": "Masala Chaas",            "category": "Beverage", "cost_price": 10,  "selling_price": 70},
    {"item_id": 20, "item_name": "Chana Masala",            "category": "Main",     "cost_price": 50,  "selling_price": 180},
])
menu_items["margin_pct"] = round((menu_items.selling_price - menu_items.cost_price) / menu_items.selling_price * 100, 1)
menu_items.to_csv("menu_items.csv", index=False)

# popularity weight per item -> drives daily unit volume (creates star/plow-horse/puzzle/dog spread)
popularity = {
    1: 1.6, 2: 1.5, 4: 1.4, 9: 1.5, 3: 1.8,     # high volume
    5: 1.3, 6: 0.4, 12: 0.4, 18: 0.35, 13: 0.3,  # mixed / low volume, some high margin (puzzle)
    7: 1.2, 8: 1.3, 10: 1.1, 11: 1.2, 14: 1.1,
    15: 1.4, 16: 0.4, 17: 0.35, 19: 0.4, 20: 0.35,
}
pop_series = menu_items.item_id.map(popularity)
pop_weights = (pop_series / pop_series.sum()).values
items_per_cover = 1.8  # avg items ordered per cover

# ---------------- Daily Item-Level Sales (the "deeper" table) ----------------
item_rows = []
for oid in outlets.outlet_id:
    for i, d in enumerate(all_dates):
        # reuse this day's covers for this outlet from daily_sales
        covers = daily_sales.loc[(daily_sales.outlet_id == oid) & (daily_sales.sale_date == d.date().isoformat()), "covers"].values[0]
        total_units_today = max(5, int(covers * items_per_cover * np.random.normal(1, 0.1)))
        # split across items by popularity weight (multinomial)
        units_split = np.random.multinomial(total_units_today, pop_weights)
        for item_id, units in zip(menu_items.item_id, units_split):
            if units == 0:
                continue
            price = menu_items.loc[menu_items.item_id == item_id, "selling_price"].values[0]
            item_rows.append((oid, item_id, d.date().isoformat(), int(units), round(units * price, 2)))

daily_item_sales = pd.DataFrame(item_rows, columns=["outlet_id", "item_id", "sale_date", "units_sold", "item_revenue"])
daily_item_sales.to_csv("daily_item_sales.csv", index=False)

# ---------------- Staff ----------------
roles = [
    ("Chef",            35000, 55000),
    ("Sous Chef",       22000, 32000),
    ("Kitchen Helper",  12000, 16000),
    ("Server",          14000, 20000),
    ("Cashier",          16000, 22000),
    ("Manager",          40000, 60000),
    ("Cleaner",           10000, 13000),
]
staff_rows = []
staff_id = 1
for oid in outlets.outlet_id:
    headcount = np.random.randint(9, 13)
    for _ in range(headcount):
        role, lo, hi = roles[np.random.randint(len(roles))]
        salary = int(np.random.randint(lo, hi))
        hire_date = (START + pd.Timedelta(days=int(np.random.randint(0, 500)))).isoformat()
        staff_rows.append((staff_id, oid, role, salary, hire_date))
        staff_id += 1

staff = pd.DataFrame(staff_rows, columns=["staff_id", "outlet_id", "role", "monthly_salary", "hire_date"])
staff.to_csv("staff.csv", index=False)

# ---------------- Customer Reviews ----------------
review_rows = []
review_id = 1
last_6_start_idx = n_days - 183
for oid in outlets.outlet_id:
    for i, d in enumerate(all_dates):
        n_reviews_today = np.random.poisson(2)  # ~2 reviews/day/outlet on average
        for _ in range(n_reviews_today):
            base_rating = 4.3
            # Outlet C rating declines over the last 6 months, tracking the food-cost/quality issue
            if oid == 3 and i >= last_6_start_idx:
                progress = (i - last_6_start_idx) / 182
                base_rating = 4.3 - 1.3 * progress  # drifts from ~4.3 down to ~3.0
            rating = np.clip(np.random.normal(base_rating, 0.6), 1, 5)
            review_rows.append((review_id, oid, d.date().isoformat(), round(rating, 1)))
            review_id += 1

customer_reviews = pd.DataFrame(review_rows, columns=["review_id", "outlet_id", "review_date", "rating"])
customer_reviews.to_csv("customer_reviews.csv", index=False)

# ---------------- Deliveries ----------------
platforms = ["Zomato", "Swiggy", "In-house"]
platform_weights = [0.45, 0.45, 0.10]
delivery_rows = []
delivery_id = 1
for oid in outlets.outlet_id:
    for i, d in enumerate(all_dates):
        n_orders_today = max(0, int(np.random.normal(15, 4)))
        for _ in range(n_orders_today):
            platform = np.random.choice(platforms, p=platform_weights)
            order_value = round(np.random.normal(base_aov[oid] * 0.8, 80), 2)
            order_value = max(120, order_value)
            delivery_time = int(np.clip(np.random.normal(34, 8), 15, 75))
            delivery_rating = round(np.clip(np.random.normal(4.2, 0.7), 1, 5), 1)
            delivery_rows.append((delivery_id, oid, d.date().isoformat(), platform, order_value, delivery_time, delivery_rating))
            delivery_id += 1

deliveries = pd.DataFrame(delivery_rows, columns=["delivery_id", "outlet_id", "order_date", "platform", "order_value", "delivery_time_mins", "delivery_rating"])
deliveries.to_csv("deliveries.csv", index=False)

print("Rows generated:")
print(f"  outlets:            {len(outlets)}")
print(f"  daily_sales:        {len(daily_sales)}")
print(f"  expenses:           {len(expenses)}")
print(f"  menu_items:         {len(menu_items)}")
print(f"  daily_item_sales:   {len(daily_item_sales)}")
print(f"  staff:              {len(staff)}")
print(f"  customer_reviews:   {len(customer_reviews)}")
print(f"  deliveries:         {len(deliveries)}")
