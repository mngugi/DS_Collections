import requests

url = "http://127.0.0.1:8000/predict"

headers = {
    "X-API-Key": "local-lab-key-2026"
}

test_values = [1, 4, 6, 8, 9, 10, 11, 12]

for hours in test_values:
    response = requests.post(
        url,
        headers=headers,
        json={"hours": hours}
    )

    print(
        f"Hours: {hours:2} | "
        f"Status: {response.status_code} | "
        f"Response: {response.json()}"
    )
