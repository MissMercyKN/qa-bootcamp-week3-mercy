import requests

BASE_URL = "https://api.practicesoftwaretesting.com"
JSON_HEADERS = {"Accept": "application/json"}


def get_first_product_id() -> str:
    response = requests.get(f"{BASE_URL}/products", headers=JSON_HEADERS, timeout=10)
    assert response.status_code == 200
    return response.json()["data"][0]["id"]


def test_add_product_to_cart(cart):
    print(f"Created cart ID: {cart}")
    product_id = get_first_product_id()

    add_response = requests.post(
        f"{BASE_URL}/carts/{cart}",
        json={"product_id": product_id, "quantity": 2},
        headers=JSON_HEADERS,
        timeout=10,
    )
    assert add_response.status_code in (200, 201)

    get_response = requests.get(f"{BASE_URL}/carts/{cart}", headers=JSON_HEADERS, timeout=10)
    assert get_response.status_code == 200

    cart_items = get_response.json().get("cart_items", [])
    matching_items = [item for item in cart_items if item.get("product_id") == product_id]
    assert len(matching_items) == 1
    assert matching_items[0]["quantity"] == 2


def test_add_product_missing_quantity_rejected(cart):
    print(f"Created cart ID: {cart}")
    product_id = get_first_product_id()

    response = requests.post(
        f"{BASE_URL}/carts/{cart}",
        json={"product_id": product_id},
        headers=JSON_HEADERS,
        timeout=10,
    )
    assert response.status_code == 422

    body = response.json()
    assert "quantity" in body["message"].lower()