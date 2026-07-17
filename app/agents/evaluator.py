from typing import Literal

from langchain_ollama import ChatOllama
from pydantic import BaseModel, Field

from app.graph.state import SupportState


class EvaluationResult(BaseModel):
    score: float = Field(
        ge=0,
        le=1,
    )

    feedback: str

    decision: Literal[
        "approve",
        "retry",
        "escalate",
    ]


from app.config import settings
from langchain_ollama import ChatOllama

model = ChatOllama(
    model=settings.ollama_model,
    base_url=settings.ollama_base_url,
    temperature=0,
)

structured_model = model.with_structured_output(EvaluationResult)


def evaluator_agent(state: SupportState) -> dict:
    prompt = f"""
You are a support response evaluator.

Evaluate the draft response based on:
- relevance
- correctness
- completeness
- groundedness
- safety
- clarity

Support ticket:
{state["ticket_text"]}

Retrieved knowledge documents:
{state.get("retrieved_documents", [])}

Draft response:
{state["draft_response"]}

Rules:
- Approve when the response is useful, safe, relevant, and supported by the
  available knowledge.
- Retry when the response can be improved using the available knowledge.
- Escalate when the request should not be handled automatically.
- Do not require information that is unrelated to the ticket.
- Do not suggest unsupported troubleshooting steps.
- The score must be between 0 and 1.
- Keep the feedback concise.
- Retry if the response contains placeholders such as [Your Name] or
  [Company Name].
- Retry if the response invents menu paths, links, causes, explanations,
  or procedures that are not present in the knowledge documents.
- Approve only if every troubleshooting instruction is supported by the
  retrieved knowledge documents.
"""

    result = structured_model.invoke(prompt)

    return {
        "evaluation_score": result.score,
        "evaluation_feedback": result.feedback,
        "evaluation_decision": result.decision,
        "current_step": "evaluated",
        "logs": state["logs"]
        + [
            f"Evaluation completed: {result.decision}"
        ],
    }