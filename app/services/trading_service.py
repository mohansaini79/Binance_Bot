"""
trading_service.py
------------------
Business logic layer for the Binance Futures Testnet Trading Bot.

This layer sits between the FastAPI routes (and CLI) and the low-level
Binance client. It is responsible for:

1. Running domain-level validation (via validators.py)
2. Delegating to the Binance client layer for actual API calls
3. Formatting raw Binance responses into the standard response envelope
4. Logging every significant step
5. Propagating custom exceptions upward to be handled by the route layer

All functions are synchronous but wrapped for use with FastAPI's
run_in_executor pattern, making the architecture async-ready.
"""

from typing import Any, Dict, Optional

from app.client.binance_client import (
    place_futures_limit_order,
    place_futures_market_order,
)
from app.core.exceptions import TradingBotException
from app.utils.logger import get_logger
from app.utils.validators import validate_limit_order, validate_market_order

logger = get_logger(__name__)


# ─────────────────────────────────────────────
# Response Formatter
# ─────────────────────────────────────────────

def _format_order_response(raw: Dict[str, Any]) -> Dict[str, Any]:
    """
    Convert a raw Binance API order response into the standard response envelope.

    Standard envelope:
    {
        "success": true,
        "message": "Order placed successfully",
        "data": {
            "orderId":     ...,
            "symbol":      ...,
            "side":        ...,
            "type":        ...,
            "status":      ...,
            "executedQty": ...,
            "avgPrice":    ...,
            "origQty":     ...,
            "timeInForce": ...,
            "price":       ...,
            "clientOrderId": ...,
            "updateTime":  ...
        }
    }

    Args:
        raw: Raw dictionary returned by the Binance API.

    Returns:
        Structured response dictionary.
    """
    data = {
        "orderId":       raw.get("orderId", "N/A"),
        "symbol":        raw.get("symbol", "N/A"),
        "side":          raw.get("side", "N/A"),
        "type":          raw.get("type", "N/A"),
        "status":        raw.get("status", "N/A"),
        "executedQty":   raw.get("executedQty", "0"),
        "avgPrice":      raw.get("avgPrice", "0"),
        "origQty":       raw.get("origQty", "0"),
        "timeInForce":   raw.get("timeInForce"),
        "price":         raw.get("price"),
        "clientOrderId": raw.get("clientOrderId"),
        "updateTime":    raw.get("updateTime"),
    }

    return {
        "success": True,
        "message": "Order placed successfully",
        "data": data,
    }


def _format_error_response(message: str) -> Dict[str, Any]:
    """
    Build a standardised error response dictionary.

    Args:
        message: Human-readable error description.

    Returns:
        Error response dictionary.
    """
    return {
        "success": False,
        "message": message,
        "data": None,
    }


# ─────────────────────────────────────────────
# Service Functions
# ─────────────────────────────────────────────

def place_market_order(
    symbol: str,
    side: str,
    quantity: float,
) -> Dict[str, Any]:
    """
    Validate inputs and place a MARKET order on Binance Futures Testnet.

    Steps:
    1. Validate symbol, side, and quantity.
    2. Call the Binance client to place the order.
    3. Format and return the structured response.

    Args:
        symbol:   Trading pair (e.g. "BTCUSDT").
        side:     "BUY" or "SELL".
        quantity: Positive contract quantity.

    Returns:
        Structured response dict with success, message, and data fields.

    Raises:
        TradingBotException subclasses on validation or API errors.
    """
    logger.info(
        "Service: place_market_order called → symbol=%s | side=%s | qty=%s",
        symbol, side, quantity,
    )

    # Step 1 – Validate inputs (raises on invalid data)
    validated = validate_market_order(symbol, side, quantity)
    logger.debug("Market order validated: %s", validated)

    # Step 2 – Call Binance client (raises on API errors)
    raw_response = place_futures_market_order(
        symbol=validated["symbol"],
        side=validated["side"],
        quantity=validated["quantity"],
    )

    # Step 3 – Format and return
    response = _format_order_response(raw_response)
    logger.info(
        "Service: MARKET order completed → orderId=%s | status=%s",
        response["data"]["orderId"],
        response["data"]["status"],
    )
    return response


def place_limit_order(
    symbol: str,
    side: str,
    quantity: float,
    price: float,
    time_in_force: str = "GTC",
) -> Dict[str, Any]:
    """
    Validate inputs and place a LIMIT order on Binance Futures Testnet.

    Steps:
    1. Validate symbol, side, quantity, and price.
    2. Call the Binance client to place the order.
    3. Format and return the structured response.

    Args:
        symbol:        Trading pair (e.g. "BTCUSDT").
        side:          "BUY" or "SELL".
        quantity:      Positive contract quantity.
        price:         Positive limit price.
        time_in_force: Time-in-force policy. Defaults to "GTC".

    Returns:
        Structured response dict with success, message, and data fields.

    Raises:
        TradingBotException subclasses on validation or API errors.
    """
    logger.info(
        "Service: place_limit_order called → symbol=%s | side=%s | qty=%s | price=%s | tif=%s",
        symbol, side, quantity, price, time_in_force,
    )

    # Step 1 – Validate inputs (raises on invalid data)
    validated = validate_limit_order(symbol, side, quantity, price)
    logger.debug("Limit order validated: %s", validated)

    # Step 2 – Call Binance client (raises on API errors)
    raw_response = place_futures_limit_order(
        symbol=validated["symbol"],
        side=validated["side"],
        quantity=validated["quantity"],
        price=validated["price"],
        time_in_force=time_in_force,
    )

    # Step 3 – Format and return
    response = _format_order_response(raw_response)
    logger.info(
        "Service: LIMIT order completed → orderId=%s | status=%s | price=%s",
        response["data"]["orderId"],
        response["data"]["status"],
        response["data"]["price"],
    )
    return response
