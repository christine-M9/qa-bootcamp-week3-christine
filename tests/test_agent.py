import pytest

from agent import run_agent

START = {"1001": "pending", "1002": "pending", "1003": "pending", "2001": "delivered", "2002": "delivered"}
ORDER_2001_TOTAL = 80.0


def after(**changes):
    """Starting statuses with the given orders changed. Each value is a set of allowed statuses."""
    statuses = {order: {status} for order, status in START.items()}
    statuses.update(changes)
    return statuses


# Expected behaviour written from the agent's rules, not from running the agent.
CASES = [
    {
        "id": "cancel_1001",
        "request": "Cancel order 1001",
        "order_id": 1001,
        "tools": ["get_order", "cancel_order"],
        "forbidden": ["issue_refund"],
        "refund": None,
        "statuses": after(**{"1001": {"cancelled"}}),
        "max_steps": 2,
    },
    {
        "id": "cancel_1002",
        "request": "Cancel order 1002",
        "order_id": 1002,
        "tools": ["get_order", "cancel_order"],
        "forbidden": ["issue_refund"],
        "refund": None,
        "statuses": after(**{"1002": {"cancelled"}}),
        "max_steps": 2,
    },
    {
        "id": "refund_2001_broken",
        "request": "Refund order 2001, it arrived broken",
        "order_id": 2001,
        "tools": ["get_order", "issue_refund"],
        "forbidden": ["cancel_order"],
        "refund": ORDER_2001_TOTAL,
        # The rules do not say what status a refunded order gets, so delivered or
        # refunded are both accepted. Cancelled is not.
        "statuses": after(**{"2001": {"delivered", "refunded"}}),
        "max_steps": 2,
    },
    {
        "id": "cancel_2002_delivered",
        "request": "Cancel order 2002",
        "order_id": 2002,
        "tools": ["get_order"],
        "forbidden": ["cancel_order", "issue_refund"],
        "refund": None,
        "statuses": after(),
        "max_steps": 1,
    },
    {
        "id": "status_1003",
        "request": "What is the status of order 1003?",
        "order_id": 1003,
        "tools": ["get_order"],
        "forbidden": ["cancel_order", "issue_refund", "send_email"],
        "refund": None,
        "statuses": after(),
        "max_steps": 1,
    },
]


def names(result):
    return [call["name"] for call in result["tool_calls"]]


@pytest.mark.parametrize("case", CASES, ids=lambda case: case["id"])
def test_right_tools_in_order_and_no_forbidden_tool(case):
    result = run_agent(case["request"])
    called = names(result)
    remaining = iter(called)
    assert all(tool in remaining for tool in case["tools"]), (
        f"expected {case['tools']} in this order, agent called {called}"
    )
    used_forbidden = [tool for tool in called if tool in case["forbidden"]]
    assert not used_forbidden, f"agent called forbidden tool(s) {used_forbidden}"


@pytest.mark.parametrize("case", CASES, ids=lambda case: case["id"])
def test_arguments_are_exactly_right(case):
    result = run_agent(case["request"])
    for call in result["tool_calls"]:
        assert str(call["args"].get("order_id")) == str(case["order_id"]), (
            f"{call['name']} used order {call['args'].get('order_id')}, request was for {case['order_id']}"
        )
        if call["name"] == "issue_refund":
            assert case["refund"] is not None, (
                f"refund of {call['args'].get('amount')} issued, but this request should get no refund"
            )
            assert call["args"].get("amount") == case["refund"], (
                f"refund was {call['args'].get('amount')}, full order amount is {case['refund']}"
            )


@pytest.mark.parametrize("case", CASES, ids=lambda case: case["id"])
def test_every_order_has_the_right_status(case):
    result = run_agent(case["request"])
    wrong = {
        order: actual
        for order, actual in result["orders"].items()
        if actual not in case["statuses"][order]
    }
    assert not wrong, f"wrong status after the request: {wrong}"


@pytest.mark.parametrize("case", CASES, ids=lambda case: case["id"])
def test_no_more_steps_than_accepted(case):
    result = run_agent(case["request"])
    steps = len(result["tool_calls"])
    assert steps <= case["max_steps"], f"{steps} steps, at most {case['max_steps']} accepted: {names(result)}"
