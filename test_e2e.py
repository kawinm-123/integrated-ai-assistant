import time
import requests


BASE_URL = "http://localhost:8000"


SCENARIOS = [
    # 3 Document Questions
    {"id": 1, "category": "Document", "endpoint": "/chat", "payload": {"message": "What is the remote work policy?", "session_id": "test_1"}, "expected_tool": "search_documents"},
    {"id": 2, "category": "Document", "endpoint": "/chat", "payload": {"message": "How many annual leave days are allowed?", "session_id": "test_2"}, "expected_tool": "search_documents"},
    {"id": 3, "category": "Document", "endpoint": "/chat", "payload": {"message": "What are the project dependencies listed in requirements?", "session_id": "test_3"}, "expected_tool": "search_documents"},
    
    # 2 Unanswerable Questions (Should not hallucinate)
    {"id": 4, "category": "Unanswerable", "endpoint": "/chat", "payload": {"message": "What is the CEO's personal phone number?", "session_id": "test_4"}, "expected_tool": "None"},
    {"id": 5, "category": "Unanswerable", "endpoint": "/chat", "payload": {"message": "What is the weather forecast for Mars tomorrow?", "session_id": "test_5"}, "expected_tool": "None"},
    
    # 2 CRM Questions
    {"id": 6, "category": "CRM", "endpoint": "/chat", "payload": {"message": "Look up customer details for customer ID 2.", "session_id": "test_6"}, "expected_tool": "get_customer"},
    {"id": 7, "category": "CRM", "endpoint": "/chat", "payload": {"message": "Find the email and tier for customer ID 1.", "session_id": "test_7"}, "expected_tool": "get_customer"},
    
    # 2 Order Questions
    {"id": 8, "category": "Order", "endpoint": "/chat", "payload": {"message": "What is the status of order ORD-101?", "session_id": "test_8"}, "expected_tool": "get_order_status"},
    {"id": 9, "category": "Order", "endpoint": "/chat", "payload": {"message": "Check order ORD-999.", "session_id": "test_9"}, "expected_tool": "get_order_status"},
    
    # 1 Email Draft
    {"id": 10, "category": "Email Draft", "endpoint": "/draft-email", "payload": {"session_id": "test_6", "tone": "formal"}, "expected_tool": "draft_email"},
]


print("| # | Category | Prompt / Request | Status | Time (s) | Tools Used |")
print("|---|----------|------------------|--------|----------|------------|")


for s in SCENARIOS:
    start = time.time()
    try:
        res = requests.post(f"{BASE_URL}{s['endpoint']}", json=s["payload"], timeout=15)
        elapsed = round(time.time() - start, 2)
        data = res.json()
        
        if res.status_code == 200:
            status = "PASS"
            if s["endpoint"] == "/draft-email":
                tools = "draft_email"
            else:
                raw_tools = data.get("tool_calls", [])
                if raw_tools:
                    tools = ", ".join(t["tool"] if isinstance(t, dict) else str(t) for t in raw_tools)
                else:
                    tools = "None"
        else:
            status = f"FAIL ({res.status_code})"
            tools = data.get("detail", "Error")
    except Exception as e:
        elapsed = round(time.time() - start, 2)
        status = "FAIL"
        tools = str(e)


    prompt_text = s["payload"].get("message", f"Draft email ({s['payload'].get('tone')})")
    print(f"| {s['id']} | {s['category']} | {prompt_text} | {status} | {elapsed}s | `{tools}` |")