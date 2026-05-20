"""
binance_client.py
-----------------
Reusable singleton wrapper around the python-binance Client configured
for Binance Futures Testnet.

Responsibilities:
- Load API credentials from config
- Initialise and expose a single Client instance
- Expose low-level helper methods for placing MARKET and LIMIT futures orders
- Translate python-binance exceptions into our custom exception hierarchy
- Log every outbound request and inbound response
"""

from typing import Any, Dict, Optional

from binance.client import Client
from binance.exceptions import BinanceAPIException, BinanceOrderException, BinanceRequestException

from app.config import BASE_URL, BINANCE_API_KEY, BINANCE_API_SECRET, validate_config
from app.core.exceptions import (
    BinanceClientException,
    BinanceServerException,
    MissingAPIKeyException,
    NetworkException,
    OrderPlacementException,
)
from app.utils.logger import get_logger

logger = get_logger(__name__)

# ─────────────────────────────────────────────
# Singleton client instance (module-level)
# ─────────────────────────────────────────────
_client_instance: Optional[Client] = None


def get_binance_client() -> Client:
    """
    Return the singleton Binance Client configured for Futures Testnet.

    The client is initialised lazily on first call and reused afterwards.
    Calling this multiple times is safe and efficient.

    Returns:
        Authenticated binance.Client connected to Futures Testnet.

    Raises:
        MissingAPIKeyException: If API key or secret are not set.
        NetworkException:       If the initial connection to Binance fails.
    """
    global _client_instance

    if _client_instance is not None:
        return _client_instance

    logger.info("Initialising Binance Futures Testnet client …")

    # Validate env vars before attempting connection
    try:
        validate_config()
    except EnvironmentError as exc:
        logger.critical("Configuration error: %s", exc)
        raise MissingAPIKeyException() from exc

    try:
        client = Client(
            api_key=BINANCE_API_KEY,
            api_secret=BINANCE_API_SECRET,
            testnet=True,          # Automatically sets Futures Testnet endpoints
        )

        # Override the futures base URL explicitly to ensure testnet routing
        client.FUTURES_URL = f"{BASE_URL}/fapi"

        # Lightweight connectivity check — fetch server time
        server_time = client.get_server_time()
        logger.info(
            "Binance Testnet connected. Server time: %s ms",
            server_time.get("serverTime"),
        )

        _client_instance = client
        return _client_instance

    except BinanceAPIException as exc:
        logger.error("Binance API error during client init: %s", exc.message)
        raise BinanceClientException(
            message=f"Failed to initialise Binance client: {exc.message}",
            status_code=exc.status_code or 400,
        ) from exc
    except Exception as exc:
        logger.error("Unexpected error during Binance client init: %s", exc)
        raise NetworkException(str(exc)) from exc


# ─────────────────────────────────────────────
# Order placement helpers
# ─────────────────────────────────────────────

def place_futures_market_order(
    symbol: str,
    side: str,
    quantity: float,
) -> Dict[str, Any]:
    """
    Place a MARKET order on Binance Futures Testnet.

    Args:
        symbol:   Uppercase trading pair, e.g. "BTCUSDT".
        side:     "BUY" or "SELL".
        quantity: Positive float representing the contract quantity.

    Returns:
        Raw Binance API response dictionary.

    Raises:
        BinanceClientException:  On 4xx API errors (bad symbol, insufficient balance, etc.).
        BinanceServerException:  On 5xx API errors from Binance.
        NetworkException:        On network/timeout failures.
        OrderPlacementException: On order-specific rejections.
    """
    client = get_binance_client()

    logger.info(
        "Placing MARKET order → symbol=%s | side=%s | qty=%s",
        symbol, side, quantity,
    )

    try:
        response: Dict[str, Any] = client.futures_create_order(
            symbol=symbol,
            side=side,
            type=Client.FUTURE_ORDER_TYPE_MARKET,
            quantity=quantity,
        )
        logger.info(
            "MARKET order placed successfully → orderId=%s | status=%s | executedQty=%s",
            response.get("orderId"),
            response.get("status"),
            response.get("executedQty"),
        )
        logger.debug("Full MARKET order response: %s", response)
        return response

    except BinanceAPIException as exc:
        logger.error(
            "BinanceAPIException placing MARKET order [%s %s qty=%s]: code=%s msg=%s",
            side, symbol, quantity, exc.code, exc.message,
        )
        if exc.status_code and exc.status_code >= 500:
            raise BinanceServerException(
                f"Binance server error (code {exc.code}): {exc.message}"
            ) from exc
        raise BinanceClientException(
            message=f"Binance API error (code {exc.code}): {exc.message}",
            status_code=exc.status_code or 400,
        ) from exc

    except BinanceOrderException as exc:
        logger.error(
            "BinanceOrderException placing MARKET order [%s %s qty=%s]: code=%s msg=%s",
            side, symbol, quantity, exc.code, exc.message,
        )
        raise OrderPlacementException(
            reason=f"Order rejected by Binance (code {exc.code}): {exc.message}"
        ) from exc

    except BinanceRequestException as exc:
        logger.error(
            "BinanceRequestException (network) placing MARKET order: %s", exc.message
        )
        raise NetworkException(exc.message) from exc

    except Exception as exc:
        logger.exception("Unexpected error placing MARKET order: %s", exc)
        raise NetworkException(str(exc)) from exc


def place_futures_limit_order(
    symbol: str,
    side: str,
    quantity: float,
    price: float,
    time_in_force: str = "GTC",
) -> Dict[str, Any]:
    """
    Place a LIMIT order on Binance Futures Testnet.

    Args:
        symbol:        Uppercase trading pair, e.g. "BTCUSDT".
        side:          "BUY" or "SELL".
        quantity:      Positive float representing the contract quantity.
        price:         Limit price. Must be > 0.
        time_in_force: Time-in-force policy. Defaults to "GTC" (Good Till Cancelled).

    Returns:
        Raw Binance API response dictionary.

    Raises:
        BinanceClientException:  On 4xx API errors.
        BinanceServerException:  On 5xx API errors from Binance.
        NetworkException:        On network/timeout failures.
        OrderPlacementException: On order-specific rejections.
    """
    client = get_binance_client()

    logger.info(
        "Placing LIMIT order → symbol=%s | side=%s | qty=%s | price=%s | tif=%s",
        symbol, side, quantity, price, time_in_force,
    )

    try:
        response: Dict[str, Any] = client.futures_create_order(
            symbol=symbol,
            side=side,
            type=Client.FUTURE_ORDER_TYPE_LIMIT,
            quantity=quantity,
            price=price,
            timeInForce=time_in_force,
        )
        logger.info(
            "LIMIT order placed successfully → orderId=%s | status=%s | price=%s",
            response.get("orderId"),
            response.get("status"),
            response.get("price"),
        )
        logger.debug("Full LIMIT order response: %s", response)
        return response

    except BinanceAPIException as exc:
        logger.error(
            "BinanceAPIException placing LIMIT order [%s %s qty=%s price=%s]: code=%s msg=%s",
            side, symbol, quantity, price, exc.code, exc.message,
        )
        if exc.status_code and exc.status_code >= 500:
            raise BinanceServerException(
                f"Binance server error (code {exc.code}): {exc.message}"
            ) from exc
        raise BinanceClientException(
            message=f"Binance API error (code {exc.code}): {exc.message}",
            status_code=exc.status_code or 400,
        ) from exc

    except BinanceOrderException as exc:
        logger.error(
            "BinanceOrderException placing LIMIT order [%s %s qty=%s price=%s]: code=%s msg=%s",
            side, symbol, quantity, price, exc.code, exc.message,
        )
        raise OrderPlacementException(
            reason=f"Order rejected by Binance (code {exc.code}): {exc.message}"
        ) from exc

    except BinanceRequestException as exc:
        logger.error(
            "BinanceRequestException (network) placing LIMIT order: %s", exc.message
        )
        raise NetworkException(exc.message) from exc

    except Exception as exc:
        logger.exception("Unexpected error placing LIMIT order: %s", exc)
        raise NetworkException(str(exc)) from exc
