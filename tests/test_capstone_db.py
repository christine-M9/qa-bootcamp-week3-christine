"""Capstone, area B: data integrity rules for shop.db.

Source for every expected result: my own data rules (design notes, Day 15).
Each rule is a query that returns the ids of the rows that break it,
so the expected result is always an empty list.
shop.db is opened read only by the db fixture in conftest.py.
"""
import sqlite3

import pytest

ALLOWED_STATUSES = ("pending", "shipped", "delivered", "cancelled")

# Rule name -> query that returns the ids of the rows breaking the rule.
RULES = {
    # Rule 1: an order's total equals the sum of quantity x unit price of its items.
    # Both sides rounded to 2 decimals, so float noise in REAL columns is not a break.
    "order_total_matches_items": """
        SELECT o.id
        FROM orders o
        JOIN order_items oi ON oi.order_id = o.id
        GROUP BY o.id
        HAVING ROUND(o.total, 2) <> ROUND(SUM(oi.quantity * oi.unit_price), 2)
    """,
    # Rule 2: every order status is one of the four known values (exact, lower case).
    "order_status_is_known": f"""
        SELECT id
        FROM orders
        WHERE status IS NULL OR status NOT IN ({", ".join(repr(s) for s in ALLOWED_STATUSES)})
    """,
    # Rule 3: every order item points to a product that exists.
    "order_item_product_exists": """
        SELECT oi.id
        FROM order_items oi
        LEFT JOIN products p ON p.id = oi.product_id
        WHERE p.id IS NULL
    """,
    # Rule 4: every product has a price above 0.
    "product_price_above_zero": """
        SELECT id
        FROM products
        WHERE price IS NULL OR price <= 0
    """,
    # Rule 5: no order is created before its customer's account.
    # Dates are stored as 'YYYY-MM-DD HH:MM:SS' text, which sorts in date order.
    "order_not_before_customer": """
        SELECT o.id
        FROM orders o
        JOIN customers c ON c.id = o.customer_id
        WHERE o.created_at < c.created_at
    """,
}


def broken_ids(connection, rule):
    return sorted(row[0] for row in connection.execute(RULES[rule]).fetchall())


# Known data defect found by Rule 1 today. Only this rule is marked; the other four must pass.
KNOWN_DATA_DEFECTS = {
    "order_total_matches_items": (
        "Known data defect: order 57 has total 477.90 but its items add up to 467.90 "
        "(5 x 10.50 + 2 x 38.95 + 5 x 67.50), exactly 10.00 too much. Found by this rule on Day 15."
    ),
}


@pytest.mark.parametrize(
    "rule",
    [
        pytest.param(rule, marks=[pytest.mark.xfail(strict=True, reason=KNOWN_DATA_DEFECTS[rule])])
        if rule in KNOWN_DATA_DEFECTS
        else rule
        for rule in RULES
    ],
)
def test_shop_data_follows_rule(db, rule):
    ids = broken_ids(db, rule)
    assert ids == [], f"{rule}: {len(ids)} rows break the rule, ids {ids}"


# Self check: prove each query can fail, so an empty result means clean data,
# not a broken query. A small in memory copy of the schema holds one good row
# and one planted bad row per rule. The query must find the bad row only.
@pytest.fixture
def sample_db():
    connection = sqlite3.connect(":memory:")
    connection.executescript("""
        CREATE TABLE customers (id INTEGER PRIMARY KEY, name TEXT, email TEXT, country TEXT, created_at TEXT);
        CREATE TABLE products (id INTEGER PRIMARY KEY, name TEXT, category TEXT, price REAL, stock INTEGER);
        CREATE TABLE orders (id INTEGER PRIMARY KEY, customer_id INTEGER, status TEXT, created_at TEXT, total REAL);
        CREATE TABLE order_items (id INTEGER PRIMARY KEY, order_id INTEGER, product_id INTEGER, quantity INTEGER, unit_price REAL);

        INSERT INTO customers VALUES
            (1, 'Christine Juma', 'christine.juma@example.com', 'Kenya', '2025-06-01 09:00:00');

        INSERT INTO products VALUES
            (1, 'Claw Hammer 16oz', 'Hand Tools', 18.99, 8),
            (2, 'Free Sample Tape', 'Hand Tools', 0, 5);                       -- bad for rule 4

        INSERT INTO orders VALUES
            (1, 1, 'delivered', '2026-01-10 10:00:00', 37.98),                -- good order
            (2, 1, 'shipped',   '2026-01-11 10:00:00', 50.00),                -- bad for rule 1
            (3, 1, 'Delivered', '2026-01-12 10:00:00', 18.99),                -- bad for rule 2
            (4, 1, 'pending',   '2025-05-01 10:00:00', 18.99);                -- bad for rule 5

        INSERT INTO order_items VALUES
            (1, 1, 1, 2, 18.99),
            (2, 2, 1, 2, 18.99),
            (3, 3, 1, 1, 18.99),
            (4, 4, 1, 1, 18.99),
            (5, 1, 99, 1, 0);                                                -- bad for rule 3
    """)
    yield connection
    connection.close()


# Note: item 5 has unit price 0, so order 1 still totals 37.98 and stays good for rule 1.
PLANTED = {
    "order_total_matches_items": [2],
    "order_status_is_known": [3],
    "order_item_product_exists": [5],
    "product_price_above_zero": [2],
    "order_not_before_customer": [4],
}


@pytest.mark.parametrize("rule", RULES)
def test_rule_query_finds_the_planted_bad_row(sample_db, rule):
    assert broken_ids(sample_db, rule) == PLANTED[rule]
