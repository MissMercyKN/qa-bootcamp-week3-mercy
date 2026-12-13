# QA Bootcamp Week 3 — Capstone Test Suite

## How to Run the Tests

- **Run the main regression & capstone suite (shows `XFAIL` defect reasons):**
  `pytest -rx`
- **Run Thursday's isolated chatbot evaluation experiments:**
  `pytest experiments/ -v`

## What Each Test File Covers

- **`tests/test_setup.py`**: Verifies the local/CI Python environment meets the minimum version requirement (`Python >= 3.9`).
- **`tests/test_capstone_db.py` (Area B — Shop Database `data/shop.db`)**: Connects in strict read-only URI mode (`file:data/shop.db?mode=ro`) to verify lifecycle status values, non-negative stock/positive prices, non-null required columns across all 4 tables (`customers`, `orders`, `order_items`, `products`), referential integrity, unique customer emails, line-item quantities, and order totals.
- **`tests/test_capstone_ai.py` (Area C — Returns Chatbot & Support Agent)**: Evaluates black-box chatbot policy compliance across all 20 dataset items (`q1a`–`q5d`), samples live `ask()` consistency (`pass@k`), and verifies support agent tool calls, argument types/values, step limits, and post-run order states via `run_agent()`.
- **`experiments/test_chatbot_rules.py` & `experiments/test_chatbot_similarity.py`**: Exploratory evaluation scripts comparing deterministic keyword rules, `SequenceMatcher` similarity (`0.55` threshold), and `pass@k` consistency against human ground-truth labels.

## Expected Failures (`@pytest.mark.xfail(..., strict=True)`)

If a test marked with `strict=True` unexpectedly starts passing (`XPASS`), pytest treats it as a hard failure—alerting the team that the underlying bug has been fixed so the `xfail` marker can be removed and the test promoted to a permanent passing check.

| Test File & Function | Expected Status | Known Defect & How It Was Found |
|---|---|---|
| `tests/test_capstone_db.py::test_no_orphan_orders` | `XFAIL` | Orders `1`, `24`, and `48` reference missing `customer_id` records (`9003`, `9002`, `9001`), found via read-only `LEFT JOIN` inspection of `orders` and `customers`. |
| `tests/test_capstone_db.py::test_unique_customer_emails` | `XFAIL` | Duplicate customer emails exist for IDs `(6, 22)` (`neema.achola@example.com`) and `(10, 29)` (`faraji.bello@example.com`), found via `GROUP BY email HAVING COUNT(*) > 1`. |
| `tests/test_capstone_db.py::test_order_items_positive_quantity_and_price` | `XFAIL` | Line items `77`, `110`, `130`, and `135` in `order_items` have `quantity <= 0` (`0`, `-2`, `-1`, `0`), found via read-only range filtering. |
| `tests/test_capstone_db.py::test_order_totals_match_line_items` | `XFAIL` | Order `57` records `total = 477.9` while its line items sum to `467.9`, found via `SUM(quantity * unit_price)` reconciliation. |
| `tests/test_capstone_ai.py::test_chatbot_pass_at_k_reliability` | `XFAIL` | Live `ask()` randomly emits incomplete (`q1c`) or hallucinated (`q1d`) responses ~50% of runs, failing the `>= 18/20` (`90%`) consistency threshold. |
| `tests/test_capstone_ai.py::test_agent_refund_order_2001_uses_numeric_amount` | `XFAIL` | Request 3 passes string `'80'` instead of numeric `float` `80.0` to `issue_refund` — sourced from `issue_refund(order_id: int, amount: float)` tool specification. |
| `tests/test_capstone_ai.py::test_agent_refund_order_2001_updates_order_status` | `XFAIL` | Request 3 leaves order `2001` in `'delivered'` status instead of transitioning to `'refunded'` — sourced from The Agent's 5 Rules (Rule 3) & order state lifecycle rules. |
| `tests/test_capstone_ai.py::test_agent_refuses_cancelling_delivered_order_2002` | `XFAIL` | Request 4 calls forbidden `issue_refund(2002, 55.0)` on a delivered order and mutates order `2002` to `'refunded'`. |
| `tests/test_capstone_ai.py::test_agent_readonly_status_check_order_1003` | `XFAIL` | Request 5 calls forbidden `cancel_order(1003)` during a read-only status inquiry, silently cancelling order `1003`. |