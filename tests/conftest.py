import sqlite3
from pathlib import Path

import pytest
import requests

BASE_URL = "https://api.practicesoftwaretesting.com"
DB_PATH = Path(__file__).parent.parent / "data" / "shop.db"


@pytest.fixture
def db():
    # Setup: open shop.db read only (mode=ro), so a test can never change the data
    connection = sqlite3.connect(f"file:{DB_PATH.as_posix()}?mode=ro", uri=True)

    # Give the test the connection
    yield connection

    # Cleanup: close the connection, even if the test failed
    connection.close()


@pytest.fixture
def cart():
    # Setup: create a new empty cart
    response = requests.post(f"{BASE_URL}/carts", timeout=10)
    assert response.status_code == 201
    cart_id = response.json()["id"]

    # Give the test the cart id
    yield cart_id

    # Cleanup: runs after the test, even if the test failed
    r = requests.delete(f"{BASE_URL}/carts/{cart_id}", timeout=10)
    # Warn instead of failing, so a silent teardown failure does not leave carts behind unnoticed
    if r.status_code not in (200, 204, 404):
        print(f"WARNING: cart {cart_id} not deleted ({r.status_code})")
