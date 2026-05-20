"""
validators.py
-------------
Input validation helpers for the Binance Futures Testnet Trading Bot.

All validators raise specific custom exceptions from app.core.exceptions
so callers don't need to duplicate validation logic.
"""

from app.core.exceptions import (
    InvalidPriceException,
    InvalidQuantityException,
    InvalidSideException,
    InvalidSymbolException,
    MissingPriceException,
)
from app.utils.logger import get_logger

logger = get_logger(__name__)

# ─────────────────────────────────────────────
# Allowed values
# ─────────────────────────────────────────────
VALID_SIDES = {"BUY", "SELL"}

# Minimum reasonable length for a trading pair (e.g. BNBBTC = 6 chars)
MIN_SYMBOL_LENGTH = 4


def validate_symbol(symbol: str) -> str:
    """
    Validate and normalise a trading pair symbol.

    Rules:
    - Must be a non-empty string.
    - Automatically uppercased.
    - Must contain only alphanumeric characters.
    - Must have at least MIN_SYMBOL_LENGTH characters.

    Args:
        symbol: Raw symbol string from the request.

    Returns:
        Validated, uppercased symbol string.

    Raises:
        InvalidSymbolException: If the symbol fails any validation rule.
    """
    if not symbol or not isinstance(symbol, str):
        logger.warning("Symbol validation failed: empty or non-string value.")
        raise InvalidSymbolException(str(symbol))

    symbol = symbol.strip().upper()

    if len(symbol) < MIN_SYMBOL_LENGTH:
        logger.warning("Symbol validation failed: too short — '%s'", symbol)
        raise InvalidSymbolException(symbol)

    if not symbol.isalnum():
        logger.warning(
            "Symbol validation failed: non-alphanumeric characters — '%s'", symbol
        )
        raise InvalidSymbolException(symbol)

    logger.debug("Symbol validated: '%s'", symbol)
    return symbol


def validate_side(side: str) -> str:
    """
    Validate the order side.

    Rules:
    - Must be either 'BUY' or 'SELL' (case-insensitive, auto-uppercased).

    Args:
        side: Raw side string from the request.

    Returns:
        Uppercased 'BUY' or 'SELL'.

    Raises:
        InvalidSideException: If the side is not BUY or SELL.
    """
    if not side or not isinstance(side, str):
        logger.warning("Side validation failed: empty or non-string value.")
        raise InvalidSideException(str(side))

    side = side.strip().upper()

    if side not in VALID_SIDES:
        logger.warning("Side validation failed: '%s' not in %s", side, VALID_SIDES)
        raise InvalidSideException(side)

    logger.debug("Order side validated: '%s'", side)
    return side


def validate_quantity(quantity: float) -> float:
    """
    Validate the order quantity.

    Rules:
    - Must be a numeric type (int or float).
    - Must be strictly greater than zero.

    Args:
        quantity: Raw quantity value from the request.

    Returns:
        Validated quantity as float.

    Raises:
        InvalidQuantityException: If quantity is not a positive number.
    """
    if not isinstance(quantity, (int, float)):
        logger.warning(
            "Quantity validation failed: non-numeric type — %r", quantity
        )
        raise InvalidQuantityException(quantity)

    if quantity <= 0:
        logger.warning(
            "Quantity validation failed: non-positive value — %s", quantity
        )
        raise InvalidQuantityException(quantity)

    logger.debug("Quantity validated: %s", quantity)
    return float(quantity)


def validate_price(price: float) -> float:
    """
    Validate the order price.

    Rules:
    - Must be a numeric type (int or float).
    - Must be strictly greater than zero.

    Args:
        price: Raw price value from the request.

    Returns:
        Validated price as float.

    Raises:
        InvalidPriceException: If price is not a positive number.
    """
    if not isinstance(price, (int, float)):
        logger.warning(
            "Price validation failed: non-numeric type — %r", price
        )
        raise InvalidPriceException(price)

    if price <= 0:
        logger.warning(
            "Price validation failed: non-positive value — %s", price
        )
        raise InvalidPriceException(price)

    logger.debug("Price validated: %s", price)
    return float(price)


def validate_limit_price(price: float | None) -> float:
    """
    Validate that a price is present and valid for a LIMIT order.

    This is a convenience wrapper that first checks for None (missing price)
    and then delegates to validate_price for value validation.

    Args:
        price: Price value from the request (may be None).

    Returns:
        Validated price as float.

    Raises:
        MissingPriceException: If price is None.
        InvalidPriceException: If price is present but invalid.
    """
    if price is None:
        logger.warning("Limit order price validation failed: price is required but missing.")
        raise MissingPriceException()

    return validate_price(price)


def validate_market_order(symbol: str, side: str, quantity: float) -> dict:
    """
    Run full validation for a market order.

    Args:
        symbol:   Trading pair symbol.
        side:     Order side (BUY/SELL).
        quantity: Order quantity.

    Returns:
        Dictionary with validated, normalised values.
    """
    return {
        "symbol": validate_symbol(symbol),
        "side": validate_side(side),
        "quantity": validate_quantity(quantity),
    }


def validate_limit_order(
    symbol: str, side: str, quantity: float, price: float | None
) -> dict:
    """
    Run full validation for a limit order.

    Args:
        symbol:   Trading pair symbol.
        side:     Order side (BUY/SELL).
        quantity: Order quantity.
        price:    Limit price (required, must be > 0).

    Returns:
        Dictionary with validated, normalised values.
    """
    return {
        "symbol": validate_symbol(symbol),
        "side": validate_side(side),
        "quantity": validate_quantity(quantity),
        "price": validate_limit_price(price),
    }
