import json
import requests


BASE_URL = "http://localhost:8000/draft-email"


test_cases = [
    {"session_id": "session_1", "tone": "formal"},
    {"session_id": "session_2", "tone": "friendly"},
]


for idx, payload in enumerate(test_cases, start=1):
    res = requests.post(BASE_URL, json=payload)
    print(f"--- Test {idx} ({payload['session_id']} | tone={payload['tone']}) ---")
    print("Status:", res.status_code)
    print(json.dumps(res.json(), indent=2))
    print()