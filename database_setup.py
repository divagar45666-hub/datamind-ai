import sqlite3
from pathlib import Path
from datetime import date, timedelta
import random


BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
DATABASE_PATH = DATA_DIR / "ecommerce.db"

DATA_DIR.mkdir(exist_ok=True)

# Start with a clean local database
if DATABASE_PATH.exists():
    DATABASE_PATH.unlink()

connection = sqlite3.connect(DATABASE_PATH)
cursor = connection.cursor()

# -----------------------------
# Tables
# -----------------------------

cursor.executescript("""
CREATE TABLE customers (
    customer_id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    email TEXT NOT NULL,
    city TEXT,
    signup_date DATE
);

CREATE TABLE products (
    product_id INTEGER PRIMARY KEY,
    product_name TEXT NOT NULL,
    category TEXT NOT NULL,
    price REAL NOT NULL
);

CREATE TABLE orders (
    order_id INTEGER PRIMARY KEY,
    customer_id INTEGER NOT NULL,
    product_id INTEGER NOT NULL,
    quantity INTEGER NOT NULL,
    order_date DATE NOT NULL,
    total_amount REAL NOT NULL,

    FOREIGN KEY (customer_id)
        REFERENCES customers(customer_id),

    FOREIGN KEY (product_id)
        REFERENCES products(product_id)
);

CREATE TABLE inventory (
    inventory_id INTEGER PRIMARY KEY,
    product_id INTEGER NOT NULL,
    stock_quantity INTEGER NOT NULL,
    warehouse TEXT,

    FOREIGN KEY (product_id)
        REFERENCES products(product_id)
);
""")

# -----------------------------
# Customers
# -----------------------------

customers = [
    (1, "Arun Kumar", "arun@example.com", "Chennai", "2025-01-10"),
    (2, "Priya Sharma", "priya@example.com", "Bangalore", "2025-01-18"),
    (3, "Rahul Singh", "rahul@example.com", "Mumbai", "2025-02-02"),
    (4, "Divya Raj", "divya@example.com", "Chennai", "2025-02-15"),
    (5, "Karthik S", "karthik@example.com", "Coimbatore", "2025-03-01"),
    (6, "Ananya Iyer", "ananya@example.com", "Hyderabad", "2025-03-12"),
    (7, "Vikram Das", "vikram@example.com", "Delhi", "2025-04-05"),
    (8, "Sneha R", "sneha@example.com", "Pune", "2025-04-20"),
    (9, "Aditya Rao", "aditya@example.com", "Chennai", "2025-05-02"),
    (10, "Meena Kumar", "meena@example.com", "Bangalore", "2025-05-17")
]

cursor.executemany("""
INSERT INTO customers
(customer_id, name, email, city, signup_date)
VALUES (?, ?, ?, ?, ?)
""", customers)

# -----------------------------
# Products
# -----------------------------

products = [
    (1, "Laptop Pro", "Electronics", 75000),
    (2, "Wireless Mouse", "Accessories", 1200),
    (3, "Mechanical Keyboard", "Accessories", 4500),
    (4, "Monitor 24 Inch", "Electronics", 15000),
    (5, "USB-C Hub", "Accessories", 2500),
    (6, "Gaming Headset", "Gaming", 6500),
    (7, "Webcam HD", "Electronics", 3500),
    (8, "External SSD", "Storage", 8000),
    (9, "Gaming Chair", "Gaming", 18000),
    (10, "Laptop Stand", "Accessories", 2200)
]

cursor.executemany("""
INSERT INTO products
(product_id, product_name, category, price)
VALUES (?, ?, ?, ?)
""", products)

# -----------------------------
# Orders
# -----------------------------

random.seed(42)

orders = []
order_id = 1

start_date = date(2025, 1, 1)

for i in range(150):

    customer_id = random.randint(1, 10)
    product_id = random.randint(1, 10)
    quantity = random.randint(1, 4)

    order_date = start_date + timedelta(
        days=random.randint(0, 364)
    )

    price = products[product_id - 1][3]

    total_amount = price * quantity

    orders.append((
        order_id,
        customer_id,
        product_id,
        quantity,
        order_date.isoformat(),
        total_amount
    ))

    order_id += 1


cursor.executemany("""
INSERT INTO orders
(order_id, customer_id, product_id, quantity, order_date, total_amount)
VALUES (?, ?, ?, ?, ?, ?)
""", orders)

# -----------------------------
# Inventory
# -----------------------------

inventory = []

for product in products:

    product_id = product[0]

    inventory.append((
        product_id,
        product_id,
        random.randint(10, 500),
        random.choice([
            "Chennai",
            "Bangalore",
            "Mumbai"
        ])
    ))

cursor.executemany("""
INSERT INTO inventory
(inventory_id, product_id, stock_quantity, warehouse)
VALUES (?, ?, ?, ?)
""", inventory)

connection.commit()

# -----------------------------
# Verify
# -----------------------------

tables = cursor.execute("""
SELECT name
FROM sqlite_master
WHERE type = 'table'
ORDER BY name
""").fetchall()

print("\nDatabase created successfully!")
print(f"Location: {DATABASE_PATH}")
print("\nTables:")

for table in tables:
    print(f"  ✓ {table[0]}")

print("\nRecord counts:")

for table in ["customers", "products", "orders", "inventory"]:
    count = cursor.execute(
        f"SELECT COUNT(*) FROM {table}"
    ).fetchone()[0]

    print(f"  {table}: {count}")

connection.close()