"""
seed_data.py
Run once to create demo data for test_user_123:
  - data/test_user_123/database.db  (SQLite with sales data)
  - data/test_user_123/leads.csv    (sample leads for scoring)

Usage:
  python seed_data.py
"""
import os
import sqlite3
import csv

USER_ID   = "test_user_123"
BASE_DIR  = os.path.dirname(os.path.abspath(__file__))
DATA_DIR  = os.path.join(BASE_DIR, "backend", "data", USER_ID)
os.makedirs(DATA_DIR, exist_ok=True)

# ── 1. SQLite database ────────────────────────────────────────────────────────
db_path = os.path.join(DATA_DIR, "database.db")
conn = sqlite3.connect(db_path)
cur  = conn.cursor()

cur.executescript("""
CREATE TABLE IF NOT EXISTS products (
    id INTEGER PRIMARY KEY,
    name TEXT,
    category TEXT,
    price REAL
);

CREATE TABLE IF NOT EXISTS customers (
    id INTEGER PRIMARY KEY,
    name TEXT,
    industry TEXT,
    country TEXT
);

CREATE TABLE IF NOT EXISTS orders (
    id INTEGER PRIMARY KEY,
    customer_id INTEGER,
    product_id  INTEGER,
    quantity    INTEGER,
    revenue     REAL,
    order_date  TEXT,
    sales_rep   TEXT,
    FOREIGN KEY(customer_id) REFERENCES customers(id),
    FOREIGN KEY(product_id)  REFERENCES products(id)
);
""")

products = [
    (1, "MarketMinds Pro",    "SaaS",       299.0),
    (2, "MarketMinds Starter","SaaS",        99.0),
    (3, "AI Campaign Bundle", "Add-on",     149.0),
    (4, "Lead Scorer Plus",   "Add-on",      79.0),
    (5, "SQL Insights Module","Add-on",     129.0),
]

customers = [
    (1, "Acme Corp",      "Retail",      "USA"),
    (2, "TechNova Ltd",   "SaaS",        "UK"),
    (3, "GrowthHub",      "Marketing",   "India"),
    (4, "Vertex Systems", "Finance",     "Germany"),
    (5, "BlueSky Agency", "Advertising", "USA"),
    (6, "DataPeak",       "Analytics",   "Canada"),
]

orders = [
    (1,  1, 1, 3, 897.0,  "2025-01-15", "Alice"),
    (2,  2, 2, 1,  99.0,  "2025-01-20", "Bob"),
    (3,  3, 1, 2, 598.0,  "2025-02-01", "Alice"),
    (4,  4, 3, 4, 596.0,  "2025-02-10", "Charlie"),
    (5,  5, 4, 2, 158.0,  "2025-02-14", "Bob"),
    (6,  1, 5, 1, 129.0,  "2025-03-01", "Alice"),
    (7,  6, 1, 5,1495.0,  "2025-03-05", "Charlie"),
    (8,  2, 3, 2, 298.0,  "2025-03-10", "Bob"),
    (9,  3, 2, 3, 297.0,  "2025-03-18", "Alice"),
    (10, 4, 1, 1, 299.0,  "2025-03-22", "Charlie"),
    (11, 5, 5, 2, 258.0,  "2025-04-01", "Bob"),
    (12, 6, 4, 3, 237.0,  "2025-04-03", "Alice"),
]

cur.executemany("INSERT OR IGNORE INTO products VALUES (?,?,?,?)", products)
cur.executemany("INSERT OR IGNORE INTO customers VALUES (?,?,?,?)", customers)
cur.executemany("INSERT OR IGNORE INTO orders VALUES (?,?,?,?,?,?,?)", orders)
conn.commit()
conn.close()
print(f"✅ SQLite DB seeded: {db_path}")

# ── 2. Leads CSV ──────────────────────────────────────────────────────────────
leads_path = os.path.join(DATA_DIR, "leads.csv")
leads = [
    ["name",              "company",          "engagement_score", "company_size_score"],
    ["Sarah Johnson",     "Acme Corp",         92,                 88],
    ["Mike Chen",         "TechNova Ltd",      85,                 76],
    ["Priya Sharma",      "GrowthHub",         78,                 65],
    ["James Wilson",      "Vertex Systems",    70,                 82],
    ["Emily Rodriguez",   "BlueSky Agency",    65,                 55],
    ["David Kim",         "DataPeak",          58,                 70],
    ["Laura Martinez",    "StartUp X",         45,                 30],
    ["Robert Taylor",     "Old School Inc",    28,                 40],
    ["Ananya Patel",      "FutureTech",        88,                 72],
    ["Chris Lee",         "Momentum Co",       33,                 25],
]

with open(leads_path, "w", newline="") as f:
    csv.writer(f).writerows(leads)
print(f"✅ Leads CSV seeded: {leads_path}")
print("\n🎉 Demo data ready. Run: uvicorn backend.app:app --reload")
