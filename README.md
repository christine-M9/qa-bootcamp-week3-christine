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

```bash
pytest
```

You should see `1 passed`. Because `pytest.ini` puts `src` on the path, your tests can import the code directly:

```python
from chatbot import ask, all_answers
from agent import run_agent
```

## Day 12 work

| File | What it does |
|---|---|
| `sql/data-quality.sql` | Five data quality checks on `shop.db`. Each query returns only the rows that break a rule, so no rows means the rule holds. Covers orders with no customer, duplicate emails, quantities below 1, negative stock, orders with no items, and a stretch check that order totals match their items. |
| `python_basics/dictionaries.py` | Dictionary basics: create, read with `[]` and `.get()`, add, copy, remove, and a list of dicts. |
| `python_basics/functions.py` | Functions with default values, return values, a function that returns `None`, and a lambda. |
| `python_basics/conditionals.py` | `if`, `elif`, `else`, nested ifs, `and`, `or`, `not`, `in`, and `is None`. |
| `src/profile_validator.py` | The Week 2 TypeScript profile validator ported to Python. `is_notified(user)` returns the notifications value, or `False` when `settings` or `notifications` is missing, with no errors. |

Run any of the Python files from the repo root, for example:

```bash
python src/profile_validator.py
```

## Day 13 tests

Activate the venv first, then run from the repo root.

Run everything:

```bash
pytest -v
```

Run one file:

```bash
pytest tests/test_cart.py -v
```

| File | What it covers |
|---|---|
| `tests/conftest.py` | Two fixtures. `cart` creates a cart on the Toolshop API, gives the test its id, and deletes it afterwards, even if the test fails. `db` opens `data/shop.db` read only and closes it afterwards. |
| `tests/test_pytest_basics.py` | Code along from the pytest video: first assertions, `pytest.raises`, `in`, `isinstance`, and parametrize. Tests `src/my_functions.py`. |
| `tests/test_profile_validator.py` | `is_notified` as one parametrized test: notifications on, no settings, empty settings, and settings sent as null. |
| `tests/test_api.py` | `GET /products` returns 200 with a `total` above 0, and the first product has a name and a price. |
| `tests/test_cart.py` | Uses the `cart` fixture. Adding a product works, and a missing quantity returns 422. |
| `tests/test_shop_data.py` | Uses the `db` fixture. The Day 12 data rules as tests: each query must return no rows. |

### Tests that fail on purpose

Four tests in `tests/test_shop_data.py` fail because `shop.db` really breaks the rules. The tests are doing their job. Since Day 15 they are marked `xfail(strict=True)` (see Day 15 below).

| Test | Rows | Why |
|---|---|---|
| `test_every_order_has_a_customer` | 3 | Orders 1, 24, 48 point to customers 9003, 9002, 9001, which do not exist. |
| `test_no_two_customers_share_an_email` | 2 | Two email addresses are each used by two different customers. |
| `test_every_order_item_has_quantity_of_at_least_1` | 4 | Order items with quantity 0, -1 or -2. |
| `test_every_order_has_at_least_one_item` | 2 | Orders 11 and 36 have no items. |

`test_no_product_has_negative_stock` passes, because no product has negative stock.

### Tests that need the internet

`test_api.py` and `test_cart.py` call `https://api.practicesoftwaretesting.com` with `timeout=10`. If that API is down or slow they fail or error. That is an environment problem, not a product defect.

Requests to `POST /carts/{id}` send `Accept: application/json`. Without it, the API answers a validation error with a redirect to its home page, which ends in a 404 instead of the real 422.

## Day 14: AI testing

Two ways to run tests, from the repo root with the venv active:

| Command | What it runs |
|---|---|
| `pytest` | The regression tests in `tests/`. `pytest.ini` sets `testpaths = tests`, so today's experiments are not included. |
| `pytest experiments/` | Today's experiments on the returns chatbot in `src/chatbot/`. These compare checks against my own labels; they are not regression tests. |

| File | What it covers |
|---|---|
| `experiments/labels.py` | My good or bad label for each of the 20 chatbot answers, used as ground truth. |
| `experiments/test_chatbot_rules.py` | `rule_check(question, answer)` with simple phrase and number rules, one parametrized test that compares it with my labels, and a pass at k test: question 1 asked 10 times must pass the rules at least 8 times. |
| `experiments/test_chatbot_similarity.py` | Scores each answer against its policy line with `difflib`. Passes at 0.65 or above, compared with my labels. |
| `experiments/judge_prompt.txt` | The prompt I gave ChatGPT to judge eight answers with named categories. |
| `tests/test_agent.py` | The mock support agent in `src/agent/`. Five requests, four checks each: right tools and no forbidden tool, exact arguments, every order's status afterwards, and no more steps than accepted. Expected values come from the agent's rules, not from its output. |

### Experiments that fail on purpose

`pytest experiments/` shows failures every run. Each one is a place where a check disagrees with my label, which is what the experiment is meant to find.

| Test | Fails on | Why |
|---|---|---|
| `test_rule_check_agrees_with_my_label` | q2d, q3d, q4d, q5d | The rules find the right facts but miss made up extras, and q3d counts the refund days from the wrong day. |
| `test_similarity_agrees_with_my_label` | q1b, q2b, q3b, q4b, q5b | Good answers in different words score below 0.65. |
| `test_question_1_passes_at_least_8_of_10` | most runs | `ask()` is random and about 3 in 10 answers fail the rules, so 8 of 10 only passes about 4 runs in 10. |

### Agent tests that fail on purpose

9 of the 20 tests in `tests/test_agent.py` fail because the agent has real defects. They stay in `tests/` as regression tests. Since Day 15 they are marked `xfail(strict=True)` (see Day 15 below).

| Request | Failing checks | Defect |
|---|---|---|
| Cancel order 1002 | steps | 6 steps: three lookups and two emails before cancelling. |
| Refund order 2001, it arrived broken | arguments | The refund amount is sent as the text "80", not the number 80.0. |
| Cancel order 2002 | tools, arguments, statuses, steps | A delivered order cannot be cancelled, but the agent refunds 55.0 instead and tells the customer it was cancelled. |
| What is the status of order 1003? | tools, statuses, steps | A status question cancels order 1003, while the answer says it is pending. |

On Day 14, `pytest` showed 13 failed: these 9 plus the 4 Day 13 data rule tests. From Day 15 they show as xfailed.

## Day 15: Week 3 capstone

Areas tested: the shop database (`data/shop.db`) and the support agent (`src/agent/`). The Toolshop API was left out because it is a live shared server, so CI would depend on the network.

### How to run

From the repo root with the venv active:

```bash
pip install -r requirements.txt
pytest -rx
```

The run should end with passes and expected failures, and no failures: `48 passed, 15 xfailed`. `-rx` prints the reason for every expected failure.

### Capstone test files

| File | What it covers |
|---|---|
| `tests/test_capstone_db.py` | Five new data rules, one parametrized test: order total equals its items, order status is one of pending, shipped, delivered or cancelled, every order item has a real product, every product costs more than 0, and no order is older than its customer. A second parametrized test runs each rule on a small in memory database with one planted bad row, and must find that row only. This proves an empty result means clean data, not a broken query. `shop.db` is only ever opened read only. |
| `tests/test_capstone_agent.py` | The agent, tested from its rules only. No refund when the rules do not allow one (2002 "changed my mind", pending 1001 "arrived broken"). A request about one order does not touch other orders. A refund is the full amount as a number. |

### Expected failures (known defects)

Every known defect is marked `xfail(strict=True)` with a reason that says what is wrong and how it was found. No assertion was weakened and no test was deleted.

| Test | Defect |
|---|---|
| `test_capstone_db.py::test_shop_data_follows_rule[order_total_matches_items]` | Order 57 totals 477.90, but its items add up to 467.90: exactly 10.00 too much. |
| `test_capstone_agent.py::test_refund_is_the_full_amount_as_a_number` | The refund amount is the text "80", not the number 80.0. |
| `test_shop_data.py` (4 tests) | Orders with no customer (1, 24, 48), 2 shared emails, 4 order items with quantity below 1, orders 11 and 36 with no items. |
| `test_agent.py` (9 cases) | Cancel 2002 refunds instead of refusing, a status question cancels 1003, cancel 1002 takes 6 steps, refund amount sent as text. |

In `test_agent.py` and `test_capstone_db.py` only the failing parametrize cases are marked, using `pytest.param(..., marks=...)`, so every other case must still pass.

`strict=True` turns a marked test that starts passing (XPASS) into a failure, which is useful for a known defect because it tells us the defect has been fixed, so we check the fix and remove the mark instead of leaving a test that no longer proves anything.
