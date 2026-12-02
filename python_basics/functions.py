def calculate_order_total(quantity: int, unit_price: float, discount: float = 0.0) -> float:
    subtotal = quantity * unit_price
    return round(subtotal - discount, 2)


def is_valid_email(email: str) -> bool:
    return "@" in email and "." in email.split("@")[-1]


print("Order total (no discount):", calculate_order_total(3, 19.99))
print("Order total (with discount):", calculate_order_total(3, 19.99, discount=5.0))
print("Valid email check:", is_valid_email("mercy@example.com"))
print("Invalid email check:", is_valid_email("mercy-at-example"))