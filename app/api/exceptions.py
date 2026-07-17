import logging
from datetime import datetime, timezone

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException


logger = logging.getLogger(__name__)


def register_exception_handlers(
    app: FastAPI,
) -> None:
    @app.exception_handler(
        StarletteHTTPException,
    )
    async def http_exception_handler(
        request: Request,
        exc: StarletteHTTPException,
    ) -> JSONResponse:
        logger.warning(
            "HTTP error | method=%s | path=%s | status=%s | detail=%s",
            request.method,
            request.url.path,
            exc.status_code,
            exc.detail,
        )

        return JSONResponse(
            status_code=exc.status_code,
            content={
                "success": False,
                "error": {
                    "type": "http_error",
                    "message": str(exc.detail),
                },
                "timestamp": datetime.now(
                    timezone.utc,
                ).isoformat(),
                "path": request.url.path,
            },
        )

    @app.exception_handler(
        RequestValidationError,
    )
    async def validation_exception_handler(
        request: Request,
        exc: RequestValidationError,
    ) -> JSONResponse:
        logger.warning(
            "Validation error | method=%s | path=%s | errors=%s",
            request.method,
            request.url.path,
            exc.errors(),
        )

        return JSONResponse(
            status_code=422,
            content={
                "success": False,
                "error": {
                    "type": "validation_error",
                    "message": (
                        "The request contains invalid data."
                    ),
                    "details": exc.errors(),
                },
                "timestamp": datetime.now(
                    timezone.utc,
                ).isoformat(),
                "path": request.url.path,
            },
        )

    @app.exception_handler(Exception)
    async def unexpected_exception_handler(
        request: Request,
        exc: Exception,
    ) -> JSONResponse:
        logger.exception(
            "Unexpected server error | method=%s | path=%s",
            request.method,
            request.url.path,
        )

        return JSONResponse(
            status_code=500,
            content={
                "success": False,
                "error": {
                    "type": "internal_server_error",
                    "message": (
                        "An unexpected error occurred "
                        "while processing the request."
                    ),
                },
                "timestamp": datetime.now(
                    timezone.utc,
                ).isoformat(),
                "path": request.url.path,
            },
        )