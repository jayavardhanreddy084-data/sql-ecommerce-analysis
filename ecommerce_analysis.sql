-- =============================================================
--  E-Commerce Business Analysis
--  Author : Jayavardhan Reddy Bheemireddy
--  Tools  : SQLite, Python (pandas, xlsxwriter)
--  Purpose: Demonstrate SQL proficiency covering JOINs,
--           GROUP BY/HAVING, CTEs, Window Functions, CASE,
--           and subqueries on a simulated e-commerce dataset.
-- =============================================================

-- ─── SCHEMA ────────────────────────────────────────────────────────────────

CREATE TABLE customers (
    customer_id  INTEGER PRIMARY KEY,
    first_name   TEXT NOT NULL,
    last_name    TEXT NOT NULL,
    email        TEXT UNIQUE NOT NULL,
    city         TEXT,
    state        TEXT,
    segment      TEXT,        -- Consumer | Corporate | Home Office
    join_date    TEXT
);

CREATE TABLE products (
    product_id   INTEGER PRIMARY KEY,
    product_name TEXT NOT NULL,
    category     TEXT NOT NULL,
    sub_category TEXT NOT NULL,
    unit_cost    REAL NOT NULL,
    unit_price   REAL NOT NULL
);

CREATE TABLE orders (
    order_id     INTEGER PRIMARY KEY,
    customer_id  INTEGER REFERENCES customers(customer_id),
    order_date   TEXT NOT NULL,
    ship_date    TEXT NOT NULL,
    status       TEXT NOT NULL,  -- Delivered | Shipped | Processing | Cancelled
    region       TEXT NOT NULL
);

CREATE TABLE order_items (
    item_id      INTEGER PRIMARY KEY,
    order_id     INTEGER REFERENCES orders(order_id),
    product_id   INTEGER REFERENCES products(product_id),
    quantity     INTEGER NOT NULL,
    unit_price   REAL NOT NULL,
    discount     REAL DEFAULT 0
);

-- ─── Q1: REVENUE & PROFIT BY CATEGORY ─────────────────────────────────────
-- Concepts: JOIN, GROUP BY, aggregate functions, calculated columns

SELECT
    p.category,
    COUNT(DISTINCT o.order_id)                                                  AS total_orders,
    SUM(oi.quantity)                                                            AS units_sold,
    ROUND(SUM(oi.quantity * oi.unit_price * (1 - oi.discount)), 2)             AS total_revenue,
    ROUND(SUM(oi.quantity * (oi.unit_price - p.unit_cost) * (1 - oi.discount)), 2) AS total_profit,
    ROUND(
        SUM(oi.quantity * (oi.unit_price - p.unit_cost) * (1 - oi.discount)) /
        SUM(oi.quantity * oi.unit_price * (1 - oi.discount)) * 100, 1
    )                                                                           AS profit_margin_pct
FROM order_items oi
JOIN orders   o ON oi.order_id   = o.order_id
JOIN products p ON oi.product_id = p.product_id
WHERE o.status != 'Cancelled'
GROUP BY p.category
ORDER BY total_revenue DESC;


-- ─── Q2: MONTHLY REVENUE TREND ─────────────────────────────────────────────
-- Concepts: strftime() date functions, CASE WHEN, GROUP BY

SELECT
    strftime('%Y', o.order_date) AS year,
    strftime('%m', o.order_date) AS month_num,
    CASE strftime('%m', o.order_date)
        WHEN '01' THEN 'Jan' WHEN '02' THEN 'Feb' WHEN '03' THEN 'Mar'
        WHEN '04' THEN 'Apr' WHEN '05' THEN 'May' WHEN '06' THEN 'Jun'
        WHEN '07' THEN 'Jul' WHEN '08' THEN 'Aug' WHEN '09' THEN 'Sep'
        WHEN '10' THEN 'Oct' WHEN '11' THEN 'Nov' WHEN '12' THEN 'Dec'
    END                          AS month_name,
    COUNT(DISTINCT o.order_id)   AS orders,
    ROUND(SUM(oi.quantity * oi.unit_price * (1 - oi.discount)), 2) AS revenue
FROM orders o
JOIN order_items oi ON o.order_id = oi.order_id
WHERE o.status != 'Cancelled'
GROUP BY year, month_num
ORDER BY year, month_num;


-- ─── Q3: TOP 10 BEST-SELLING PRODUCTS ──────────────────────────────────────
-- Concepts: JOIN, GROUP BY, ORDER BY, LIMIT

SELECT
    p.product_name,
    p.category,
    p.sub_category,
    SUM(oi.quantity)                                                            AS units_sold,
    ROUND(SUM(oi.quantity * oi.unit_price * (1 - oi.discount)), 2)             AS revenue,
    ROUND(SUM(oi.quantity * (oi.unit_price - p.unit_cost) * (1 - oi.discount)), 2) AS profit
FROM order_items oi
JOIN products p ON oi.product_id = p.product_id
JOIN orders   o ON oi.order_id   = o.order_id
WHERE o.status != 'Cancelled'
GROUP BY p.product_id
ORDER BY revenue DESC
LIMIT 10;


-- ─── Q4: REVENUE BY CUSTOMER SEGMENT ───────────────────────────────────────
-- Concepts: Subquery, multiple JOINs, GROUP BY, AVG

SELECT
    c.segment,
    COUNT(DISTINCT c.customer_id)   AS customers,
    COUNT(DISTINCT o.order_id)      AS total_orders,
    ROUND(AVG(ot.order_revenue), 2) AS avg_order_value,
    ROUND(SUM(ot.order_revenue), 2) AS total_revenue
FROM customers c
JOIN orders o ON c.customer_id = o.customer_id
JOIN (
    SELECT order_id,
           SUM(quantity * unit_price * (1 - discount)) AS order_revenue
    FROM order_items
    GROUP BY order_id
) ot ON o.order_id = ot.order_id
WHERE o.status != 'Cancelled'
GROUP BY c.segment
ORDER BY total_revenue DESC;


-- ─── Q5: REGIONAL PERFORMANCE ──────────────────────────────────────────────
-- Concepts: JOIN, GROUP BY, calculated averages

SELECT
    o.region,
    COUNT(DISTINCT o.order_id)                                                  AS orders,
    COUNT(DISTINCT o.customer_id)                                               AS unique_customers,
    ROUND(SUM(oi.quantity * oi.unit_price * (1 - oi.discount)), 2)             AS revenue,
    ROUND(SUM(oi.quantity * oi.unit_price * (1 - oi.discount)) /
          COUNT(DISTINCT o.order_id), 2)                                        AS avg_order_value
FROM orders o
JOIN order_items oi ON o.order_id = oi.order_id
WHERE o.status != 'Cancelled'
GROUP BY o.region
ORDER BY revenue DESC;


-- ─── Q6: TOP 15 CUSTOMERS BY LIFETIME VALUE ────────────────────────────────
-- Concepts: JOIN, string concatenation, GROUP BY, ORDER BY, LIMIT

SELECT
    c.customer_id,
    c.first_name || ' ' || c.last_name  AS customer_name,
    c.city,
    c.state,
    c.segment,
    COUNT(DISTINCT o.order_id)           AS total_orders,
    ROUND(SUM(oi.quantity * oi.unit_price * (1 - oi.discount)), 2) AS lifetime_value
FROM customers c
JOIN orders      o  ON c.customer_id  = o.customer_id
JOIN order_items oi ON o.order_id     = oi.order_id
WHERE o.status != 'Cancelled'
GROUP BY c.customer_id
ORDER BY lifetime_value DESC
LIMIT 15;


-- ─── Q7: IMPACT OF DISCOUNTS ON PROFIT MARGIN ──────────────────────────────
-- Concepts: CASE WHEN bucketing, GROUP BY, profit margin calculation

SELECT
    CASE
        WHEN oi.discount = 0     THEN 'No Discount'
        WHEN oi.discount <= 0.10 THEN '1-10% Discount'
        WHEN oi.discount <= 0.20 THEN '11-20% Discount'
        ELSE                          'Over 20% Discount'
    END                                                                         AS discount_tier,
    COUNT(*)                                                                    AS line_items,
    ROUND(SUM(oi.quantity * oi.unit_price * (1 - oi.discount)), 2)             AS revenue,
    ROUND(SUM(oi.quantity * (oi.unit_price - p.unit_cost) * (1 - oi.discount)), 2) AS profit,
    ROUND(
        SUM(oi.quantity * (oi.unit_price - p.unit_cost) * (1 - oi.discount)) /
        SUM(oi.quantity * oi.unit_price * (1 - oi.discount)) * 100, 1
    )                                                                           AS profit_margin_pct
FROM order_items oi
JOIN products p ON oi.product_id = p.product_id
JOIN orders   o ON oi.order_id   = o.order_id
WHERE o.status != 'Cancelled'
GROUP BY discount_tier
ORDER BY profit_margin_pct DESC;


-- ─── Q8: ORDER STATUS BREAKDOWN ────────────────────────────────────────────
-- Concepts: Window function — SUM() OVER() for percentage calculation

SELECT
    status,
    COUNT(*)                                                             AS orders,
    ROUND(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER(), 1)                  AS pct_of_total
FROM orders
GROUP BY status
ORDER BY orders DESC;


-- ─── Q9: YEAR-OVER-YEAR REVENUE GROWTH ─────────────────────────────────────
-- Concepts: CTE (WITH clause), LAG() Window Function

WITH yearly AS (
    SELECT
        strftime('%Y', o.order_date)                                            AS year,
        ROUND(SUM(oi.quantity * oi.unit_price * (1 - oi.discount)), 2)         AS revenue,
        COUNT(DISTINCT o.order_id)                                              AS orders
    FROM orders o
    JOIN order_items oi ON o.order_id = oi.order_id
    WHERE o.status != 'Cancelled'
    GROUP BY year
)
SELECT
    year,
    revenue,
    orders,
    LAG(revenue) OVER (ORDER BY year)                                           AS prev_year_revenue,
    ROUND(
        (revenue - LAG(revenue) OVER (ORDER BY year)) /
         LAG(revenue) OVER (ORDER BY year) * 100, 1
    )                                                                           AS yoy_growth_pct
FROM yearly;


-- ─── Q10: PRODUCT RANKING WITHIN CATEGORY ──────────────────────────────────
-- Concepts: RANK() Window Function, PARTITION BY, subquery

SELECT category, product_name, revenue, rank_in_category
FROM (
    SELECT
        p.category,
        p.product_name,
        ROUND(SUM(oi.quantity * oi.unit_price * (1 - oi.discount)), 2)         AS revenue,
        RANK() OVER (
            PARTITION BY p.category
            ORDER BY SUM(oi.quantity * oi.unit_price * (1 - oi.discount)) DESC
        )                                                                       AS rank_in_category
    FROM order_items oi
    JOIN products p ON oi.product_id = p.product_id
    JOIN orders   o ON oi.order_id   = o.order_id
    WHERE o.status != 'Cancelled'
    GROUP BY p.product_id, p.category, p.product_name
)
WHERE rank_in_category <= 3
ORDER BY category, rank_in_category;


-- ─── Q11: CUSTOMER LOYALTY SEGMENTATION ────────────────────────────────────
-- Concepts: CTE, CASE WHEN, GROUP BY

WITH customer_orders AS (
    SELECT
        customer_id,
        COUNT(DISTINCT order_id) AS order_count
    FROM orders
    WHERE status != 'Cancelled'
    GROUP BY customer_id
)
SELECT
    CASE
        WHEN order_count = 1  THEN 'One-time Buyer'
        WHEN order_count <= 3 THEN 'Occasional (2-3 orders)'
        WHEN order_count <= 6 THEN 'Regular (4-6 orders)'
        ELSE                       'Loyal (7+ orders)'
    END                          AS customer_type,
    COUNT(*)                     AS customers,
    ROUND(AVG(order_count), 1)   AS avg_orders
FROM customer_orders
GROUP BY customer_type
ORDER BY avg_orders;
