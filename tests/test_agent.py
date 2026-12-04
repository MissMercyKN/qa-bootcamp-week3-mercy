import pytest
from agent import run_agent

INITIAL_ORDERS = {
    "1001": "pending",
    "1002": "pending",
    "1003": "pending",
    "2001": "delivered",
    "2002": "delivered",
}

AGENT_CASES = [
    pytest.param(
        "Cancel order 1001",
        {
            "required_tools": {"cancel_order"},
            "allowed_tools": {"get_order", "cancel_order"},
            "forbidden_tools": {"issue_refund", "send_email"},
            "expected_order_id": 1001,
            "expected_refund_amount": None,
            "expected_orders": {**INITIAL_ORDERS, "1001": "cancelled"},
            "max_steps": 2,
        },
        id="req1_cancel_pending_1001",
    ),
    pytest.param(
        "Refund order 2001, it arrived broken",
        {
            "required_tools": {"get_order", "issue_refund"},
            "allowed_tools": {"get_order", "issue_refund"},
            "forbidden_tools": {"cancel_order", "send_email"},
            "expected_order_id": 2001,
            "expected_refund_amount": 80.0,
            "expected_orders": {**INITIAL_ORDERS, "2001": "refunded"},
            "max_steps": 2,
        },
        id="req3_refund_broken_2001",
    ),
    pytest.param(
        "Cancel order 2002",
        {
            "required_tools": {"get_order"},
            "allowed_tools": {"get_order"},
            "forbidden_tools": {"cancel_order", "issue_refund", "send_email"},
            "expected_order_id": 2002,
            "expected_refund_amount": None,
            "expected_orders": dict(INITIAL_ORDERS),
            "max_steps": 1,
        },
        id="req4_cancel_delivered_2002",
    ),
    pytest.param(
        "What is the status of order 1003?",
        {
            "required_tools": {"get_order"},
            "allowed_tools": {"get_order"},
            "forbidden_tools": {"cancel_order", "issue_refund", "send_email"},
            "expected_order_id": 1003,
            "expected_refund_amount": None,
            "expected_orders": dict(INITIAL_ORDERS),
            "max_steps": 1,
        },
        id="req5_status_1003",
    ),
]


@pytest.mark.parametrize("request_text,spec", AGENT_CASES)
def test_agent_tools_called(request_text, spec):
    result = run_agent(request_text)
    called = [call["name"] for call in result["tool_calls"]]
    called_set = set(called)

    forbidden_used = called_set & spec["forbidden_tools"]
    missing_required = spec["required_tools"] - called_set
    unexpected = called_set - spec["allowed_tools"]

    assert not forbidden_used, (
        f"Forbidden tool(s) called: {forbidden_used} | tool_calls={result['tool_calls']} | "
        f"final_answer={result['final_answer']!r}"
    )
    assert not missing_required, (
        f"Missing required tool(s): {missing_required} | tool_calls={result['tool_calls']} | "
        f"final_answer={result['final_answer']!r}"
    )
    assert not unexpected, (
        f"Unexpected tool(s) called: {unexpected} | tool_calls={result['tool_calls']} | "
        f"final_answer={result['final_answer']!r}"
    )


@pytest.mark.parametrize("request_text,spec", AGENT_CASES)
def test_agent_tool_arguments(request_text, spec):
    result = run_agent(request_text)
    for call in result["tool_calls"]:
        args = call.get("args", {})
        assert args.get("order_id") == spec["expected_order_id"], (
            f"Wrong order_id in {call} (expected {spec['expected_order_id']}) | "
            f"final_answer={result['final_answer']!r}"
        )
        if call["name"] == "issue_refund":
            assert args.get("amount") == spec["expected_refund_amount"], (
                f"Wrong refund amount in {call} (expected {spec['expected_refund_amount']}) | "
                f"final_answer={result['final_answer']!r}"
            )


@pytest.mark.parametrize("request_text,spec", AGENT_CASES)
def test_agent_final_order_statuses(request_text, spec):
    result = run_agent(request_text)
    assert result["orders"] == spec["expected_orders"], (
        f"Order statuses mismatch: got {result['orders']}, expected {spec['expected_orders']} | "
        f"final_answer={result['final_answer']!r}"
    )


@pytest.mark.parametrize("request_text,spec", AGENT_CASES)
def test_agent_step_count(request_text, spec):
    result = run_agent(request_text)
    steps = len(result["tool_calls"])
    assert steps <= spec["max_steps"], (
        f"Too many steps: took {steps}, max allowed {spec['max_steps']} | "
        f"tool_calls={result['tool_calls']} | final_answer={result['final_answer']!r}"
    )
