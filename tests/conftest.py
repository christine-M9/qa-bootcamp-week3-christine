import pytest
import requests

BASE_URL = "https://api.practicesoftwaretesting.com"


@pytest.fixture
def cart():
    # Setup: create a new empty cart
    response = requests.post(f"{BASE_URL}/carts", timeout=10)
    assert response.status_code == 201
    cart_id = response.json()["id"]

    # Give the test the cart id
    yield cart_id

    # Cleanup: runs after the test, even if the test failed
    requests.delete(f"{BASE_URL}/carts/{cart_id}", timeout=10)
