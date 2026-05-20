"""
main.py
-------
FastAPI application factory for the Binance Futures Testnet Trading Bot.

This module:
- Creates the FastAPI app instance with full metadata
- Registers all routers
- Adds global exception handlers for validation errors and unexpected exceptions
- Configures Swagger / ReDoc documentation
- Runs startup/shutdown lifecycle events
"""

import logging
from contextlib import asynccontextmanager
from typing import AsyncGenerator

from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.config import APP_DESCRIPTION, APP_TITLE, APP_VERSION, LOG_LEVEL
from app.routes.orders import router as orders_router
from app.utils.logger import get_logger, setup_logger

# Bootstrap the root application logger
setup_logger(name="trading_bot", level=LOG_LEVEL)
logger = get_logger(__name__)


# ─────────────────────────────────────────────
# Lifespan (startup / shutdown)
# ─────────────────────────────────────────────

@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """
    Application lifespan handler.

    On startup:
    - Log that the server is starting
    - Eagerly initialise the Binance client so first-request latency is avoided
    - Validate configuration (API keys present)

    On shutdown:
    - Log that the server is stopping
    """
    # ── Startup ─────────────────────────────────────────────────────────
    logger.info("=" * 60)
    logger.info("  %s v%s  –  STARTING UP", APP_TITLE, APP_VERSION)
    logger.info("=" * 60)

    try:
        # Eagerly create the Binance client singleton to catch config errors early
        from app.client.binance_client import get_binance_client
        get_binance_client()
        logger.info("Binance Futures Testnet client initialised successfully.")
    except Exception as exc:
        # Log the error but do not crash the server — routes will return errors
        logger.warning(
            "Could not pre-initialise Binance client: %s. "
            "Ensure BINANCE_API_KEY and BINANCE_API_SECRET are set in .env.",
            exc,
        )

    yield  # Server is running — handle requests

    # ── Shutdown ─────────────────────────────────────────────────────────
    logger.info("=" * 60)
    logger.info("  %s  –  SHUTTING DOWN", APP_TITLE)
    logger.info("=" * 60)


# ─────────────────────────────────────────────
# App factory
# ─────────────────────────────────────────────

def create_app() -> FastAPI:
    """
    Create and configure the FastAPI application.

    Returns:
        Configured FastAPI application instance.
    """
    application = FastAPI(
        title=APP_TITLE,
        version=APP_VERSION,
        description=APP_DESCRIPTION,
        lifespan=lifespan,
        docs_url="/docs",
        redoc_url="/redoc",
        openapi_url="/openapi.json",
        contact={
            "name": "Trading Bot API",
            "url": "https://testnet.binancefuture.com",
        },
        license_info={
            "name": "MIT",
        },
    )

    # ── CORS Middleware ──────────────────────────────────────────────────
    # Allow all origins for development. Restrict in production.
    application.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # ── Global Exception Handlers ────────────────────────────────────────

    @application.exception_handler(RequestValidationError)
    async def validation_exception_handler(
        request: Request, exc: RequestValidationError
    ) -> JSONResponse:
        """
        Handle Pydantic validation errors (422 Unprocessable Entity).
        Returns a clean, structured error message instead of FastAPI's default.
        """
        errors = exc.errors()
        # Build a human-readable summary of all validation failures
        messages = []
        for error in errors:
            field = " → ".join(str(loc) for loc in error.get("loc", []))
            msg = error.get("msg", "Validation error")
            messages.append(f"Field '{field}': {msg}")

        readable_message = "; ".join(messages) if messages else "Request validation failed."
        logger.warning("Request validation error on %s: %s", request.url.path, readable_message)

        return JSONResponse(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            content={
                "success": False,
                "message": readable_message,
                "error_code": 422,
            },
        )

    @application.exception_handler(Exception)
    async def global_exception_handler(
        request: Request, exc: Exception
    ) -> JSONResponse:
        """
        Catch-all handler for any unhandled exceptions.
        Prevents stack traces from leaking to the client.
        """
        logger.exception(
            "Unhandled exception on %s %s: %s",
            request.method, request.url.path, exc,
        )
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={
                "success": False,
                "message": "An internal server error occurred. Please check the server logs.",
                "error_code": 500,
            },
        )

    # ── Routers ──────────────────────────────────────────────────────────
    application.include_router(orders_router, prefix="")

    return application


# ─────────────────────────────────────────────
# App instance (used by uvicorn)
# ─────────────────────────────────────────────
app: FastAPI = create_app()
