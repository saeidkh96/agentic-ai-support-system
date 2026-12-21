from app.graph.state import SupportState


def escalation_agent(
    state: SupportState,
) -> dict:
    reason = (
        "Human review required."
    )

    if state.get(
        "requires_human",
        False,
    ):
        reason = (
            "Escalated because triage marked "
            "the ticket as requiring human review."
        )

    elif not state.get(
        "retrieval_success",
        True,
    ):
        reason = (
            "Escalated because no sufficiently "
            "relevant knowledge document was found."
        )

    elif state.get(
        "evaluation_decision",
        "",
    ) == "escalate":
        reason = (
            "Escalated by the evaluator agent."
        )

    elif (
        state.get(
            "evaluation_decision",
            "",
        )
        == "retry"
        and state.get(
            "retry_count",
            0,
        )
        >= 2
    ):
        reason = (
            "Escalated because the maximum "
            "number of response retries was reached."
        )

    return {
        "current_step": "escalated",
        "requires_human": True,
        "logs": state.get("logs", [])
        + [
            reason,
        ],
    }
