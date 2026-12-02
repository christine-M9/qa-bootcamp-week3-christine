import requests

BASE_URL = "https://api.practicesoftwaretesting.com"

# Without this header the API answers a validation error with a 302 redirect
# to its home page, and requests follows it to a 404. Asking for JSON gives the real 422.
HEADERS = {"Accept": "application/json"}


def get_first_product_id():
    # Ids change when the data resets, so read one from /products instead of hard-coding it
    response = requests.get(f"{BASE_URL}/products", timeout=10)
    return response.json()["data"][0]["id"]


def test_adding_a_product_works(cart):
    print(f"Cart id: {cart}")
    product_id = get_first_product_id()

    added = requests.post(
        f"{BASE_URL}/carts/{cart}",
        json={"product_id": product_id, "quantity": 2},
        headers=HEADERS,
        timeout=10,
    )
    assert added.status_code == 200
    assert added.json()["result"] == "item added or updated"

    cart_response = requests.get(f"{BASE_URL}/carts/{cart}", timeout=10)
    assert cart_response.status_code == 200

    items = cart_response.json()["cart_items"]
    assert len(items) == 1
    assert items[0]["product_id"] == product_id
    assert items[0]["quantity"] == 2


def test_missing_quantity_is_rejected(cart):
    print(f"Cart id: {cart}")
    product_id = get_first_product_id()

    response = requests.post(
        f"{BASE_URL}/carts/{cart}",
        json={"product_id": product_id},
        headers=HEADERS,
        timeout=10,
    )
    assert response.status_code == 422
    assert "quantity" in response.json()["message"]
