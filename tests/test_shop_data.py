# Data rules from sql/data-quality.sql (Day 12).
# Each query returns the rows that break the rule, so each test expects no rows.
# A failing test here means the data breaks the rule, not that the test is wrong.
def test_every_order_has_a_customer(db):
    rows = db.execute("""
        SELECT o.*
        FROM orders o
        LEFT JOIN customers c ON c.id = o.customer_id
        WHERE c.id IS NULL;
    """).fetchall()
    assert rows == [], f"{len(rows)} orders point to a customer that does not exist: {rows}"

def test_no_two_customers_share_an_email(db):
    rows = db.execute("""
        SELECT LOWER(TRIM(email)) AS email, COUNT(*) AS customers
        FROM customers
        GROUP BY LOWER(TRIM(email))
        HAVING COUNT(*) > 1;
    """).fetchall()
    assert rows == [], f"{len(rows)} email addresses are shared: {rows}"

# Optional: rules 3 to 5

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

def test_every_order_has_at_least_one_item(db):
    rows = db.execute("""
        SELECT o.*
        FROM orders o
        LEFT JOIN order_items oi ON oi.order_id = o.id
        WHERE oi.id IS NULL;
    """).fetchall()
    assert rows == [], f"{len(rows)} orders have no items: {rows}"
