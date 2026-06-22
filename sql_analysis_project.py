import sqlite3
import pandas as pd
import numpy as np
import random
from datetime import datetime, timedelta

random.seed(99)
np.random.seed(99)

DB = '/tmp/ecommerce.db'
conn = sqlite3.connect(DB)
cur  = conn.cursor()

cur.executescript("""
DROP TABLE IF EXISTS order_items;
DROP TABLE IF EXISTS orders;
DROP TABLE IF EXISTS products;
DROP TABLE IF EXISTS customers;

CREATE TABLE customers (
    customer_id   INTEGER PRIMARY KEY,
    first_name    TEXT NOT NULL,
    last_name     TEXT NOT NULL,
    email         TEXT UNIQUE NOT NULL,
    city          TEXT,
    state         TEXT,
    segment       TEXT,
    join_date     TEXT
);
CREATE TABLE products (
    product_id    INTEGER PRIMARY KEY,
    product_name  TEXT NOT NULL,
    category      TEXT NOT NULL,
    sub_category  TEXT NOT NULL,
    unit_cost     REAL NOT NULL,
    unit_price    REAL NOT NULL
);
CREATE TABLE orders (
    order_id      INTEGER PRIMARY KEY,
    customer_id   INTEGER REFERENCES customers(customer_id),
    order_date    TEXT NOT NULL,
    ship_date     TEXT NOT NULL,
    status        TEXT NOT NULL,
    region        TEXT NOT NULL
);
CREATE TABLE order_items (
    item_id       INTEGER PRIMARY KEY,
    order_id      INTEGER REFERENCES orders(order_id),
    product_id    INTEGER REFERENCES products(product_id),
    quantity      INTEGER NOT NULL,
    unit_price    REAL NOT NULL,
    discount      REAL DEFAULT 0
);
""")

first_names = ['James','Maria','John','Sarah','Michael','Emily','David','Jessica',
               'Daniel','Ashley','Matthew','Amanda','Andrew','Stephanie','Ryan','Jennifer',
               'Chris','Megan','Kevin','Rachel','Brian','Lauren','Nathan','Kimberly','Justin']
last_names  = ['Smith','Johnson','Williams','Brown','Jones','Garcia','Miller','Davis',
               'Wilson','Taylor','Anderson','Thomas','Jackson','White','Harris','Martin']
cities_states = [
    ('New York','NY'),('Los Angeles','CA'),('Chicago','IL'),('Houston','TX'),
    ('Phoenix','AZ'),('San Diego','CA'),('Dallas','TX'),('San Jose','CA'),
    ('Austin','TX'),('Seattle','WA'),('Denver','CO'),('Boston','MA'),
    ('San Francisco','CA'),('Columbus','OH'),('Portland','OR'),('Las Vegas','NV'),
]
segments = ['Consumer','Corporate','Home Office']

customers = []
for i in range(1, 501):
    fn = random.choice(first_names)
    ln = random.choice(last_names)
    city, state = random.choice(cities_states)
    jd = datetime(2020,1,1) + timedelta(days=random.randint(0,1000))
    customers.append((i, fn, ln, f'{fn.lower()}.{ln.lower()}{i}@email.com',
                      city, state, random.choice(segments), jd.strftime('%Y-%m-%d')))
cur.executemany('INSERT INTO customers VALUES (?,?,?,?,?,?,?,?)', customers)

# products: (id, name, category, sub_category, unit_cost, unit_price)
product_data = [
    ('Laptop Pro 15',        'Technology','Laptops',      550, 1199),
    ('Laptop Air 13',        'Technology','Laptops',      480,  999),
    ('Gaming Laptop',        'Technology','Laptops',      700, 1499),
    ('iPhone 15',            'Technology','Smartphones',  420,  899),
    ('Galaxy S23',           'Technology','Smartphones',  380,  799),
    ('iPad Air',             'Technology','Tablets',      280,  599),
    ('Galaxy Tab',           'Technology','Tablets',      220,  479),
    ('USB-C Hub',            'Technology','Accessories',   18,   49),
    ('Wireless Mouse',       'Technology','Accessories',   12,   35),
    ('Monitor 27"',          'Technology','Monitors',     180,  399),
    ('Monitor 32" 4K',       'Technology','Monitors',     280,  649),
    ('Ergonomic Chair',      'Furniture','Chairs',        120,  289),
    ('Executive Chair',      'Furniture','Chairs',        180,  429),
    ('Standing Desk',        'Furniture','Desks',         220,  499),
    ('Corner Desk',          'Furniture','Desks',         160,  349),
    ('5-Shelf Bookcase',     'Furniture','Bookcases',      80,  189),
    ('Coffee Table',         'Furniture','Tables',         90,  199),
    ('Dining Table',         'Furniture','Tables',        180,  399),
    ('Filing Cabinet',       'Furniture','Cabinets',       95,  219),
    ('Copy Paper 500sht',    'Office Supplies','Paper',     8,   22),
    ('Ballpoint Pens 10pk',  'Office Supplies','Pens',      4,   12),
    ('Highlighters 5pk',     'Office Supplies','Pens',      5,   14),
    ('3-Ring Binder',        'Office Supplies','Binders',   6,   18),
    ('Desk Organizer',       'Office Supplies','Storage',  14,   38),
    ('File Box',             'Office Supplies','Storage',  10,   28),
    ('Classic White Shirt',  'Clothing','Shirts',          18,   55),
    ('Oxford Blue Shirt',    'Clothing','Shirts',          20,   59),
    ('Slim Fit Chinos',      'Clothing','Trousers',        24,   69),
    ('Running Shoes',        'Clothing','Shoes',           38,   99),
    ('Casual Sneakers',      'Clothing','Shoes',           32,   85),
    ('Winter Jacket',        'Clothing','Outerwear',       65,  169),
    ('Rain Coat',            'Clothing','Outerwear',       55,  139),
]
# Insert with explicit product_id
products_rows = [(i+1, *p) for i, p in enumerate(product_data)]
cur.executemany('INSERT INTO products VALUES (?,?,?,?,?,?)', products_rows)

# Build lookup: product_id -> unit_price
price_lookup = {r[0]: r[5] for r in products_rows}  # (id, name, cat, sub, cost, price) → idx 6

regions  = ['West','East','Central','South']
statuses = ['Delivered','Delivered','Delivered','Shipped','Processing','Cancelled']
orders = []
for i in range(1, 2001):
    cid = random.randint(1, 500)
    od  = datetime(2022,1,1) + timedelta(days=random.randint(0,729))
    sd  = od + timedelta(days=random.randint(2,7))
    orders.append((i, cid, od.strftime('%Y-%m-%d'), sd.strftime('%Y-%m-%d'),
                   random.choice(statuses), random.choice(regions)))
cur.executemany('INSERT INTO orders VALUES (?,?,?,?,?,?)', orders)

n_products = len(products_rows)
items = []
item_id = 1
for order_id in range(1, 2001):
    n_items = random.randint(1, 4)
    chosen_pids = random.sample(range(1, n_products+1), min(n_items, n_products))
    for pid in chosen_pids:
        qty  = random.randint(1, 8)
        disc = random.choice([0, 0, 0, 0.05, 0.10, 0.15, 0.20])
        items.append((item_id, order_id, pid, qty, price_lookup[pid], disc))
        item_id += 1
cur.executemany('INSERT INTO order_items VALUES (?,?,?,?,?,?)', items)

conn.commit()
print(f"DB ready: {len(customers)} customers | {len(products_rows)} products | {len(orders)} orders | {len(items)} items\n")

# ─── QUERIES ─────────────────────────────────────────────────────────────
queries = {}

queries['Q1_Revenue_By_Category'] = """
SELECT
    p.category,
    COUNT(DISTINCT o.order_id)  AS total_orders,
    SUM(oi.quantity)            AS units_sold,
    ROUND(SUM(oi.quantity * oi.unit_price * (1 - oi.discount)), 2)              AS total_revenue,
    ROUND(SUM(oi.quantity * (oi.unit_price - p.unit_cost) * (1 - oi.discount)),2) AS total_profit,
    ROUND(SUM(oi.quantity*(oi.unit_price-p.unit_cost)*(1-oi.discount)) /
          SUM(oi.quantity*oi.unit_price*(1-oi.discount))*100, 1)                AS profit_margin_pct
FROM order_items oi
JOIN orders   o ON oi.order_id   = o.order_id
JOIN products p ON oi.product_id = p.product_id
WHERE o.status != 'Cancelled'
GROUP BY p.category
ORDER BY total_revenue DESC;
"""

queries['Q2_Monthly_Revenue_Trend'] = """
SELECT
    strftime('%Y', o.order_date) AS year,
    strftime('%m', o.order_date) AS month_num,
    CASE strftime('%m', o.order_date)
        WHEN '01' THEN 'Jan' WHEN '02' THEN 'Feb' WHEN '03' THEN 'Mar'
        WHEN '04' THEN 'Apr' WHEN '05' THEN 'May' WHEN '06' THEN 'Jun'
        WHEN '07' THEN 'Jul' WHEN '08' THEN 'Aug' WHEN '09' THEN 'Sep'
        WHEN '10' THEN 'Oct' WHEN '11' THEN 'Nov' WHEN '12' THEN 'Dec'
    END AS month_name,
    COUNT(DISTINCT o.order_id)  AS orders,
    ROUND(SUM(oi.quantity * oi.unit_price * (1 - oi.discount)), 2) AS revenue
FROM orders o
JOIN order_items oi ON o.order_id = oi.order_id
WHERE o.status != 'Cancelled'
GROUP BY year, month_num
ORDER BY year, month_num;
"""

queries['Q3_Top10_Products'] = """
SELECT
    p.product_name,
    p.category,
    p.sub_category,
    SUM(oi.quantity)  AS units_sold,
    ROUND(SUM(oi.quantity * oi.unit_price * (1-oi.discount)), 2)              AS revenue,
    ROUND(SUM(oi.quantity*(oi.unit_price-p.unit_cost)*(1-oi.discount)), 2)    AS profit
FROM order_items oi
JOIN products p ON oi.product_id = p.product_id
JOIN orders   o ON oi.order_id   = o.order_id
WHERE o.status != 'Cancelled'
GROUP BY p.product_id
ORDER BY revenue DESC
LIMIT 10;
"""

queries['Q4_Customer_Segments'] = """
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
           SUM(quantity * unit_price * (1-discount)) AS order_revenue
    FROM order_items GROUP BY order_id
) ot ON o.order_id = ot.order_id
WHERE o.status != 'Cancelled'
GROUP BY c.segment
ORDER BY total_revenue DESC;
"""

queries['Q5_Regional_Performance'] = """
SELECT
    o.region,
    COUNT(DISTINCT o.order_id)    AS orders,
    COUNT(DISTINCT o.customer_id) AS unique_customers,
    ROUND(SUM(oi.quantity * oi.unit_price * (1-oi.discount)), 2)          AS revenue,
    ROUND(SUM(oi.quantity*oi.unit_price*(1-oi.discount)) /
          COUNT(DISTINCT o.order_id), 2)                                   AS avg_order_value
FROM orders o
JOIN order_items oi ON o.order_id = oi.order_id
WHERE o.status != 'Cancelled'
GROUP BY o.region
ORDER BY revenue DESC;
"""

queries['Q6_Top_Customers'] = """
SELECT
    c.customer_id,
    c.first_name || ' ' || c.last_name AS customer_name,
    c.city, c.state, c.segment,
    COUNT(DISTINCT o.order_id)  AS total_orders,
    ROUND(SUM(oi.quantity * oi.unit_price * (1-oi.discount)), 2) AS lifetime_value
FROM customers c
JOIN orders      o  ON c.customer_id  = o.customer_id
JOIN order_items oi ON o.order_id     = oi.order_id
WHERE o.status != 'Cancelled'
GROUP BY c.customer_id
ORDER BY lifetime_value DESC
LIMIT 15;
"""

queries['Q7_Discount_Impact'] = """
SELECT
    CASE
        WHEN oi.discount = 0     THEN 'No Discount'
        WHEN oi.discount <= 0.10 THEN '1-10% Discount'
        WHEN oi.discount <= 0.20 THEN '11-20% Discount'
        ELSE 'Over 20% Discount'
    END AS discount_tier,
    COUNT(*) AS line_items,
    ROUND(SUM(oi.quantity * oi.unit_price * (1-oi.discount)), 2)              AS revenue,
    ROUND(SUM(oi.quantity*(oi.unit_price-p.unit_cost)*(1-oi.discount)), 2)    AS profit,
    ROUND(SUM(oi.quantity*(oi.unit_price-p.unit_cost)*(1-oi.discount)) /
          SUM(oi.quantity*oi.unit_price*(1-oi.discount))*100, 1)              AS profit_margin_pct
FROM order_items oi
JOIN products p ON oi.product_id = p.product_id
JOIN orders   o ON oi.order_id   = o.order_id
WHERE o.status != 'Cancelled'
GROUP BY discount_tier
ORDER BY profit_margin_pct DESC;
"""

queries['Q8_Order_Status'] = """
SELECT
    status,
    COUNT(*) AS orders,
    ROUND(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER(), 1) AS pct_of_total
FROM orders
GROUP BY status
ORDER BY orders DESC;
"""

queries['Q9_YoY_Growth_CTE'] = """
WITH yearly AS (
    SELECT
        strftime('%Y', o.order_date) AS year,
        ROUND(SUM(oi.quantity * oi.unit_price * (1-oi.discount)), 2) AS revenue,
        COUNT(DISTINCT o.order_id) AS orders
    FROM orders o
    JOIN order_items oi ON o.order_id = oi.order_id
    WHERE o.status != 'Cancelled'
    GROUP BY year
)
SELECT
    year, revenue, orders,
    LAG(revenue) OVER (ORDER BY year) AS prev_year_revenue,
    ROUND((revenue - LAG(revenue) OVER (ORDER BY year)) /
           LAG(revenue) OVER (ORDER BY year) * 100, 1) AS yoy_growth_pct
FROM yearly;
"""

queries['Q10_Product_Ranking'] = """
SELECT category, product_name, revenue, rank_in_category
FROM (
    SELECT p.category, p.product_name,
           ROUND(SUM(oi.quantity * oi.unit_price * (1-oi.discount)), 2) AS revenue,
           RANK() OVER (PARTITION BY p.category ORDER BY SUM(oi.quantity * oi.unit_price * (1-oi.discount)) DESC) AS rank_in_category
    FROM order_items oi
    JOIN products p ON oi.product_id = p.product_id
    JOIN orders   o ON oi.order_id   = o.order_id
    WHERE o.status != 'Cancelled'
    GROUP BY p.product_id, p.category, p.product_name
)
WHERE rank_in_category <= 3
ORDER BY category, rank_in_category;
"""

queries['Q11_Customer_Loyalty'] = """
WITH customer_orders AS (
    SELECT customer_id, COUNT(DISTINCT order_id) AS order_count
    FROM orders WHERE status != 'Cancelled'
    GROUP BY customer_id
)
SELECT
    CASE
        WHEN order_count = 1      THEN 'One-time Buyer'
        WHEN order_count <= 3     THEN 'Occasional (2-3 orders)'
        WHEN order_count <= 6     THEN 'Regular (4-6 orders)'
        ELSE                           'Loyal (7+ orders)'
    END AS customer_type,
    COUNT(*)                AS customers,
    ROUND(AVG(order_count),1) AS avg_orders
FROM customer_orders
GROUP BY customer_type
ORDER BY avg_orders;
"""

results = {}
for name, sql in queries.items():
    results[name] = pd.read_sql_query(sql, conn)
    print(f"  {name}: {len(results[name])} rows")

conn.close()
print()

# ─── EXPORT TO EXCEL ──────────────────────────────────────────────────────
import xlsxwriter
out = '/sessions/magical-vigilant-heisenberg/mnt/outputs/SQL_Analysis_Project.xlsx'

with pd.ExcelWriter(out, engine='xlsxwriter') as writer:
    wb = writer.book

    # Formats
    hdr   = wb.add_format({'bold':True,'bg_color':'#1A376C','font_color':'white','border':1,'align':'center','font_size':11})
    title = wb.add_format({'bold':True,'font_size':15,'font_color':'#1A376C'})
    sub   = wb.add_format({'bold':True,'font_size':10,'font_color':'#2B6CB0','italic':True})
    money = wb.add_format({'num_format':'$#,##0.00','border':1})
    pct   = wb.add_format({'num_format':'0.0"%"','border':1})
    num   = wb.add_format({'num_format':'#,##0','border':1})
    cell  = wb.add_format({'border':1})
    a_cel = wb.add_format({'bg_color':'#EBF3FB','border':1})
    a_mon = wb.add_format({'bg_color':'#EBF3FB','num_format':'$#,##0.00','border':1})
    a_pct = wb.add_format({'bg_color':'#EBF3FB','num_format':'0.0"%"','border':1})
    a_num = wb.add_format({'bg_color':'#EBF3FB','num_format':'#,##0','border':1})

    money_cols = {'revenue','total_revenue','total_profit','profit','lifetime_value',
                  'avg_order_value','prev_year_revenue'}
    pct_cols   = {'profit_margin_pct','pct_of_total','yoy_growth_pct'}

    tabs = [
        ('Q1_Revenue_By_Category', 'Revenue by Category',   'Q1: Revenue & Profit by Category'),
        ('Q2_Monthly_Revenue_Trend','Monthly Trend',         'Q2: Monthly Revenue Trend 2022-2023'),
        ('Q3_Top10_Products',       'Top 10 Products',       'Q3: Top 10 Best-Selling Products'),
        ('Q4_Customer_Segments',    'Customer Segments',     'Q4: Revenue by Customer Segment'),
        ('Q5_Regional_Performance', 'Regional Performance',  'Q5: Regional Performance'),
        ('Q6_Top_Customers',        'Top Customers',         'Q6: Top 15 Customers by Lifetime Value'),
        ('Q7_Discount_Impact',      'Discount Impact',       'Q7: Impact of Discounts on Profit'),
        ('Q8_Order_Status',         'Order Status',          'Q8: Order Status Breakdown'),
        ('Q9_YoY_Growth_CTE',       'YoY Growth',            'Q9: Year-over-Year Revenue Growth (CTE + LAG)'),
        ('Q10_Product_Ranking',     'Product Rankings',      'Q10: Product Ranking per Category (RANK Window)'),
        ('Q11_Customer_Loyalty',    'Customer Loyalty',      'Q11: Customer Loyalty Analysis'),
    ]

    for qkey, sname, stitle in tabs:
        df_q = results[qkey]
        ws   = wb.add_worksheet(sname)
        ws.set_column('A:A', 2)
        ws.merge_range(0, 1, 0, max(len(df_q.columns), 2), stitle, title)
        # headers
        for c, col in enumerate(df_q.columns):
            ws.write(2, c+1, col.replace('_',' ').title(), hdr)
            ws.set_column(c+1, c+1, max(18, len(col)+4))
        # data
        for r_i, row in enumerate(df_q.itertuples(index=False)):
            r = 3 + r_i
            alt = r_i % 2 == 1
            for c_i, (col, val) in enumerate(zip(df_q.columns, row)):
                cl = col.lower()
                if cl in money_cols:    f = a_mon if alt else money
                elif cl in pct_cols:   f = a_pct if alt else pct
                elif isinstance(val,(int,float)) and val is not None and (val != val) == False and val==int(val): f = a_num if alt else num
                else:                  f = a_cel if alt else cell
                if val is None or (isinstance(val, float) and (val != val)):
                    ws.write(r, c_i+1, 'N/A', a_cel if alt else cell)
                else:
                    ws.write(r, c_i+1, val, f)

    # Overview sheet
    ws0 = wb.add_worksheet('Overview')
    ws0.set_tab_color('#1A376C')
    ws0.set_column('A:A', 3)
    ws0.set_column('B:B', 32)
    ws0.set_column('C:C', 52)
    ws0.set_column('D:D', 38)
    ws0.merge_range('B1:D1', 'E-COMMERCE SQL ANALYSIS  |  2022–2023', title)
    ws0.write('B2', 'Author: Jayavardhan Reddy Bheemireddy  |  Tools: Python (SQLite, pandas, xlsxwriter)',
              wb.add_format({'italic':True,'font_color':'#888888'}))
    ws0.write('B4', 'Query', hdr)
    ws0.write('C4', 'Business Question', hdr)
    ws0.write('D4', 'SQL Concepts Used', hdr)
    overview = [
        ('Q1: Revenue by Category',      'Which category drives most revenue & profit?',            'JOIN, GROUP BY, ROUND, aggregate functions'),
        ('Q2: Monthly Revenue Trend',     'How did monthly sales trend over 2022–2023?',             'strftime(), CASE WHEN, GROUP BY'),
        ('Q3: Top 10 Products',           'What are our best-selling products?',                     'JOIN, GROUP BY, ORDER BY, LIMIT'),
        ('Q4: Customer Segments',         'Which customer segment is most valuable?',                'Subquery, JOIN, GROUP BY, AVG'),
        ('Q5: Regional Performance',      'Which region generates the most revenue?',                'JOIN, GROUP BY, calculated AVG'),
        ('Q6: Top 15 Customers',          'Who are our highest lifetime-value customers?',           'JOIN, GROUP BY, ORDER BY, LIMIT'),
        ('Q7: Discount Impact',           'How do discounts affect profit margins?',                 'CASE WHEN, GROUP BY, profit math'),
        ('Q8: Order Status',              'What % of orders are delivered vs cancelled?',            'Window: SUM() OVER(), percent calc'),
        ('Q9: YoY Revenue Growth',        'Did revenue grow year-over-year?',                        'CTE (WITH), LAG() Window Function'),
        ('Q10: Product Ranking',          'Rank of each product within its category?',               'RANK() OVER(PARTITION BY), subquery'),
        ('Q11: Customer Loyalty',         'How many customers are repeat buyers?',                   'CTE (WITH), CASE WHEN, GROUP BY'),
    ]
    for r_i, (q, bq, concepts) in enumerate(overview):
        r = 4 + r_i
        alt = r_i % 2
        bf = wb.add_format({'bold':True,'border':1,'bg_color':'#EBF3FB' if alt else 'white'})
        tf = wb.add_format({'border':1,'bg_color':'#EBF3FB' if alt else 'white'})
        cf = wb.add_format({'border':1,'font_color':'#2B6CB0','bg_color':'#EBF3FB' if alt else 'white'})
        ws0.write(r, 1, q, bf)
        ws0.write(r, 2, bq, tf)
        ws0.write(r, 3, concepts, cf)

print(f"Excel exported: {out}")
