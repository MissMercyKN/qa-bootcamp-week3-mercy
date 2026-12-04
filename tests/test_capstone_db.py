import sqlite3
import pytest


@pytest.fixture(scope="module")
def ro_db():
    conn = sqlite3.connect("file:data/shop.db?mode=ro", uri=True)
    yield conn
    conn.close()


def test_valid_order_statuses(ro_db):
    allowed = {"pending", "shipped", "delivered", "cancelled"}
    rows = ro_db.execute("SELECT id, status FROM orders").fetchall()
    invalid = [(oid, status) for oid, status in rows if status not in allowed]
    assert not invalid, f"Orders with invalid status values: {invalid}"


def test_no_negative_product_stock_or_nonpositive_price(ro_db):
    bad_products = ro_db.execute(
        "SELECT id, name, price, stock FROM products WHERE stock < 0 OR price <= 0"
    ).fetchall()
    assert not bad_products, f"Products with negative stock or non-positive price: {bad_products}"


@pytest.mark.parametrize(
    "table,column",
    [
        ("customers", "email"),
        ("orders", "status"),
        ("orders", "total"),
        ("order_items", "quantity"),
        ("products", "price"),
    ],
)
def test_required_columns_not_null(ro_db, table, column):
    null_rows = ro_db.execute(
        f"SELECT id FROM {table} WHERE {column} IS NULL"
    ).fetchall()
    assert not null_rows, f"NULL values found in {table}.{column} for IDs: {null_rows}"


@pytest.mark.xfail(
    strict=True,
    reason="Known DB defect: orders 1, 24, and 48 reference missing customer_ids (9003, 9002, 9001).",
)
def test_no_orphan_orders(ro_db):
    orphans = ro_db.execute(
        """
        SELECT o.id, o.customer_id, o.status
        FROM orders o
        LEFT JOIN customers c ON o.customer_id = c.id
        WHERE c.id IS NULL
        """
    ).fetchall()
    assert not orphans, f"Orphan orders with no matching customer: {orphans}"


@pytest.mark.xfail(
    strict=True,
    reason="Known DB defect: duplicate customer emails exist for IDs (6, 22) and (10, 29).",
)
def test_unique_customer_emails(ro_db):
    dups = ro_db.execute(
        """
        SELECT id, name, email
        FROM customers
        WHERE email IN (
            SELECT email FROM customers GROUP BY email HAVING COUNT(*) > 1
        )
        ORDER BY email, id
        """
    ).fetchall()
    assert not dups, f"Customers sharing duplicate emails: {dups}"


@pytest.mark.xfail(
    strict=True,
    reason="Known DB defect: order_items IDs 77, 110, 130, and 135 have quantity <= 0.",
)
def test_order_items_positive_quantity_and_price(ro_db):
    bad_items = ro_db.execute(
        """
        SELECT id, order_id, product_id, quantity, unit_price
        FROM order_items
        WHERE quantity <= 0 OR unit_price <= 0
        """
    ).fetchall()
    assert not bad_items, f"Order items with non-positive quantity or unit_price: {bad_items}"


@pytest.mark.xfail(
    strict=True,
    reason="Known DB defect: order 57 recorded total is 477.9 vs calculated line-item sum 467.9.",
)
def test_order_totals_match_line_items(ro_db):
    mismatches = ro_db.execute(
        """
        SELECT o.id, o.total, ROUND(COALESCE(SUM(oi.quantity * oi.unit_price), 0), 2) AS calc_total
        FROM orders o
        LEFT JOIN order_items oi ON oi.order_id = o.id
        GROUP BY o.id, o.total
        HAVING ABS(o.total - COALESCE(SUM(oi.quantity * oi.unit_price), 0)) > 0.01
        """
    ).fetchall()
    assert not mismatches, f"Orders where total != SUM(quantity * unit_price): {mismatches}"
