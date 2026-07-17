from contextlib import asynccontextmanager
import logging

from fastapi import FastAPI

from app.api.exceptions import (
    register_exception_handlers,
)
from app.api.routes import router
from app.config import settings
from app.logging_config import configure_logging


configure_logging()

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(
    app: FastAPI,
):
    logger.info(
        "%s version %s started",
        settings.app_name,
        settings.app_version,
    )

    yield

    logger.info(
        "%s stopped",
        settings.app_name,
    )


app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    debug=settings.debug,
    description=(
        "Multi-agent customer support API using "
        "LangGraph, Ollama, Sentence Transformers "
        "and Chroma."
    ),
    lifespan=lifespan,
)

register_exception_handlers(app)

app.include_router(
    router,
    prefix=settings.api_prefix,
)