from typing import Literal

from langchain_ollama import ChatOllama
from pydantic import BaseModel, Field

from app.graph.state import SupportState


class TriageResult(BaseModel):
    category: Literal[
        "technical",
        "billing",
        "account",
        "security",
        "general",
    ]

    priority: Literal[
        "low",
        "medium",
        "high",
        "critical",
    ]

    sentiment: Literal[
        "positive",
        "neutral",
        "confused",
        "frustrated",
        "angry",
    ]

    requires_human: bool

    confidence: float = Field(
        ge=0,
        le=1,
    )


from app.config import settings
from langchain_ollama import ChatOllama

model = ChatOllama(
    model=settings.ollama_model,
    base_url=settings.ollama_base_url,
    temperature=0,
)

structured_model = model.with_structured_output(TriageResult)


def triage_agent(state: SupportState) -> dict:
    ticket_text = state["ticket_text"]

    prompt = f"""
You are a customer support ticket triage agent.

Analyze the following support ticket and classify it.

Categories:
- technical: software errors, crashes, installation, performance
- billing: payments, invoices, refunds
- account: login, password, profile access
- security: hacking, data breach, suspicious activity
- general: questions that do not fit another category

Priority rules:
- low: general question or minor inconvenience
- medium: normal technical problem with a workaround
- high: major feature is unavailable or work is blocked
- critical: security incident, data loss, or complete service outage

Human escalation rules:
Set requires_human=true ONLY when:
- the customer requests a refund or payment change
- there is a security, privacy, or legal issue
- account ownership must be verified or changed
- there is possible data loss
- the request is dangerous or cannot be understood

Set requires_human=false for:
- normal software bugs
- application crashes
- installation problems
- performance problems
- troubleshooting requests
- feature questions

A technical ticket should normally be handled automatically,
even when its priority is high.

Ticket:
{ticket_text}
"""

    result = structured_model.invoke(prompt)

    return {
    "category": result.category,
    "priority": result.priority,
    "sentiment": result.sentiment,
    "requires_human": result.requires_human,
    "triage_confidence": result.confidence,
    "current_step": "triaged",
    "logs": state["logs"]
    + [
        f"Triage completed with confidence {result.confidence}"
    ],
}