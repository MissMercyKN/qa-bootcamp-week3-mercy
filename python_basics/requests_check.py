import requests

response = requests.get(
    "https://api.practicesoftwaretesting.com/products",
    timeout=10,
)

data = response.json()

print("Status code:", response.status_code)
print("Total products:", data["total"])