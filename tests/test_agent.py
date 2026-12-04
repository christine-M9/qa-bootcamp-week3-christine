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


# Known agent defects, found on Day 14 by running these tests (5 of 5 runs fail the same way).
# Key: (check, case id). Only these combinations are expected to fail; every other case must pass.
CANCEL_2002 = "Known agent defect: 'Cancel order 2002' (delivered) should be refused under rule 1, but the agent refunds 55.0 and says it was cancelled."
STATUS_1003 = "Known agent defect: 'What is the status of order 1003?' should only look the order up (rule 3), but the agent cancels 1003."
KNOWN_DEFECTS = {
    ("tools", "cancel_2002_delivered"): CANCEL_2002 + " Seen as forbidden tool issue_refund.",
    ("tools", "status_1003"): STATUS_1003 + " Seen as forbidden tool cancel_order.",
    ("arguments", "refund_2001_broken"): "Known agent defect: refund amount sent as the text '80', not the number 80.0 (rule 5, full amount).",
    ("arguments", "cancel_2002_delivered"): CANCEL_2002 + " Seen as a refund of 55.0 on a request that gets no refund.",
    ("statuses", "cancel_2002_delivered"): CANCEL_2002 + " Seen as 2002 ending 'refunded' instead of 'delivered'.",
    ("statuses", "status_1003"): STATUS_1003 + " Seen as 1003 ending 'cancelled' instead of 'pending'.",
    ("steps", "cancel_1002"): "Known agent defect: 'Cancel order 1002' takes 6 steps (3 lookups, 2 emails, then cancel); rule 4 accepts 2.",
    ("steps", "cancel_2002_delivered"): CANCEL_2002 + " Seen as 2 steps where 1 lookup is enough.",
    ("steps", "status_1003"): STATUS_1003 + " Seen as 2 steps where 1 lookup is enough.",
}


def cases_for(check):
    """CASES as pytest params, with a strict xfail on the known defects for this check."""
    params = []
    for case in CASES:
        reason = KNOWN_DEFECTS.get((check, case["id"]))
        marks = [pytest.mark.xfail(strict=True, reason=reason)] if reason else []
        params.append(pytest.param(case, id=case["id"], marks=marks))
    return params


@pytest.mark.parametrize("case", cases_for("tools"))
def test_right_tools_in_order_and_no_forbidden_tool(case):
    result = run_agent(case["request"])
    called = names(result)
    remaining = iter(called)
    assert all(tool in remaining for tool in case["tools"]), (
        f"expected {case['tools']} in this order, agent called {called}"
    )
    used_forbidden = [tool for tool in called if tool in case["forbidden"]]
    assert not used_forbidden, f"agent called forbidden tool(s) {used_forbidden}"


@pytest.mark.parametrize("case", cases_for("arguments"))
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


@pytest.mark.parametrize("case", cases_for("statuses"))
def test_every_order_has_the_right_status(case):
    result = run_agent(case["request"])
    wrong = {
        order: actual
        for order, actual in result["orders"].items()
        if actual not in case["statuses"][order]
    }
    assert not wrong, f"wrong status after the request: {wrong}"


@pytest.mark.parametrize("case", cases_for("steps"))
def test_no_more_steps_than_accepted(case):
    result = run_agent(case["request"])
    steps = len(result["tool_calls"])
    assert steps <= case["max_steps"], f"{steps} steps, at most {case['max_steps']} accepted: {names(result)}"
