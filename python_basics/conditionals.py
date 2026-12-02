def check_stock_status(stock: int) -> str:
    if stock < 0:
        return "ERROR: Negative stock detected"
    elif stock == 0:
        return "Out of stock"
    elif stock <= 5:
        return f"Low stock ({stock} remaining)"
    else:
        return f"In stock ({stock} available)"


for level in [-2, 0, 3, 25]:
    print(f"Stock {level}: {check_stock_status(level)}")