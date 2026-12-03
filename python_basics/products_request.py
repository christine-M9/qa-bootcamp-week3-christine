import requests

# Send a GET to the products endpoint. timeout=10 means give up after 10 seconds.
response = requests.get("https://api.practicesoftwaretesting.com/products", timeout=10)

print("Status code:", response.status_code)

# .json() turns the response body into a Python dictionary
body = response.json()
print("Total:", body["total"])
