import requests

url = "http://localhost:8000/register_location"

payload = {
    "user_id": "user123",
    "lat": 28.6139,
    "lon": 77.2090
}

# क्योंकि API Form(...) expect करती है → data=payload
response = requests.post(url, data=payload)

print("Status Code:", response.status_code)
try:
    print("Response JSON:", response.json())
except Exception:
    print("Response Text:", response.text)
