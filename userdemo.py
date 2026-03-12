# demo_alert_test.py
import requests
import time

# FastAPI ka endpoint (update karo agar alag port/path ho)
API_URL = "http://127.0.0.1:8000/query"

# Test query jo repeat hogi
TEST_QUERY = "What are the symptoms of dengue?"

# Kitni baar bhejna hai
REPEAT_COUNT = 5

print(f"Sending query '{TEST_QUERY}' {REPEAT_COUNT} times...")

for i in range(REPEAT_COUNT):
    try:
        response = requests.post(API_URL, json={"query": TEST_QUERY})
        print(f"[{i+1}] Sent. Status: {response.status_code}")
    except Exception as e:
        print(f"Error at {i+1}: {e}")
    time.sleep(1)  # thoda delay taki logs sahi append ho

print("\n Done! Ab Streamlit dashboard pe jao aur 'Alert Queries (Repeated)' section check karo.")
