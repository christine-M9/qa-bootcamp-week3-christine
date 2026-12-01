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
