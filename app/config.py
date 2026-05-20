"""
config.py
---------
Centralized configuration for the Binance Futures Testnet Trading Bot.
Loads all environment variables from the .env file using python-dotenv.
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# ─────────────────────────────────────────────
# Resolve project root and load .env
# ─────────────────────────────────────────────
BASE_DIR = Path(__file__).resolve().parent.parent  # trading_bot/
ENV_FILE = BASE_DIR / ".env"

load_dotenv(dotenv_path=ENV_FILE)


# ─────────────────────────────────────────────
# Binance API credentials
# ─────────────────────────────────────────────
BINANCE_API_KEY: str = os.getenv("BINANCE_API_KEY", "")
BINANCE_API_SECRET: str = os.getenv("BINANCE_API_SECRET", "")

# ─────────────────────────────────────────────
# Binance Futures Testnet base URL
# ─────────────────────────────────────────────
BASE_URL: str = os.getenv("BASE_URL", "https://testnet.binancefuture.com")

# ─────────────────────────────────────────────
# Logging configuration
# ─────────────────────────────────────────────
LOG_DIR: Path = BASE_DIR / "logs"
LOG_FILE: Path = LOG_DIR / "trading.log"
LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")

# ─────────────────────────────────────────────
# Application metadata
# ─────────────────────────────────────────────
APP_TITLE: str = "Binance Futures Testnet Trading Bot"
APP_VERSION: str = "1.0.0"
APP_DESCRIPTION: str = (
    "A production-quality FastAPI backend for placing MARKET and LIMIT "
    "orders on Binance Futures Testnet."
)


def validate_config() -> None:
    """
    Validate that required environment variables are set.
    Raises EnvironmentError if API key or secret are missing.
    """
    missing = []
    if not BINANCE_API_KEY:
        missing.append("BINANCE_API_KEY")
    if not BINANCE_API_SECRET:
        missing.append("BINANCE_API_SECRET")

    if missing:
        raise EnvironmentError(
            f"Missing required environment variables: {', '.join(missing)}. "
            f"Please check your .env file at: {ENV_FILE}"
        )
