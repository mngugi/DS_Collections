"""Run only against your own local lab."""
import os
import time
import requests

BASE_URL = os.getenv("LAB_URL", "http://127.0.0.1:8000")
API_KEY = os.getenv("API_KEY", "replace-this-with-a-long-random-secret")
URL = f"{BASE_URL}/predict"


def show(label, response):
    print(f"\n{label}")
    print("HTTP:", response.status_code)
    print("Response:", response.text[:300])


# 1. Normal authenticated request
r = requests.post(URL, headers={"X-API-Key": API_KEY}, json={"hours": 6}, timeout=5)
show("1. Normal request", r)

# 2. Authentication bypass attempt: deliberately omit the key
r = requests.post(URL, json={"hours": 6}, timeout=5)
show("2. Missing API key", r)

# 3. Boundary / extreme input tests
for value in [-500, 1_000_000, 13]:
    r = requests.post(
        URL, headers={"X-API-Key": API_KEY}, json={"hours": value}, timeout=5
    )
    show(f"3. Out-of-range input: {value}", r)

# 4. Wrong type and unexpected field
for payload in (
    {"hours": "six"},
    {"hours": 6, "admin": True},
    {"hours": None},
):
    r = requests.post(URL, headers={"X-API-Key": API_KEY}, json=payload, timeout=5)
    show(f"4. Invalid payload: {payload}", r)

# 5. Rate-limit test. The default limit is 10 requests per 60 seconds.
print("\n5. Rate-limit test")
for i in range(12):
    r = requests.post(
        URL, headers={"X-API-Key": API_KEY}, json={"hours": 5}, timeout=5
    )
    print(f"Request {i + 1}: HTTP {r.status_code}")
    if r.status_code == 429:
        break
    time.sleep(0.05)
