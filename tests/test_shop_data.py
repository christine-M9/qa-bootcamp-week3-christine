import pytest

# Data rules from sql/data-quality.sql (Day 12).
# Each query returns the rows that break the rule, so each test expects no rows.
# A failing test here means the data breaks the rule, not that the test is wrong.
@pytest.mark.xfail(strict=True, reason="Known data defect: orders 1, 24 and 48 point to customers 9003, 9002 and 9001, which do not exist (no foreign key on orders.customer_id). Found with the Day 12 Rule 1 query.")
def test_every_order_has_a_customer(db):
    rows = db.execute("""
        SELECT o.*
        FROM orders o
        LEFT JOIN customers c ON c.id = o.customer_id
        WHERE c.id IS NULL;
    """).fetchall()
    assert rows == [], f"{len(rows)} orders point to a customer that does not exist: {rows}"

@pytest.mark.xfail(strict=True, reason="Known data defect: faraji.bello@example.com and neema.achola@example.com are each used by 2 customers (no UNIQUE constraint on email). Found with the Day 12 Rule 2 query.")
def test_no_two_customers_share_an_email(db):
    rows = db.execute("""
        SELECT LOWER(TRIM(email)) AS email, COUNT(*) AS customers
        FROM customers
        GROUP BY LOWER(TRIM(email))
        HAVING COUNT(*) > 1;
    """).fetchall()
    assert rows == [], f"{len(rows)} email addresses are shared: {rows}"

# Optional: rules 3 to 5

@pytest.mark.xfail(strict=True, reason="Known data defect: order items 77, 110, 130 and 135 have quantity 0, -2, -1 and 0 (no CHECK on quantity). Found with the Day 12 Rule 3 query.")
def test_every_order_item_has_quantity_of_at_least_1(db):
    rows = db.execute("""
        SELECT *
        FROM order_items
        WHERE quantity < 1 OR quantity IS NULL;
    """).fetchall()
    assert rows == [], f"{len(rows)} order items have a quantity below 1: {rows}"

def test_no_product_has_negative_stock(db):
    rows = db.execute("""
        SELECT *
        FROM products
        WHERE stock < 0;
    """).fetchall()
    assert rows == [], f"{len(rows)} products have negative stock: {rows}"

@pytest.mark.xfail(strict=True, reason="Known data defect: orders 11 and 36 have no order items and a total of 0.0. Found with the Day 12 Rule 5 query.")
def test_every_order_has_at_least_one_item(db):
    rows = db.execute("""
        SELECT o.*
        FROM orders o
        LEFT JOIN order_items oi ON oi.order_id = o.id
        WHERE oi.id IS NULL;
    """).fetchall()
    assert rows == [], f"{len(rows)} orders have no items: {rows}"
