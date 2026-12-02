customer = {
    "id": 101,
    "name": "Mercy Njoroge",
    "email": "mercy@example.com",
    "active": True,
}

# Accessing keys directly vs safely with .get()
print("Name:", customer["name"])
print("Email:", customer.get("email"))
print("Phone (missing key with default):", customer.get("phone", "Not provided"))

# Adding and updating keys
customer["role"] = "QA Engineer"
customer["active"] = False
print("Updated customer:", customer)