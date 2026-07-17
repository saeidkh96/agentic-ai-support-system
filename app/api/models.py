from pydantic import BaseModel, ConfigDict, Field


class TicketRequest(BaseModel):
    ticket_id: str = Field(
        ...,
        min_length=1,
        max_length=100,
        description="Unique ticket identifier",
        examples=["ticket-001"],
    )

    ticket_text: str = Field(
        ...,
        min_length=5,
        max_length=5000,
        description="Customer support ticket text",
        examples=[
            "My application crashes when I export a file."
        ],
    )

    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid",
    )


class RetrievedDocumentResponse(BaseModel):
    source: str
    content: str
    chunk_index: int
    distance: float
    similarity_score: float


class TicketResponse(BaseModel):
    ticket_id: str
    category: str
    priority: str
    sentiment: str

    requires_human: bool
    triage_confidence: float

    retrieved_documents: list[
        RetrievedDocumentResponse
    ]

    retrieval_success: bool
    retrieval_score: float

    draft_response: str

    evaluation_decision: str
    evaluation_score: float
    evaluation_feedback: str

    retry_count: int
    current_step: str
    logs: list[str]


class HealthResponse(BaseModel):
    status: str
    application: str
    version: str