import requests

url = "http://localhost:8000/trigger_outbreak_alert"

payload = {
    "lat": 28.6139,       # outbreak location (Delhi coords example)
    "lon": 77.2090,
    "disease": "Dengue"
}

# क्योंकि API Form(...) expect करती है → data=payload
response = requests.post(url, data=payload)

print("Status Code:", response.status_code)
try:
    print("Response JSON:", response.json())
except Exception:
    print("Response Text:", response.text)
