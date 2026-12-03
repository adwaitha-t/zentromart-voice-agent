"""Chatbot: reuses intents.py and the existing RAG agent (agent.py)."""
from fastapi import APIRouter

from agent import answer_question_with_evidence  # existing RAG agent
from intents import is_order_request, is_ticket_request

from .schemas import ChatRequest

router = APIRouter(prefix="/api/chat", tags=["chat"])


@router.post("")
def chat(body: ChatRequest):
    message = body.message.strip()

    # Same priority as the voice agent: complaints first, then orders, then RAG.
    if is_ticket_request(message):
        return {
            "reply": "I'm sorry you're facing this issue. I can raise a support "
                     "ticket so a human colleague can follow up.",
            "status": "ticket", "action": "open_ticket", "evidence": [],
        }
    if is_order_request(message):
        return {
            "reply": "I can check your order. For your security I'll need to "
                     "verify you first (last 4 digits of your phone, or the "
                     "delivery pincode).",
            "status": "order", "action": "open_orders", "evidence": [],
        }

    result = answer_question_with_evidence(message)
    evidence = [
        {
            "source": e["source"],
            "section_id": e["section_id"],
            "section_title": e["section_title"],
        }
        for e in result["evidence"][:3]
    ]
    if result["status"] == "answered":
        return {"reply": result["answer"], "status": "answered",
                "action": None, "evidence": evidence}

    return {
        "reply": result["answer"] + " Would you like me to raise a support "
                 "ticket so a human colleague can help?",
        "status": "unknown", "action": "open_ticket", "evidence": evidence,
    }
