import sys

import requests

# Usage: python python_basics/check_cart_deleted.py <cart id>
# A 404 means the fixture cleanup deleted the cart.
cart_id = sys.argv[1]
response = requests.get(f"https://api.practicesoftwaretesting.com/carts/{cart_id}", timeout=10)

print("Cart id:", cart_id)
print("Status code:", response.status_code)
print("Body:", response.text)
