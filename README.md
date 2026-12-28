# Integrated Customer Support AI Assistant


## 1. Purpose
An end-to-end AI customer support assistant built with **FastAPI** and **Groq/OpenAI-compatible LLMs**. It retrieves answers from uploaded policy documents, executes CRM and order status tool calls, enforces safe refusals on unanswerable queries, and drafts structured follow-up emails.


---


## 2. Architecture Diagram


```mermaid
flowchart LR
    UI["Web UI<br/>(index.html)"] -->|HTTP JSON / Multipart| API["FastAPI Backend<br/>(main.py)"]
    
    subgraph Backend Services & Data Stores
        API --> VS[("Vector Store /<br/>Document Store")]
        API --> CRM["CRM Tool<br/>(get_customer)"]
        API --> ORD["Order Tool<br/>(get_order_status)"]
        ORD --> PG[("PostgreSQL /<br/>Orders DB")]
    end


    API -->|Chat & Email Prompts| LLM["Groq / OpenAI LLM API"]
    LLM -->|Grounded Response / JSON| API
```


---


## 3. Setup Steps


1. **Clone the repository and navigate to the project folder:**
   ```powershell
   git clone <your-repo-url>
   cd "day-5 task"
   ```


2. **Install required dependencies:**
   ```powershell
   pip install fastapi uvicorn openai pydantic python-dotenv requests python-multipart
   ```


3. **Create a `.env` file** in the root directory (see Environment Variables below).


---


## 4. Environment Variables


| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `GROQ_API_KEY` | Yes* | — | API key for Groq inference (`gsk_...`) |
| `OPENAI_API_KEY` | Yes* | — | Fallback OpenAI-compatible API key if `GROQ_API_KEY` is not set |
| `OPENAI_BASE_URL` | No | `https://groq.com` | Base endpoint for LLM API requests |
| `MODEL_NAME` | No | `openai/gpt-oss-120b` | LLM model identifier used for chat and email drafting |


*\*Either `GROQ_API_KEY` or `OPENAI_API_KEY` must be configured in `.env`.*


---


## 5. How to Run


1. **Start the FastAPI backend server:**
   ```powershell
   uvicorn main:app --reload
   ```
   API runs at `http://localhost:8000` (Swagger UI at `http://localhost:8000/docs`).


2. **Open the Frontend UI:**
   Serve `index.html` via VS Code Live Server (`http://localhost:5500`).


3. **Run End-to-End & Unit Tests:**
   ```powershell
   py test_e2e.py
   py test_tools_mock.py
   ```
   Detailed test results and bug fixes are documented in [`TEST_REPORT.md`](./TEST_REPORT.md).


---


## 6. Example Questions


* **Document Q&A:** *"What is the remote work policy?"*
* **CRM Tool Call:** *"Look up customer details for customer ID 2."*
* **Order Tool Call:** *"What is the status of order ORD-101?"*
* **Refusal / Unanswerable:** *"What is the CEO's personal phone number?"*
* **Email Draft:** Click **Draft Email** in the UI (or `POST /draft-email`) to generate a formal/friendly JSON email draft.