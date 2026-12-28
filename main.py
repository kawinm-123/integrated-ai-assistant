import os
import re
from typing import Literal, List, Dict, Any
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, ValidationError
from openai import OpenAI


load_dotenv()


app = FastAPI(title="Integrated AI Assistant")


# Restricted CORS (explicit origins only — never "*" in production)
ALLOWED_ORIGINS = [
    "http://localhost:5500",
    "http://127.0.0.1:5500",
    "http://localhost:3000",
    "http://127.0.0.1:3000",
    "http://localhost:8080",
    "http://127.0.0.1:8080",
]


app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)


api_key = os.getenv("GROQ_API_KEY") or os.getenv("OPENAI_API_KEY")
if not api_key:
    raise RuntimeError("Missing GROQ_API_KEY or OPENAI_API_KEY in .env file")


client = OpenAI(
    api_key=api_key,
    base_url=os.getenv("OPENAI_BASE_URL", "https://api.groq.com/openai/v1"),
)
MODEL_NAME = os.getenv("MODEL_NAME", "openai/gpt-oss-120b")


# In-memory session history, documents, CRM, and orders store
SESSION_HISTORY: Dict[str, List[Dict[str, str]]] = {
    "default_session": [
        {"role": "user", "content": "Hi, I'm Rahul. Can you check order #ORD-1024?"},
        {"role": "assistant", "content": "Hello Rahul! Order #ORD-1024 is packed and scheduled for delivery tomorrow."},
    ]
}


UPLOADED_DOCS: Dict[str, str] = {
    "company_policy.txt": (
        "Remote Work Policy: Employees may work remotely up to 3 days per week with manager approval.\n"
        "Annual Leave Policy: Full-time employees receive 20 days of paid annual leave per year.\n"
        "Project Dependencies (requirements.txt): fastapi, uvicorn, openai, pydantic, python-dotenv, requests."
    )
}


CRM_DB: Dict[str, Dict[str, str]] = {
    "1": {"id": "1", "name": "Aarav Sharma", "email": "aarav@example.com", "tier": "Platinum"},
    "2": {"id": "2", "name": "Priya Patel", "email": "priya@example.com", "tier": "Gold"},
}


ORDERS_DB: Dict[str, Dict[str, str]] = {
    "ORD-101": {"order_id": "ORD-101", "status": "Shipped", "delivery": "In 2 days"},
    "ORD-1024": {"order_id": "ORD-1024", "status": "Packed", "delivery": "Tomorrow"},
}




# --- Tool Functions (also importable for unit tests) ---
def get_customer(customer_id: str) -> Dict[str, str]:
    return CRM_DB.get(str(customer_id), {"error": f"Customer ID {customer_id} not found"})




def get_order_status(order_id: str) -> Dict[str, str]:
    clean_id = order_id.upper().lstrip("#")
    return ORDERS_DB.get(clean_id, {"error": f"Order ID {clean_id} not found"})




# --- Schemas ---
class ChatRequest(BaseModel):
    session_id: str = "default_session"
    message: str




class ChatResponse(BaseModel):
    answer: str
    sources: List[str]
    tool_calls: List[Dict[str, Any]]




class DraftEmailRequest(BaseModel):
    session_id: str = "default_session"
    tone: Literal["formal", "friendly"] = "formal"




class EmailDraft(BaseModel):
    subject: str
    body: str




# --- 1. Upload Document Endpoint ---
@app.post("/documents")
async def upload_document(file: UploadFile = File(...)):
    content_bytes = await file.read()
    text = content_bytes.decode("utf-8", errors="ignore").strip()
    if not text:
        raise HTTPException(status_code=400, detail="Uploaded file is empty.")
    UPLOADED_DOCS[file.filename] = text[:4000]
    return {
        "filename": file.filename,
        "status": "uploaded",
        "characters": len(text),
    }




# --- 2. Chat Endpoint (with Sources + Tool Calls) ---
@app.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest) -> ChatResponse:
    history = SESSION_HISTORY.setdefault(request.session_id, [])
    history.append({"role": "user", "content": request.message})


    sources: List[str] = []
    tool_calls: List[Dict[str, Any]] = []
    tool_context_parts: List[str] = []


    msg_lower = request.message.lower()


    # 1. Document Search Tool
    doc_keywords = ["policy", "remote", "leave", "requirements", "dependencies", "document", "file"]
    if UPLOADED_DOCS and any(word in msg_lower for word in doc_keywords):
        sources.extend(UPLOADED_DOCS.keys())
        docs_text = "\n".join(f"[{name}]: {txt}" for name, txt in UPLOADED_DOCS.items())
        tool_context_parts.append(f"Uploaded Documents:\n{docs_text}")
        tool_calls.append({
            "tool": "search_documents",
            "input": {"query": request.message},
            "output": f"Matched {len(UPLOADED_DOCS)} document(s): {', '.join(UPLOADED_DOCS.keys())}",
        })


    # 2. CRM Lookup Tool
    if "customer" in msg_lower or "crm" in msg_lower:
        match = re.search(r"\b(\d+)\b", request.message)
        cust_id = match.group(1) if match else "1"
        customer_data = get_customer(cust_id)
        sources.append(f"CRM_DB (Customer #{cust_id})")
        tool_context_parts.append(f"CRM Lookup Result: {customer_data}")
        tool_calls.append({
            "tool": "get_customer",
            "input": {"customer_id": cust_id},
            "output": str(customer_data),
        })


    # 3. Order Status Tool
    if "order" in msg_lower or "ord-" in msg_lower:
        match = re.search(r"(ORD-\d+)", request.message, re.IGNORECASE)
        order_id = match.group(1).upper() if match else "ORD-1024"
        order_data = get_order_status(order_id)
        sources.append(f"OrderDB ({order_id})")
        tool_context_parts.append(f"Order Lookup Result: {order_data}")
        tool_calls.append({
            "tool": "get_order_status",
            "input": {"order_id": order_id},
            "output": str(order_data),
        })


    extra_context = ("\n\n" + "\n\n".join(tool_context_parts)) if tool_context_parts else ""


    system_prompt = (
        "You are a helpful customer support AI assistant. "
        "Answer ONLY using the conversation history, tool outputs, and uploaded documents provided below. "
        "If the answer is not found in the provided context (such as personal phone numbers or unrelated trivia), "
        "politely state that you do not have that information and do not guess."
        + extra_context
    )


    try:
        response = client.chat.completions.create(
            model=MODEL_NAME,
            messages=[{"role": "system", "content": system_prompt}, *history],
            temperature=0.3,
        )
        answer = response.choices[0].message.content
        history.append({"role": "assistant", "content": answer})
        return ChatResponse(answer=answer, sources=sources, tool_calls=tool_calls)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))




# --- 3. Draft Email Endpoint ---
@app.post("/draft-email", response_model=EmailDraft)
def draft_email(request: DraftEmailRequest) -> EmailDraft:
    history = SESSION_HISTORY.get(request.session_id)
    if not history:
        raise HTTPException(status_code=404, detail="No conversation history found for this session.")


    formatted_history = "\n".join(
        f"{msg['role'].capitalize()}: {msg['content']}" for msg in history
    )


    system_prompt = (
        "You are an AI assistant that drafts polite summary emails based on a conversation.\n"
        f"Write the email in a {request.tone} tone.\n"
        'Return ONLY valid JSON matching: {"subject": "...", "body": "..."}.\n'
        "Include recipient name (or 'Customer'), key points, and next steps. Never send the email."
    )


    try:
        response = client.chat.completions.create(
            model=MODEL_NAME,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": f"Conversation History:\n{formatted_history}"},
            ],
            response_format={"type": "json_object"},
            temperature=0.3,
        )
        return EmailDraft.model_validate_json(response.choices[0].message.content)
    except ValidationError as e:
        raise HTTPException(status_code=502, detail=f"Invalid JSON from model: {e}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))