from langgraph.graph import END, START, StateGraph

from app.agents.escalation import escalation_agent
from app.agents.evaluator import evaluator_agent
from app.agents.resolution import resolution_agent
from app.agents.triage import triage_agent
from app.graph.state import SupportState
from app.rag.retriever import retrieval_agent


MAX_RETRIES = 2


def route_after_triage(
    state: SupportState,
) -> str:
    if state.get(
        "requires_human",
        False,
    ):
        return "escalation"

    return "retrieval"


def route_after_retrieval(
    state: SupportState,
) -> str:
    retrieval_success = state.get(
        "retrieval_success",
        False,
    )

    if not retrieval_success:
        return "escalation"

    return "resolution"


def route_after_evaluation(
    state: SupportState,
) -> str:
    decision = state.get(
        "evaluation_decision",
        "",
    )

    retry_count = state.get(
        "retry_count",
        0,
    )

    if decision == "approve":
        return "end"

    if decision == "escalate":
        return "escalation"

    if (
        decision == "retry"
        and retry_count < MAX_RETRIES
    ):
        return "increment_retry"

    return "escalation"


def increment_retry(
    state: SupportState,
) -> dict:
    retry_count = state.get(
        "retry_count",
        0,
    )

    logs = state.get(
        "logs",
        [],
    )

    new_retry_count = retry_count + 1

    return {
        "retry_count": new_retry_count,
        "logs": [
            *logs,
            (
                f"Retry attempt "
                f"{new_retry_count} started"
            ),
        ],
    }


def build_workflow():
    workflow = StateGraph(
        SupportState,
    )

    workflow.add_node(
        "triage",
        triage_agent,
    )

    workflow.add_node(
        "retrieval",
        retrieval_agent,
    )

    workflow.add_node(
        "resolution",
        resolution_agent,
    )

    workflow.add_node(
        "evaluator",
        evaluator_agent,
    )

    workflow.add_node(
        "increment_retry",
        increment_retry,
    )

    workflow.add_node(
        "escalation",
        escalation_agent,
    )

    workflow.add_edge(
        START,
        "triage",
    )

    workflow.add_conditional_edges(
        "triage",
        route_after_triage,
        {
            "retrieval": "retrieval",
            "escalation": "escalation",
        },
    )

    workflow.add_conditional_edges(
        "retrieval",
        route_after_retrieval,
        {
            "resolution": "resolution",
            "escalation": "escalation",
        },
    )

    workflow.add_edge(
        "resolution",
        "evaluator",
    )

    workflow.add_conditional_edges(
        "evaluator",
        route_after_evaluation,
        {
            "end": END,
            "increment_retry": "increment_retry",
            "escalation": "escalation",
        },
    )

    workflow.add_edge(
        "increment_retry",
        "resolution",
    )

    workflow.add_edge(
        "escalation",
        END,
    )

    return workflow.compile()