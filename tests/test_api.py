import requests

BASE_URL = "https://api.practicesoftwaretesting.com"


def test_get_products_returns_200_and_total():
    response = requests.get(f"{BASE_URL}/products", timeout=10)

    assert response.status_code == 200

    body = response.json()
    # Do not hard-code the count: the catalogue changes.
    assert isinstance(body["total"], int)
    assert body["total"] > 0


def test_first_product_has_name_and_price():
    response = requests.get(f"{BASE_URL}/products", timeout=10)

    assert response.status_code == 200

    body = response.json()
    # Tie the check to the request: one page can never hold more than per_page products.
    assert 0 < len(body["data"]) <= body["per_page"]

    first_product = body["data"][0]
    assert isinstance(first_product["name"], str)
    assert first_product["name"] != ""
    assert isinstance(first_product["price"], (int, float))
    assert first_product["price"] > 0
