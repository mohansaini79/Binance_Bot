"""
order_schema.py
---------------
Pydantic v2 request and response schemas for the Trading Bot API.

Provides:
- MarketOrderRequest  – validates market order inputs
- LimitOrderRequest   – validates limit order inputs
- OrderResponse       – standardised API response wrapper
- OrderData           – inner data block for successful order responses
"""

from typing import Any, Optional
from pydantic import BaseModel, Field, field_validator, model_validator


# ─────────────────────────────────────────────
# Allowed values
# ─────────────────────────────────────────────
VALID_SIDES = {"BUY", "SELL"}


# ─────────────────────────────────────────────
# Request Schemas
# ─────────────────────────────────────────────

class MarketOrderRequest(BaseModel):
    """
    Schema for placing a MARKET order.

    Validation rules:
    - symbol: non-empty string, auto-uppercased
    - side:   'BUY' or 'SELL' (case-insensitive, auto-uppercased)
    - quantity: strictly positive float
    """

    symbol: str = Field(
        ...,
        min_length=4,
        description="Trading pair symbol (e.g., BTCUSDT). Auto-uppercased.",
        examples=["BTCUSDT"],
    )
    side: str = Field(
        ...,
        description="Order direction. Must be 'BUY' or 'SELL'.",
        examples=["BUY"],
    )
    quantity: float = Field(
        ...,
        gt=0,
        description="Order quantity. Must be greater than zero.",
        examples=[0.001],
    )

    @field_validator("symbol", mode="before")
    @classmethod
    def uppercase_symbol(cls, value: str) -> str:
        """Automatically convert the symbol to uppercase."""
        if not isinstance(value, str):
            raise ValueError("Symbol must be a string.")
        cleaned = value.strip().upper()
        if not cleaned.isalnum():
            raise ValueError(
                f"Symbol '{cleaned}' contains invalid characters. "
                "Only alphanumeric characters are allowed (e.g., BTCUSDT)."
            )
        return cleaned

    @field_validator("side", mode="before")
    @classmethod
    def validate_side(cls, value: str) -> str:
        """Validate and uppercase the order side."""
        if not isinstance(value, str):
            raise ValueError("Side must be a string.")
        normalised = value.strip().upper()
        if normalised not in VALID_SIDES:
            raise ValueError(
                f"Invalid side '{normalised}'. Allowed values are: {', '.join(sorted(VALID_SIDES))}."
            )
        return normalised

    model_config = {
        "json_schema_extra": {
            "example": {
                "symbol": "BTCUSDT",
                "side": "BUY",
                "quantity": 0.001,
            }
        }
    }


class LimitOrderRequest(BaseModel):
    """
    Schema for placing a LIMIT order.

    Validation rules:
    - symbol:   non-empty string, auto-uppercased
    - side:     'BUY' or 'SELL' (case-insensitive, auto-uppercased)
    - quantity: strictly positive float
    - price:    strictly positive float (required for LIMIT orders)
    """

    symbol: str = Field(
        ...,
        min_length=4,
        description="Trading pair symbol (e.g., BTCUSDT). Auto-uppercased.",
        examples=["BTCUSDT"],
    )
    side: str = Field(
        ...,
        description="Order direction. Must be 'BUY' or 'SELL'.",
        examples=["SELL"],
    )
    quantity: float = Field(
        ...,
        gt=0,
        description="Order quantity. Must be greater than zero.",
        examples=[0.001],
    )
    price: float = Field(
        ...,
        gt=0,
        description="Limit price. Must be greater than zero. Required for LIMIT orders.",
        examples=[120000.0],
    )

    @field_validator("symbol", mode="before")
    @classmethod
    def uppercase_symbol(cls, value: str) -> str:
        """Automatically convert the symbol to uppercase."""
        if not isinstance(value, str):
            raise ValueError("Symbol must be a string.")
        cleaned = value.strip().upper()
        if not cleaned.isalnum():
            raise ValueError(
                f"Symbol '{cleaned}' contains invalid characters. "
                "Only alphanumeric characters are allowed (e.g., BTCUSDT)."
            )
        return cleaned

    @field_validator("side", mode="before")
    @classmethod
    def validate_side(cls, value: str) -> str:
        """Validate and uppercase the order side."""
        if not isinstance(value, str):
            raise ValueError("Side must be a string.")
        normalised = value.strip().upper()
        if normalised not in VALID_SIDES:
            raise ValueError(
                f"Invalid side '{normalised}'. Allowed values are: {', '.join(sorted(VALID_SIDES))}."
            )
        return normalised

    model_config = {
        "json_schema_extra": {
            "example": {
                "symbol": "BTCUSDT",
                "side": "SELL",
                "quantity": 0.001,
                "price": 120000.0,
            }
        }
    }


# ─────────────────────────────────────────────
# Response Schemas
# ─────────────────────────────────────────────

class OrderData(BaseModel):
    """
    Inner data block returned inside a successful OrderResponse.
    Maps directly to fields returned by the Binance Futures API.
    """

    orderId: Any = Field(..., description="Unique order ID from Binance.")
    symbol: str = Field(..., description="Trading pair symbol.")
    side: str = Field(..., description="Order side: BUY or SELL.")
    type: str = Field(..., description="Order type: MARKET or LIMIT.")
    status: str = Field(..., description="Current order status (e.g., FILLED, NEW).")
    executedQty: str = Field(..., description="Quantity that has been executed.")
    avgPrice: str = Field(..., description="Average fill price. '0' for unfilled orders.")
    origQty: str = Field(..., description="Original order quantity.")
    timeInForce: Optional[str] = Field(None, description="Time-in-force policy (GTC, IOC, FOK).")
    price: Optional[str] = Field(None, description="Limit price (empty for MARKET orders).")
    clientOrderId: Optional[str] = Field(None, description="Client-assigned order ID.")
    updateTime: Optional[int] = Field(None, description="Last update timestamp in milliseconds.")


class OrderResponse(BaseModel):
    """
    Standardised API response envelope for all order endpoints.

    Structure:
        {
            "success": true,
            "message": "Order placed successfully",
            "data": { ... }
        }
    """

    success: bool = Field(..., description="Whether the request was successful.")
    message: str = Field(..., description="Human-readable status message.")
    data: Optional[OrderData] = Field(None, description="Order details returned by Binance.")

    model_config = {
        "json_schema_extra": {
            "example": {
                "success": True,
                "message": "Order placed successfully",
                "data": {
                    "orderId": 123456789,
                    "symbol": "BTCUSDT",
                    "side": "BUY",
                    "type": "MARKET",
                    "status": "FILLED",
                    "executedQty": "0.001",
                    "avgPrice": "65000.00",
                    "origQty": "0.001",
                    "timeInForce": "GTC",
                    "price": "0",
                    "clientOrderId": "abc123",
                    "updateTime": 1700000000000,
                },
            }
        }
    }


class HealthResponse(BaseModel):
    """Response schema for the GET /health endpoint."""

    status: str = Field(default="running", description="Server status indicator.")

    model_config = {
        "json_schema_extra": {"example": {"status": "running"}}
    }


class ErrorResponse(BaseModel):
    """Standardised error response schema used by exception handlers."""

    success: bool = Field(default=False, description="Always False for error responses.")
    message: str = Field(..., description="Human-readable error description.")
    error_code: Optional[int] = Field(None, description="Optional numeric error code.")

    model_config = {
        "json_schema_extra": {
            "example": {
                "success": False,
                "message": "Invalid symbol: 'INVALIDPAIR'",
                "error_code": 400,
            }
        }
    }
