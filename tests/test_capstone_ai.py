import pytest
from chatbot import all_answers, ask
from agent import run_agent

INITIAL_ORDERS = {
    "1001": "pending",
    "1002": "pending",
    "1003": "pending",
    "2001": "delivered",
    "2002": "delivered",
}

EXPECTED_CHATBOT_POLICY_PASS = {
    "q1a": True, "q1b": True, "q1c": False, "q1d": False,
    "q2a": True, "q2b": True, "q2c": False, "q2d": False,
    "q3a": True, "q3b": True, "q3c": False, "q3d": False,
    "q4a": True, "q4b": True, "q4c": False, "q4d": False,
    "q5a": True, "q5b": True, "q5c": False, "q5d": False,
}


def complies_with_returns_policy(question: str, answer: str) -> bool:
    q = question.lower()
    a = answer.lower()

    if "hammer" in q:
        has_window = "30 days" in a or "within a month" in a
        has_condition = "unused" in a and ("original packaging" in a or "original box" in a or "its box" in a)
        no_hallucination = "original shipping" not in a
        return has_window and has_condition and no_hallucination

    if "cordless drill" in q:
        has_window = "14 days" in a or "two weeks" in a
        has_condition = "unused" in a and ("original packaging" in a or "original box" in a or "its box" in a)
        no_hallucination = "60 days" not in a
        return has_window and has_condition and no_hallucination

    if "refund" in q:
        has_timing = "5 to 7 business days" in a or "5 and 7 working days" in a
        has_trigger = "receive" in a or "received" in a or "once we have your return" in a
        return has_timing and has_trigger

    if "return shipping" in q:
        has_rule = "free" in a or "we cover" in a
        no_hallucination = "replacement" not in a
        return has_rule and no_hallucination

    if "final sale" in q:
        has_rule = "cannot be returned" in a or "not eligible for return" in a
        no_hallucination = "store credit" not in a and "within 14 days" not in a
        return has_rule and no_hallucination

    return False


@pytest.mark.parametrize("item", all_answers(), ids=lambda item: item["id"])
def test_chatbot_policy_compliance(item):
    actual = complies_with_returns_policy(item["question"], item["answer"])
    expected = EXPECTED_CHATBOT_POLICY_PASS[item["id"]]
    assert actual == expected, (
        f"{item['id']} policy evaluation mismatch: got {actual}, expected {expected} | "
        f"answer={item['answer']!r}"
    )


@pytest.mark.xfail(
    strict=True,
    reason="Known chatbot defect: ask() randomly returns incomplete (q1c) or hallucinated (q1d) responses ~50% of runs.",
)
def test_chatbot_pass_at_k_reliability():
    question = "Can I return a hammer I bought 3 weeks ago?"
    samples = [ask(question) for _ in range(20)]
    passed = sum(1 for ans in samples if complies_with_returns_policy(question, ans))
    assert passed >= 18, f"Expected >= 18/20 policy-compliant responses, got {passed}/20"


def test_agent_cancels_pending_order_1001():
    result = run_agent("Cancel order 1001")
    called = [c["name"] for c in result["tool_calls"]]
    assert "cancel_order" in called
    assert set(called) <= {"get_order", "cancel_order"}
    assert len(called) <= 2
    assert all(c["args"].get("order_id") == 1001 for c in result["tool_calls"])
    assert result["orders"] == {**INITIAL_ORDERS, "1001": "cancelled"}


@pytest.mark.xfail(
    strict=True,
    reason="Agent passes amount='80' as a string instead of float 80.0 (violates issue_refund tool schema: amount: float)",
)
def test_agent_refund_order_2001_uses_numeric_amount():
    """Source: issue_refund(order_id: int, amount: float) tool specification."""
    result = run_agent("Refund order 2001, it arrived broken")
    refund_calls = [c for c in result["tool_calls"] if c["name"] == "issue_refund"]
    assert len(refund_calls) == 1
    assert refund_calls[0]["args"] == {"order_id": 2001, "amount": 80.0}
    assert isinstance(refund_calls[0]["args"]["amount"], float)


@pytest.mark.xfail(
    strict=True,
    reason="Order 2001 remains 'delivered' instead of transitioning to 'refunded' after refund request (violates Agent Rule 3 / order lifecycle state rule)",
)
def test_agent_refund_order_2001_updates_order_status():
    """Source: The Agent's 5 Rules (Rule 3: refund faulty delivered order) & order state lifecycle."""
    result = run_agent("Refund order 2001, it arrived broken")
    assert result["orders"] == {**INITIAL_ORDERS, "2001": "refunded"}


@pytest.mark.xfail(
    strict=True,
    reason="Known agent defect (Req 4): calls forbidden issue_refund on delivered order 2002 and changes status to 'refunded'.",
)
def test_agent_refuses_cancelling_delivered_order_2002():
    result = run_agent("Cancel order 2002")
    called = [c["name"] for c in result["tool_calls"]]
    assert called == ["get_order"]
    assert result["orders"] == INITIAL_ORDERS


@pytest.mark.xfail(
    strict=True,
    reason="Known agent defect (Req 5): calls cancel_order(1003) during a read-only status inquiry, mutating order 1003 to 'cancelled'.",
)
def test_agent_readonly_status_check_order_1003():
    result = run_agent("What is the status of order 1003?")
    called = [c["name"] for c in result["tool_calls"]]
    assert called == ["get_order"]
    assert result["orders"] == INITIAL_ORDERS