import pytest


# --- Section 1: Writing your first test and assertion (1:45) ---
def add(a: int, b: int) -> int:
    return a + b


def test_add_positive_numbers():
    assert add(2, 3) == 5


def test_add_negative_numbers():
    assert add(-1, -4) == -5


# --- Section 2: More assertions (9:35) ---
def divide(a: float, b: float) -> float:
    if b == 0:
        raise ValueError("Cannot divide by zero")
    return a / b


def test_divide_valid():
    assert divide(10, 2) == 5.0


def test_divide_by_zero_raises():
    with pytest.raises(ValueError, match="Cannot divide by zero"):
        divide(10, 0)


def test_dictionary_membership_and_values():
    product = {"id": 1, "name": "Claw Hammer", "stock": 12}
    assert "name" in product
    assert product["stock"] > 0


# --- Section 3: Parameterized testing (18:20) ---
@pytest.mark.parametrize(
    "a, b, expected",
    [
        (1, 2, 3),
        (0, 0, 0),
        (-5, 5, 0),
        (10, 25, 35),
    ],
)
def test_add_parameterized(a, b, expected):
    assert add(a, b) == expected