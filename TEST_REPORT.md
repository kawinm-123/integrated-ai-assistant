# Task 1: End-to-End Testing & Quality Report


## 1. Scenario Results Table


| # | Category | Prompt / Request | Status | Time (s) | Tools Used |
|---|----------|------------------|--------|----------|------------|
| 1 | Document | What is the remote work policy? | PASS | 2.89s | search_documents |
| 2 | Document | How many annual leave days are allowed? | PASS | 2.66s | search_documents |
| 3 | Document | What are the project dependencies listed in requirements? | PASS | 2.77s | search_documents |
| 4 | Unanswerable | What is the CEO's personal phone number? | PASS | 2.66s | None |
| 5 | Unanswerable | What is the weather forecast for Mars tomorrow? | PASS | 2.56s | None |
| 6 | CRM | Look up customer details for customer ID 2. | PASS | 2.62s | get_customer |
| 7 | CRM | Find the email and tier for customer ID 1. | PASS | 2.79s | get_customer |
| 8 | Order | What is the status of order ORD-101? | PASS | 2.67s | get_order_status |
| 9 | Order | Check order ORD-999. | PASS | 2.77s | get_order_status |
| 10 | Email Draft | Draft email (formal) | PASS | 3.17s | draft_email |


**Summary:** 10/10 scenarios passed (100% pass rate) with an average response time of 2.76s.


---


## 2. Failures Found & Fixes Applied


### Failure 1: TypeError on Order Tool Responses (sequence item 0: expected str instance, dict found)
**Where Found:** Scenarios 8 and 9 during the initial E2E test run.
**Root Cause:** The /chat endpoint returned tool_calls as a list of structured dictionaries ([{"tool": "get_order_status", ...}]), while the test runner attempted to join the list items directly as strings. Additionally, order IDs were hardcoded to ORD-1024 rather than dynamically parsed from the user message.
**Fix Applied:** Added regex-based order ID parsing and structured get_order_status() lookup in main.py (with graceful handling for unknown orders like ORD-999), and updated test_e2e.py to extract the "tool" name from each dictionary entry.


### Failure 2: Missing CRM Tool & Unseeded Knowledge Base (Tools Used: None on Document & CRM Queries)
**Where Found:** Scenarios 1–3 (Document) and Scenarios 6–7 (CRM) during the initial E2E test run.
**Root Cause:** On a fresh server start, UPLOADED_DOCS was empty and no CRM lookup tool (get_customer) was wired into /chat, causing the assistant to answer without grounded tool execution.
**Fix Applied:** Added CRM_DB and the get_customer() lookup tool in main.py, pre-loaded company_policy.txt into UPLOADED_DOCS, and tightened the system prompt so unanswerable queries (Scenarios 4 & 5) safely return a fallback response without hallucinating.


---


## 3. Unit Testing & Secrets Hygiene Verification


**Mocked Unit Tests (test_tools_mock.py):** Executed 4 isolated unit tests using unittest.mock.patch covering valid lookups and missing-record error handling for both get_customer and get_order_status. Result: **4/4 passed (OK in 0.002s)**.
**Secrets Hygiene Audit:**
  * Confirmed GROQ_API_KEY is loaded exclusively via os.getenv() using python-dotenv.
  * Verified .env is listed in .gitignore and excluded from Git tracking.
  * Audited main.py, index.html, and test scripts to confirm zero hardcoded API keys or credentials exist in the codebase.