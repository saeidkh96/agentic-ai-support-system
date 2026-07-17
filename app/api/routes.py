import logging

from fastapi import APIRouter, HTTPException, status

from app.api.models import (
    HealthResponse,
    TicketRequest,
    TicketResponse,
)
from app.config import settings
from app.graph.workflow import build_workflow


logger = logging.getLogger(__name__)

router = APIRouter()

workflow = build_workflow()


def create_initial_state(
    request: TicketRequest,
) -> dict:
    return {
        "ticket_id": request.ticket_id,
        "ticket_text": request.ticket_text,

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


@router.get(
    "/health",
    response_model=HealthResponse,
    tags=["System"],
)
def health_check() -> HealthResponse:
    return HealthResponse(
        status="healthy",
        application=settings.app_name,
        version=settings.app_version,
    )


@router.post(
    "/tickets",
    response_model=TicketResponse,
    status_code=status.HTTP_200_OK,
    tags=["Tickets"],
    summary="Process a support ticket",
    description=(
        "Runs a support ticket through triage, "
        "semantic retrieval, response generation, "
        "evaluation, retry and escalation."
    ),
)
def process_ticket(
    request: TicketRequest,
) -> TicketResponse:
    logger.info(
        "Processing ticket | ticket_id=%s",
        request.ticket_id,
    )

    try:
        initial_state = create_initial_state(
            request,
        )

        result = workflow.invoke(
            initial_state,
        )

        logger.info(
            (
                "Ticket processed | ticket_id=%s "
                "| category=%s | step=%s "
                "| decision=%s"
            ),
            request.ticket_id,
            result.get("category", ""),
            result.get("current_step", ""),
            result.get(
                "evaluation_decision",
                "",
            ),
        )

        return TicketResponse(
            ticket_id=result["ticket_id"],
            category=result.get(
                "category",
                "unknown",
            ),
            priority=result.get(
                "priority",
                "unknown",
            ),
            sentiment=result.get(
                "sentiment",
                "unknown",
            ),
            requires_human=result.get(
                "requires_human",
                False,
            ),
            triage_confidence=result.get(
                "triage_confidence",
                0.0,
            ),
            retrieved_documents=result.get(
                "retrieved_documents",
                [],
            ),
            retrieval_success=result.get(
                "retrieval_success",
                False,
            ),
            retrieval_score=result.get(
                "retrieval_score",
                0.0,
            ),
            draft_response=result.get(
                "draft_response",
                "",
            ),
            evaluation_decision=result.get(
                "evaluation_decision",
                "",
            ),
            evaluation_score=result.get(
                "evaluation_score",
                0.0,
            ),
            evaluation_feedback=result.get(
                "evaluation_feedback",
                "",
            ),
            retry_count=result.get(
                "retry_count",
                0,
            ),
            current_step=result.get(
                "current_step",
                "unknown",
            ),
            logs=result.get(
                "logs",
                [],
            ),
        )

    except ConnectionError as exc:
        logger.exception(
            "Connection error while processing ticket %s",
            request.ticket_id,
        )

        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=(
                "The AI service is currently unavailable."
            ),
        ) from exc

    except TimeoutError as exc:
        logger.exception(
            "Timeout while processing ticket %s",
            request.ticket_id,
        )

        raise HTTPException(
            status_code=status.HTTP_504_GATEWAY_TIMEOUT,
            detail=(
                "The AI service took too long to respond."
            ),
        ) from exc

    except Exception:
        logger.exception(
            "Ticket processing failed | ticket_id=%s",
            request.ticket_id,
        )

        raise