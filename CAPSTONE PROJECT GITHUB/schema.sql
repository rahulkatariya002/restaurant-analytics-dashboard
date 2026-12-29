-- Restaurant Chain Profitability Analytics — Schema
-- 5 outlets, ~24 months of daily sales, monthly expenses, and item-level sales

CREATE TABLE outlets (
    outlet_id        INTEGER PRIMARY KEY,
    outlet_name      TEXT NOT NULL,
    city             TEXT,
    type             TEXT,          -- Casual Dine / Fine Dine / QSR
    seating_capacity INTEGER,
    opening_date     DATE
);

CREATE TABLE daily_sales (
    outlet_id        INTEGER REFERENCES outlets(outlet_id),
    sale_date        DATE,
    covers           INTEGER,       -- number of customers served
    revenue          NUMERIC(12,2),
    avg_order_value  NUMERIC(10,2)
);

CREATE TABLE expenses (
    outlet_id        INTEGER REFERENCES outlets(outlet_id),
    month            TEXT,          -- 'YYYY-MM'
    category         TEXT,          -- food_cost / labor / rent / utilities / marketing / maintenance
    amount           NUMERIC(12,2)
);

CREATE TABLE menu_items (
    item_id          INTEGER PRIMARY KEY,
    item_name        TEXT,
    category         TEXT,          -- Starter / Main / Bread / Beverage / Dessert
    cost_price       NUMERIC(8,2),
    selling_price    NUMERIC(8,2),
    margin_pct       NUMERIC(5,1)
);

CREATE TABLE daily_item_sales (
    outlet_id        INTEGER REFERENCES outlets(outlet_id),
    item_id          INTEGER REFERENCES menu_items(item_id),
    sale_date        DATE,
    units_sold        INTEGER,
    item_revenue      NUMERIC(12,2)
);

CREATE TABLE staff (
    staff_id         INTEGER PRIMARY KEY,
    outlet_id        INTEGER REFERENCES outlets(outlet_id),
    role             TEXT,
    monthly_salary   NUMERIC(10,2),
    hire_date        DATE
);

CREATE TABLE customer_reviews (
    review_id        INTEGER PRIMARY KEY,
    outlet_id        INTEGER REFERENCES outlets(outlet_id),
    review_date      DATE,
    rating           NUMERIC(2,1)   -- 1.0 to 5.0
);

CREATE TABLE deliveries (
    delivery_id       INTEGER PRIMARY KEY,
    outlet_id         INTEGER REFERENCES outlets(outlet_id),
    order_date        DATE,
    platform          TEXT,          -- Zomato / Swiggy / In-house
    order_value       NUMERIC(10,2),
    delivery_time_mins INTEGER,
    delivery_rating   NUMERIC(2,1)
);

-- Example starter queries -----------------------------------------------

-- 1. Monthly gross margin per outlet
-- SELECT outlet_id, month,
--        SUM(revenue) AS revenue,
--        SUM(revenue) - SUM(CASE WHEN category='food_cost' THEN amount ELSE 0 END) AS gross_profit
-- FROM ... (join daily_sales aggregated by month with expenses)

-- 2. Cost category as % of revenue, by outlet
-- SELECT outlet_id, category, ROUND(SUM(amount)*100.0/rev.total_rev, 1) AS pct_of_revenue
-- FROM expenses e JOIN (SELECT outlet_id, SUM(revenue) total_rev FROM daily_sales GROUP BY outlet_id) rev
--   ON e.outlet_id = rev.outlet_id
-- GROUP BY outlet_id, category;

-- 3. Menu engineering quadrant (aggregate daily_item_sales first, then classify)
-- WITH item_totals AS (
--   SELECT item_id, SUM(units_sold) AS total_units, SUM(item_revenue) AS total_revenue
--   FROM daily_item_sales GROUP BY item_id
-- )
-- SELECT m.item_name, t.total_units, m.margin_pct,
--        CASE
--          WHEN t.total_units >= (SELECT AVG(total_units) FROM item_totals) AND m.margin_pct >= (SELECT AVG(margin_pct) FROM menu_items) THEN 'Star'
--          WHEN t.total_units >= (SELECT AVG(total_units) FROM item_totals) AND m.margin_pct <  (SELECT AVG(margin_pct) FROM menu_items) THEN 'Plow-horse'
--          WHEN t.total_units <  (SELECT AVG(total_units) FROM item_totals) AND m.margin_pct >= (SELECT AVG(margin_pct) FROM menu_items) THEN 'Puzzle'
--          ELSE 'Dog'
--        END AS quadrant
-- FROM item_totals t JOIN menu_items m ON t.item_id = m.item_id;

-- 4. Rating trend vs food-cost trend for an outlet (quality-cost link)
-- SELECT substr(review_date,1,7) AS month, ROUND(AVG(rating),2) AS avg_rating
-- FROM customer_reviews WHERE outlet_id = 3
-- GROUP BY month ORDER BY month;

-- 5. Delivery platform performance
-- SELECT platform, COUNT(*) AS orders, ROUND(AVG(order_value),1) AS avg_order_value,
--        ROUND(AVG(delivery_time_mins),1) AS avg_delivery_mins, ROUND(AVG(delivery_rating),2) AS avg_rating
-- FROM deliveries GROUP BY platform;

-- 6. Labor cost per staff head vs monthly revenue, by outlet
-- SELECT s.outlet_id, COUNT(*) AS headcount, SUM(s.monthly_salary) AS total_monthly_payroll
-- FROM staff s GROUP BY s.outlet_id;
