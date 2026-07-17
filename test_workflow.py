from app.graph.workflow import build_workflow


workflow = build_workflow()


def create_initial_state(
    ticket_id: str,
    ticket_text: str,
) -> dict:
    return {
        "ticket_id": ticket_id,
        "ticket_text": ticket_text,

        "category": "",
        "priority": "",
        "sentiment": "",
        "requires_human": False,
        "triage_confidence": 0.0,

        "retrieved_documents": [],
        "retrieval_success": False,
        "retrieval_score": 0.0,

        "draft_response": "",

        "evaluation_score": 0.0,
        "evaluation_feedback": "",
        "evaluation_decision": "",

        "retry_count": 0,
        "current_step": "new",
        "logs": [],
    }


print("\n--- Test 1: Known issue ---")

known_issue_state = create_initial_state(
    ticket_id="ticket-002",
    ticket_text=(
        "My application crashes when "
        "I click the export button"
    ),
)

known_issue_result = workflow.invoke(
    known_issue_state,
)

print(known_issue_result)


print("\n--- Test 2: Unknown issue ---")

unknown_issue_state = create_initial_state(
    ticket_id="ticket-003",
    ticket_text=(
        "My account was charged twice "
        "for the same payment"
    ),
)

unknown_issue_result = workflow.invoke(
    unknown_issue_state,
)

print(unknown_issue_result)