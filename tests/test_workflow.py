"""Exercise the API and compiled graph without requiring a running Ollama server."""

import pytest
from fastapi.testclient import TestClient

from app.api import routes
from app.api.main import app
from app.graph import workflow


@pytest.mark.parametrize(
    "human, found, decisions, reason",
    [
        (True, False, [], "triage marked"),
        (False, False, [], "no sufficiently relevant"),
        (False, True, ["escalate"], "evaluator agent"),
        (False, True, ["retry", "retry", "retry"], "maximum number"),
        (False, True, ["approve"], None),
        (False, True, ["retry", "approve"], None),
    ],
)
def test_ticket_routing(monkeypatch, human, found, decisions, reason):
    calls = []

    def triage(state):
        calls.append("triage")
        return {"requires_human": human}

    def retrieve(state):
        calls.append("retrieve")
        return {"retrieval_success": found}

    def resolve(state):
        calls.append("resolve")
        return {"draft_response": f"Attempt {state['retry_count'] + 1}"}

    def evaluate(state):
        calls.append("evaluate")
        return {
            "evaluation_decision": decisions[state["retry_count"]],
            "current_step": "evaluated",
        }

    monkeypatch.setattr(workflow, "triage_agent", triage)
    monkeypatch.setattr(workflow, "retrieval_agent", retrieve)
    monkeypatch.setattr(workflow, "resolution_agent", resolve)
    monkeypatch.setattr(workflow, "evaluator_agent", evaluate)
    monkeypatch.setattr(routes, "workflow", workflow.build_workflow())

    with TestClient(app) as client:
        response = client.post(
            "/api/v1/tickets",
            json={"ticket_id": "test-1", "ticket_text": "My export failed."},
        )

    assert response.status_code == 200
    result = response.json()
    expected = ["triage"] if human else ["triage", "retrieve"]
    assert calls == expected + ["resolve", "evaluate"] * len(decisions)
    assert result["retry_count"] == max(0, len(decisions) - 1)
    for count in range(1, result["retry_count"] + 1):
        assert f"Retry attempt {count} started" in result["logs"]

    if reason:
        assert result["current_step"] == "escalated"
        assert reason in result["logs"][-1]
        assert result["requires_human"] is True
    else:
        assert result["current_step"] == "evaluated"
        assert result["evaluation_decision"] == "approve"
        assert result["draft_response"] == f"Attempt {len(decisions)}"
        assert result["requires_human"] is False
