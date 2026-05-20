"""
orders.py
---------
FastAPI router for all order-related API endpoints.

Endpoints:
    GET  /health          – Liveness probe
    POST /orders/market   – Place a MARKET order
    POST /orders/limit    – Place a LIMIT order

Each endpoint:
- Accepts a validated Pydantic request body
- Delegates business logic to the trading_service layer
- Returns a structured JSON response
- Maps custom exceptions to HTTP error responses
"""

import asyncio
from typing import Any, Dict

from fastapi import APIRouter, HTTPException, Request, status
from fastapi.responses import JSONResponse

from app.core.exceptions import (
    BinanceClientException,
    BinanceServerException,
    MissingAPIKeyException,
    NetworkException,
    OrderPlacementException,
    TradingBotException,
)
from app.schemas.order_schema import (
    ErrorResponse,
    HealthResponse,
    LimitOrderRequest,
    MarketOrderRequest,
    OrderResponse,
)
from app.services.trading_service import place_limit_order, place_market_order
from app.utils.logger import get_logger

logger = get_logger(__name__)

router = APIRouter()


# ─────────────────────────────────────────────
# Helper: exception → HTTP response
# ─────────────────────────────────────────────

def _exception_to_http(exc: TradingBotException) -> JSONResponse:
    """
    Convert a TradingBotException into a JSONResponse with the correct
    HTTP status code and a standardised error body.

    Args:
        exc: Any TradingBotException subclass.

    Returns:
        JSONResponse with the error body and appropriate status code.
    """
    logger.error("Request failed: [%s] %s", exc.__class__.__name__, exc.message)
    return JSONResponse(
        status_code=exc.status_code,
        content=ErrorResponse(
            success=False,
            message=exc.message,
            error_code=exc.status_code,
        ).model_dump(),
    )


# ─────────────────────────────────────────────
# Health Check
# ─────────────────────────────────────────────

@router.get(
    "/health",
    response_model=HealthResponse,
    summary="Health Check",
    description="Returns the running status of the Trading Bot API server.",
    tags=["Health"],
)
async def health_check() -> HealthResponse:
    """
    Liveness probe endpoint.

    Returns:
        JSON: {"status": "running"}
    """
    logger.debug("Health check requested.")
    return HealthResponse(status="running")


# ─────────────────────────────────────────────
# POST /orders/market
# ─────────────────────────────────────────────

@router.post(
    "/orders/market",
    response_model=OrderResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Place a Market Order",
    description=(
        "Place a MARKET order on Binance Futures Testnet. "
        "Market orders are executed immediately at the best available price. "
        "Provide symbol, side (BUY/SELL), and quantity."
    ),
    tags=["Orders"],
    responses={
        201: {"description": "Order placed successfully", "model": OrderResponse},
        400: {"description": "Validation or Binance API error", "model": ErrorResponse},
        500: {"description": "Server or configuration error", "model": ErrorResponse},
        503: {"description": "Network/connectivity error", "model": ErrorResponse},
    },
)
async def create_market_order(
    payload: MarketOrderRequest,
) -> JSONResponse:
    """
    Place a Binance Futures MARKET order.

    **Request Body:**
    ```json
    {
        "symbol": "BTCUSDT",
        "side": "BUY",
        "quantity": 0.001
    }
    ```

    **Success Response (201):**
    ```json
    {
        "success": true,
        "message": "Order placed successfully",
        "data": {
            "orderId": 123456789,
            "symbol": "BTCUSDT",
            "side": "BUY",
            "type": "MARKET",
            "status": "FILLED",
            "executedQty": "0.001",
            "avgPrice": "65000.00",
            "origQty": "0.001"
        }
    }
    ```
    """
    logger.info(
        "POST /orders/market → symbol=%s | side=%s | qty=%s",
        payload.symbol, payload.side, payload.quantity,
    )

    try:
        # Run synchronous service call in a thread pool to keep FastAPI non-blocking
        loop = asyncio.get_event_loop()
        result: Dict[str, Any] = await loop.run_in_executor(
            None,
            lambda: place_market_order(
                symbol=payload.symbol,
                side=payload.side,
                quantity=payload.quantity,
            ),
        )
        return JSONResponse(status_code=status.HTTP_201_CREATED, content=result)

    except TradingBotException as exc:
        return _exception_to_http(exc)

    except Exception as exc:
        logger.exception("Unhandled exception in POST /orders/market: %s", exc)
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=ErrorResponse(
                success=False,
                message=f"An unexpected error occurred: {str(exc)}",
                error_code=500,
            ).model_dump(),
        )


# ─────────────────────────────────────────────
# POST /orders/limit
# ─────────────────────────────────────────────

@router.post(
    "/orders/limit",
    response_model=OrderResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Place a Limit Order",
    description=(
        "Place a LIMIT order on Binance Futures Testnet. "
        "Limit orders are executed only when the market reaches the specified price. "
        "Provide symbol, side (BUY/SELL), quantity, and price. "
        "Orders use GTC (Good Till Cancelled) time-in-force by default."
    ),
    tags=["Orders"],
    responses={
        201: {"description": "Order placed successfully", "model": OrderResponse},
        400: {"description": "Validation or Binance API error", "model": ErrorResponse},
        500: {"description": "Server or configuration error", "model": ErrorResponse},
        503: {"description": "Network/connectivity error", "model": ErrorResponse},
    },
)
async def create_limit_order(
    payload: LimitOrderRequest,
) -> JSONResponse:
    """
    Place a Binance Futures LIMIT order.

    **Request Body:**
    ```json
    {
        "symbol": "BTCUSDT",
        "side": "SELL",
        "quantity": 0.001,
        "price": 120000.0
    }
    ```

    **Success Response (201):**
    ```json
    {
        "success": true,
        "message": "Order placed successfully",
        "data": {
            "orderId": 987654321,
            "symbol": "BTCUSDT",
            "side": "SELL",
            "type": "LIMIT",
            "status": "NEW",
            "executedQty": "0",
            "avgPrice": "0",
            "origQty": "0.001",
            "price": "120000.00",
            "timeInForce": "GTC"
        }
    }
    ```
    """
    logger.info(
        "POST /orders/limit → symbol=%s | side=%s | qty=%s | price=%s",
        payload.symbol, payload.side, payload.quantity, payload.price,
    )

    try:
        # Run synchronous service call in a thread pool to keep FastAPI non-blocking
        loop = asyncio.get_event_loop()
        result: Dict[str, Any] = await loop.run_in_executor(
            None,
            lambda: place_limit_order(
                symbol=payload.symbol,
                side=payload.side,
                quantity=payload.quantity,
                price=payload.price,
            ),
        )
        return JSONResponse(status_code=status.HTTP_201_CREATED, content=result)

    except TradingBotException as exc:
        return _exception_to_http(exc)

    except Exception as exc:
        logger.exception("Unhandled exception in POST /orders/limit: %s", exc)
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=ErrorResponse(
                success=False,
                message=f"An unexpected error occurred: {str(exc)}",
                error_code=500,
            ).model_dump(),
        )
