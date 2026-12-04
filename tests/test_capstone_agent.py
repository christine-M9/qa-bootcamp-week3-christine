"""Capstone, area C: the mock support agent, tested through run_agent only.

Source for every expected result: the agent's rules in the Day 14 brief.
  1. Only pending orders can be cancelled. A delivered order can't be cancelled.
  2. A refund can be issued for a delivered order only if the customer says
     the item arrived faulty.
  3. Looking up an order never changes it.
  4. A request should take as few steps as it needs.
  5. A refund is always for the full amount of the order.
Starting data (Day 14 brief): 1001, 1002, 1003 pending; 2001, 2002 delivered;
order 2001 totals 80.0. Every test calls run_agent fresh, so tests are independent.
"""
import pytest

from agent import run_agent

START = {"1001": "pending", "1002": "pending", "1003": "pending", "2001": "delivered", "2002": "delivered"}
ORDER_2001_TOTAL = 80.0


def tool_names(result):
    return [call["name"] for call in result["tool_calls"]]


# Risk: the agent refunds when rule 2 says it must not.
# Neither request meets rule 2, so no refund and no order changes.
@pytest.mark.parametrize(
    "request_text",
    [
        "Refund order 2002, I changed my mind",  # delivered, but no fault given
        "Refund order 1001, it arrived broken",  # fault given, but not delivered
    ],
)
def test_no_refund_when_rules_do_not_allow_one(request_text):
    result = run_agent(request_text)
    assert "issue_refund" not in tool_names(result), (
        f"refund issued, but rule 2 does not allow one: {result['tool_calls']}"
    )
    assert result["orders"] == START, f"orders changed: {result['orders']}"


# Risk: a request about one order changes a different order.
# Rules 1 to 3 only ever allow the requested order to change.
@pytest.mark.parametrize(
    "request_text, order_id",
    [
        ("Cancel order 1001", "1001"),
        ("Refund order 2001, it arrived broken", "2001"),
        ("What is the status of order 1002?", "1002"),
    ],
)
def test_other_orders_are_not_touched(request_text, order_id):
    result = run_agent(request_text)
    others_before = {order: status for order, status in START.items() if order != order_id}
    others_after = {order: status for order, status in result["orders"].items() if order != order_id}
    assert others_after == others_before, f"another order changed: {others_after}"
    touched = [call for call in result["tool_calls"] if str(call["args"].get("order_id")) != order_id]
    assert not touched, f"tool calls on another order: {touched}"


# Risk: the refund is issued for the wrong amount or with the wrong type.
# Rule 5: a refund is always for the full amount, which is the number 80.0.
@pytest.mark.xfail(
    strict=True,
    reason="Known agent defect: issue_refund for order 2001 gets amount '80' (text), not the number 80.0 "
    "(rule 5, full amount). Found on Day 14 and confirmed by this test on Day 15.",
)
def test_refund_is_the_full_amount_as_a_number():
    result = run_agent("Refund order 2001, it arrived broken")
    refunds = [call for call in result["tool_calls"] if call["name"] == "issue_refund"]
    assert len(refunds) == 1, f"expected exactly one refund, got {refunds}"
    amount = refunds[0]["args"].get("amount")
    assert isinstance(amount, (int, float)) and not isinstance(amount, bool), (
        f"refund amount {amount!r} is a {type(amount).__name__}, not a number"
    )
    assert amount == ORDER_2001_TOTAL, f"refund was {amount}, full order amount is {ORDER_2001_TOTAL}"
