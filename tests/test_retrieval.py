from app.rag.retriever import retrieval_agent


def test_retrieval_finds_export_document():
    state = {
        "ticket_id": "retrieval-test-001",
        "ticket_text": (
            "My application crashes when I export a file."
        ),
        "category": "technical",
        "logs": [],
    }

    result = retrieval_agent(state)

    assert result["retrieval_success"] is True
    assert result["retrieval_score"] > 0.7
    assert len(result["retrieved_documents"]) >= 1

    first_document = result["retrieved_documents"][0]

    assert first_document["source"] == "export_errors.md"
    assert "export" in first_document["content"].lower()


def test_retrieval_rejects_unrelated_ticket():
    state = {
        "ticket_id": "retrieval-test-002",
        "ticket_text": (
            "The office coffee machine makes a strange noise."
        ),
        "category": "other",
        "logs": [],
    }

    result = retrieval_agent(state)

    assert result["retrieval_success"] is False
    assert result["retrieved_documents"] == []