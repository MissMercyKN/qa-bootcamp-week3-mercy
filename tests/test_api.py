import requests

BASE_URL = "https://api.practicesoftwaretesting.com"


def test_get_products_returns_200_and_positive_total():
    response = requests.get(f"{BASE_URL}/products", timeout=10)
    assert response.status_code == 200

    body = response.json()
    assert isinstance(body["total"], int)
    assert body["total"] > 0


def test_first_product_has_name_and_price():
    response = requests.get(f"{BASE_URL}/products", timeout=10)
    assert response.status_code == 200

    body = response.json()
    products = body["data"]
    assert len(products) > 0

    first_product = products[0]
    assert isinstance(first_product.get("name"), str)
    assert len(first_product["name"].strip()) > 0
    assert isinstance(first_product.get("price"), (int, float))
    assert first_product["price"] > 0