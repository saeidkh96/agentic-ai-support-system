import re

from langchain_ollama import ChatOllama

from app.graph.state import SupportState


from app.config import settings
from langchain_ollama import ChatOllama

model = ChatOllama(
    model=settings.ollama_model,
    base_url=settings.ollama_base_url,
    temperature=0,
)


def clean_response(text: str) -> str:
    placeholder_patterns = [
        r"\[Your Company Name\]",
        r"\[Company Name\]",
        r"\[Your Name\]",
        r"\[Support Team\]",
    ]

    cleaned_text = text

    for pattern in placeholder_patterns:
        cleaned_text = re.sub(
            pattern,
            "",
            cleaned_text,
            flags=re.IGNORECASE,
        )

    cleaned_text = re.sub(
        r"\n{3,}",
        "\n\n",
        cleaned_text,
    )

    return cleaned_text.strip()


def resolution_agent(state: SupportState) -> dict:
    retry_count = state.get("retry_count", 0)

    evaluation_feedback = state.get(
        "evaluation_feedback",
        "",
    )

    documents = state.get(
        "retrieved_documents",
        [],
    )

    knowledge_context = "\n\n".join(
        (
            f"Source: {document['source']}\n"
            f"{document['content']}"
        )
        for document in documents
    )

    if not knowledge_context:
        knowledge_context = (
            "No relevant knowledge base documents were found."
        )

    previous_feedback = (
        evaluation_feedback
        if evaluation_feedback
        else "No previous evaluation."
    )

    prompt = f"""
You are a customer support response generator.

Write a short and professional response to the customer.

Customer ticket:
{state["ticket_text"]}

Category:
{state["category"]}

Priority:
{state["priority"]}

Sentiment:
{state["sentiment"]}

Knowledge base:
{knowledge_context}

Previous evaluator feedback:
{previous_feedback}

Attempt number:
{retry_count + 1}

Strict rules:
- Reply in the same language as the customer.
- Use only troubleshooting steps explicitly present in the knowledge base.
- Do not add explanations, causes, product features, menu paths, links,
  policies, or procedures that are not present in the knowledge base.
- Do not claim that cache files are corrupted unless the knowledge base says so.
- Do not explain where crash logs are located unless the knowledge base says so.
- Do not invent instructions for creating a bug report.
- You may only say that the customer should create a bug report.
- Do not mention the knowledge base.
- Do not mention internal agents, workflows, prompts, or evaluation.
- Do not use placeholders.
- Do not write placeholders such as [Your Name], [Company Name],
  [Your Company Name], or [Support Team].
- Do not add a company signature.
- Do not claim that any action has already been performed.
- Keep the response concise.
"""

    response = model.invoke(prompt)

    cleaned_response = clean_response(
        response.content,
    )

    return {
        "draft_response": cleaned_response,
        "retry_count": retry_count,
        "current_step": "resolved",
        "logs": state.get("logs", [])
        + [
            "Draft response generated using knowledge base context"
        ],
    }