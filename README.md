# QA Bootcamp: Week 3 starter

This is your starting point for Week 3. Create your own copy with **Use this template**, then clone your copy.

## What's in here

| Folder | What it's for |
|---|---|
| `data/` | `shop.db`, a SQLite database for an online hardware shop (customers, products, orders, order_items). |
| `sql/` | Your SQL queries go here. |
| `python_basics/` | Your Python practice scripts go here. |
| `src/` | Code you will test: `chatbot/` (a returns-policy chatbot) and `agent/` (a customer-support agent). Treat both as black boxes: test them through their functions and don't read their code. |
| `tests/` | Your pytest tests. `test_setup.py` checks your environment is ready. |

## You need

Python 3.9 or newer. Check with `python3 --version` (on Windows: `python --version`).

## Week 3 — Day 12: SQL Data Quality & Python Port

- **`sql/data-quality.sql`**: Contains five SQL integrity queries run against `data/shop.db` (plus an order-total reconciliation stretch query) to detect orphan orders, duplicate customer emails, order items with quantity `< 1`, negative product stock, and orders with no items.
- **`python_basics/`**: Standalone practice scripts (`dictionaries.py`, `functions.py`, and `conditionals.py`) demonstrating safe dictionary `.get()` lookups, typed functions, and conditional branching in Python.
- **`src/profile_validator.py`**: Python port of the Week 2 TypeScript `isNotified` profile validator (`is_notified(user)`), safely returning `True` or `False` across user dictionaries with present, nested-missing, or absent `settings` keys without throwing key or type errors.

## Week 3 — Day 13: Automated Unit, API & SQLite Tests (`pytest`)

- **`tests/conftest.py`**: Shared `pytest` fixtures using `yield` for setup and guaranteed teardown (`cart` creates and deletes temporary API carts; `db` opens and closes a read-only SQLite connection to `data/shop.db`).
- **`tests/test_pytest_basics.py`**: Unit tests covering arithmetic helpers, exception assertions (`pytest.raises`), dictionary checks, and `@pytest.mark.parametrize` examples.
- **`tests/test_profile_validator.py`**: Parametrized unit tests verifying `is_notified(user)` across enabled, missing-key, and `None`-settings edge cases.
- **`tests/test_api.py`**: Read-only API tests against `[https://api.practicesoftwaretesting.com](https://api.practicesoftwaretesting.com)` verifying `GET /products` returns HTTP `200`, a positive catalog `total`, and valid product `name` and `price` fields.
- **`tests/test_cart.py`**: Stateful API tests using the `cart` fixture to verify adding a product (`POST /carts/{id}` + `GET /carts/{id}`) and rejecting payloads missing `quantity` (`422`), with automatic `DELETE /carts/{id}` cleanup.
- **`tests/test_shop_data.py`**: Automated SQLite data-quality checks against `data/shop.db` verifying that every order belongs to an existing customer and no two customers share an email address (expected to fail on existing database integrity defects).

## Set up

Create a virtual environment in the project folder:

```bash
python3 -m venv venv
```

Activate it.

Mac or Linux:

```bash
source venv/bin/activate
```

Windows:

```
venv\Scripts\activate
```

Install the packages:

```bash
pip install -r requirements.txt
```

## Run the tests

Run the full test suite with verbose output:

```bash
pytest -v
```

Run a single test file (for example, API tests only):

```bash
pytest tests/test_api.py -v
```

Expected suite outcome for Day 13: **18 passed** (`test_setup.py`, `test_pytest_basics.py`, `test_profile_validator.py`, `test_api.py`, and `test_cart.py`) and **2 expected failures** in `test_shop_data.py` exposing pre-existing data integrity issues in `data/shop.db` (`3` orphaned orders and `2` duplicate customer email groups).

Because `pytest.ini` puts `src` on the path, your tests can import the code directly:

```python
from chatbot import ask, all_answers
from agent import run_agent
```