from typing import TypedDict


class SupportState(TypedDict):
    ticket_id: str
    ticket_text: str

    category: str
    priority: str
    sentiment: str
    requires_human: bool
    triage_confidence: float

    retrieved_documents: list[dict]
    retrieval_success: bool
    retrieval_score: float

    draft_response: str

    evaluation_score: float
    evaluation_feedback: str
    evaluation_decision: str

    retry_count: int
    current_step: str
    logs: list[str]