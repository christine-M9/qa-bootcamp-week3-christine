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

Four tests in `tests/test_shop_data.py` fail because `shop.db` really breaks the rules. The tests are doing their job.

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
