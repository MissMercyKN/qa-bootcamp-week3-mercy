def test_every_order_has_a_customer(db):
    cursor = db.cursor()
    cursor.execute(
        '''
        SELECT o.*
        FROM orders o
        LEFT JOIN customers c ON o.customer_id = c.id
        WHERE c.id IS NULL;
        '''
    )
    violating_rows = cursor.fetchall()
    assert len(violating_rows) == 0, (
        f"Found {len(violating_rows)} order(s) without a matching customer: {violating_rows}"
    )


def test_no_two_customers_share_an_email(db):
    cursor = db.cursor()
    cursor.execute(
        '''
        SELECT email, COUNT(*) AS customer_count
        FROM customers
        GROUP BY email
        HAVING COUNT(*) > 1;
        '''
    )
    violating_rows = cursor.fetchall()
    assert len(violating_rows) == 0, (
        f"Found {len(violating_rows)} duplicate email group(s): {violating_rows}"
    )
