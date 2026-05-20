"""
exceptions.py
-------------
Custom exception classes for the Binance Futures Testnet Trading Bot.
All application-specific errors inherit from TradingBotException to allow
unified exception handling across routes and services.
"""


class TradingBotException(Exception):
    """
    Base exception class for the Trading Bot.
    All custom exceptions should inherit from this.
    """

    def __init__(self, message: str, status_code: int = 500) -> None:
        super().__init__(message)
        self.message = message
        self.status_code = status_code

    def __repr__(self) -> str:
        return f"{self.__class__.__name__}(message={self.message!r}, status_code={self.status_code})"


# ─────────────────────────────────────────────
# Configuration / Environment Errors
# ─────────────────────────────────────────────

class MissingAPIKeyException(TradingBotException):
    """Raised when Binance API key or secret is missing from environment."""

    def __init__(self) -> None:
        super().__init__(
            message=(
                "Binance API key or secret is missing. "
                "Please set BINANCE_API_KEY and BINANCE_API_SECRET in your .env file."
            ),
            status_code=500,
        )


# ─────────────────────────────────────────────
# Validation Errors
# ─────────────────────────────────────────────

class InvalidSymbolException(TradingBotException):
    """Raised when an invalid or unsupported trading symbol is provided."""

    def __init__(self, symbol: str) -> None:
        super().__init__(
            message=f"Invalid trading symbol: '{symbol}'. Symbol must be uppercase and valid on Binance Futures (e.g., BTCUSDT).",
            status_code=400,
        )
        self.symbol = symbol


class InvalidSideException(TradingBotException):
    """Raised when an invalid order side is provided."""

    def __init__(self, side: str) -> None:
        super().__init__(
            message=f"Invalid order side: '{side}'. Allowed values are 'BUY' or 'SELL'.",
            status_code=400,
        )
        self.side = side


class InvalidQuantityException(TradingBotException):
    """Raised when an invalid order quantity is provided."""

    def __init__(self, quantity: float) -> None:
        super().__init__(
            message=f"Invalid quantity: {quantity}. Quantity must be a positive number greater than zero.",
            status_code=400,
        )
        self.quantity = quantity


class InvalidPriceException(TradingBotException):
    """Raised when an invalid order price is provided."""

    def __init__(self, price: float) -> None:
        super().__init__(
            message=f"Invalid price: {price}. Price must be a positive number greater than zero.",
            status_code=400,
        )
        self.price = price


class MissingPriceException(TradingBotException):
    """Raised when a LIMIT order is placed without a price."""

    def __init__(self) -> None:
        super().__init__(
            message="Price is required for LIMIT orders. Please provide a valid price.",
            status_code=400,
        )


# ─────────────────────────────────────────────
# Binance API / Network Errors
# ─────────────────────────────────────────────

class BinanceClientException(TradingBotException):
    """Raised when the Binance API returns a client-side error (4xx)."""

    def __init__(self, message: str, status_code: int = 400) -> None:
        super().__init__(message=message, status_code=status_code)


class BinanceServerException(TradingBotException):
    """Raised when the Binance API returns a server-side error (5xx)."""

    def __init__(self, message: str) -> None:
        super().__init__(message=message, status_code=502)


class NetworkException(TradingBotException):
    """Raised when a network failure or timeout occurs connecting to Binance."""

    def __init__(self, message: str) -> None:
        super().__init__(
            message=f"Network error while connecting to Binance API: {message}",
            status_code=503,
        )


class OrderPlacementException(TradingBotException):
    """Raised when an order fails to be placed due to a Binance rejection."""

    def __init__(self, reason: str) -> None:
        super().__init__(
            message=f"Order placement failed: {reason}",
            status_code=400,
        )
