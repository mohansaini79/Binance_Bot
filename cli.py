"""
cli.py
------
Command-line interface for the Binance Futures Testnet Trading Bot.

Supports:
    Market order:
        python cli.py market --symbol BTCUSDT --side BUY --qty 0.001

    Limit order:
        python cli.py limit --symbol BTCUSDT --side SELL --qty 0.001 --price 120000

Features:
- argparse-based argument parsing
- Full input validation before calling the service layer
- Colored terminal output (green = success, red = error)
- Clean JSON output formatting
- Proper exit codes (0 = success, 1 = error)
"""

import argparse
import json
import sys
from pathlib import Path

# ─────────────────────────────────────────────
# Ensure the project root is on sys.path so
# 'app' package is importable when running
# cli.py from the trading_bot/ directory.
# ─────────────────────────────────────────────
PROJECT_ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(PROJECT_ROOT))

from app.core.exceptions import TradingBotException  # noqa: E402
from app.services.trading_service import place_limit_order, place_market_order  # noqa: E402
from app.utils.logger import get_logger  # noqa: E402

logger = get_logger(__name__)

# ─────────────────────────────────────────────
# ANSI Terminal Colors
# ─────────────────────────────────────────────
GREEN = "\033[92m"
RED = "\033[91m"
YELLOW = "\033[93m"
CYAN = "\033[96m"
BOLD = "\033[1m"
RESET = "\033[0m"


def _print_success(data: dict) -> None:
    """Print a formatted success response to stdout in green."""
    print(f"\n{GREEN}{BOLD}✓  Order Placed Successfully{RESET}")
    print(f"{GREEN}{'─' * 50}{RESET}")
    print(json.dumps(data, indent=2))
    print(f"{GREEN}{'─' * 50}{RESET}\n")


def _print_error(message: str) -> None:
    """Print a formatted error message to stderr in red."""
    print(f"\n{RED}{BOLD}✗  Error{RESET}", file=sys.stderr)
    print(f"{RED}{'─' * 50}{RESET}", file=sys.stderr)
    print(f"{RED}{message}{RESET}", file=sys.stderr)
    print(f"{RED}{'─' * 50}{RESET}\n", file=sys.stderr)


def _print_banner() -> None:
    """Print a small branded banner when the CLI starts."""
    print(f"\n{CYAN}{BOLD}{'═' * 55}{RESET}")
    print(f"{CYAN}{BOLD}   Binance Futures Testnet – Trading Bot CLI{RESET}")
    print(f"{CYAN}{BOLD}{'═' * 55}{RESET}\n")


# ─────────────────────────────────────────────
# Command handlers
# ─────────────────────────────────────────────

def handle_market_order(args: argparse.Namespace) -> int:
    """
    Handle the 'market' sub-command.

    Args:
        args: Parsed argparse namespace containing symbol, side, qty.

    Returns:
        Exit code: 0 on success, 1 on failure.
    """
    symbol: str = args.symbol.strip().upper()
    side: str = args.side.strip().upper()
    qty: float = args.qty

    print(
        f"{YELLOW}Placing MARKET order →{RESET} "
        f"symbol={BOLD}{symbol}{RESET} | "
        f"side={BOLD}{side}{RESET} | "
        f"qty={BOLD}{qty}{RESET}"
    )
    logger.info("CLI: place_market_order symbol=%s side=%s qty=%s", symbol, side, qty)

    try:
        result = place_market_order(symbol=symbol, side=side, quantity=qty)
        _print_success(result)
        return 0
    except TradingBotException as exc:
        _print_error(exc.message)
        logger.error("CLI market order failed: %s", exc.message)
        return 1
    except Exception as exc:
        _print_error(f"Unexpected error: {exc}")
        logger.exception("CLI: unexpected error in market order: %s", exc)
        return 1


def handle_limit_order(args: argparse.Namespace) -> int:
    """
    Handle the 'limit' sub-command.

    Args:
        args: Parsed argparse namespace containing symbol, side, qty, price.

    Returns:
        Exit code: 0 on success, 1 on failure.
    """
    symbol: str = args.symbol.strip().upper()
    side: str = args.side.strip().upper()
    qty: float = args.qty
    price: float = args.price

    print(
        f"{YELLOW}Placing LIMIT order →{RESET} "
        f"symbol={BOLD}{symbol}{RESET} | "
        f"side={BOLD}{side}{RESET} | "
        f"qty={BOLD}{qty}{RESET} | "
        f"price={BOLD}{price}{RESET}"
    )
    logger.info(
        "CLI: place_limit_order symbol=%s side=%s qty=%s price=%s",
        symbol, side, qty, price,
    )

    try:
        result = place_limit_order(symbol=symbol, side=side, quantity=qty, price=price)
        _print_success(result)
        return 0
    except TradingBotException as exc:
        _print_error(exc.message)
        logger.error("CLI limit order failed: %s", exc.message)
        return 1
    except Exception as exc:
        _print_error(f"Unexpected error: {exc}")
        logger.exception("CLI: unexpected error in limit order: %s", exc)
        return 1


# ─────────────────────────────────────────────
# Argument parser
# ─────────────────────────────────────────────

def build_parser() -> argparse.ArgumentParser:
    """
    Construct the argument parser with sub-commands.

    Returns:
        Fully configured ArgumentParser instance.
    """
    parser = argparse.ArgumentParser(
        prog="cli.py",
        description=(
            "Binance Futures Testnet Trading Bot – Command Line Interface\n\n"
            "Place MARKET and LIMIT futures orders directly from your terminal.\n"
            "Requires BINANCE_API_KEY and BINANCE_API_SECRET in your .env file."
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "Examples:\n"
            "  python cli.py market --symbol BTCUSDT --side BUY  --qty 0.001\n"
            "  python cli.py limit  --symbol BTCUSDT --side SELL --qty 0.001 --price 120000\n"
        ),
    )

    parser.add_argument(
        "--version",
        action="version",
        version="Trading Bot CLI v1.0.0",
    )

    subparsers = parser.add_subparsers(
        dest="command",
        title="Available commands",
        metavar="{market,limit}",
    )
    subparsers.required = True

    # ── market sub-command ───────────────────────────────────────────────
    market_parser = subparsers.add_parser(
        "market",
        help="Place a MARKET order (executed immediately at best available price).",
        description="Place a MARKET order on Binance Futures Testnet.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "Example:\n"
            "  python cli.py market --symbol BTCUSDT --side BUY --qty 0.001\n"
        ),
    )
    market_parser.add_argument(
        "--symbol",
        required=True,
        type=str,
        metavar="SYMBOL",
        help="Trading pair symbol, e.g. BTCUSDT (auto-uppercased).",
    )
    market_parser.add_argument(
        "--side",
        required=True,
        type=str,
        choices=["BUY", "SELL", "buy", "sell"],
        metavar="SIDE",
        help="Order side: BUY or SELL.",
    )
    market_parser.add_argument(
        "--qty",
        required=True,
        type=float,
        metavar="QUANTITY",
        help="Order quantity as a positive decimal (e.g. 0.001).",
    )

    # ── limit sub-command ────────────────────────────────────────────────
    limit_parser = subparsers.add_parser(
        "limit",
        help="Place a LIMIT order (executed only when price is reached).",
        description="Place a LIMIT order on Binance Futures Testnet.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "Example:\n"
            "  python cli.py limit --symbol BTCUSDT --side SELL --qty 0.001 --price 120000\n"
        ),
    )
    limit_parser.add_argument(
        "--symbol",
        required=True,
        type=str,
        metavar="SYMBOL",
        help="Trading pair symbol, e.g. BTCUSDT (auto-uppercased).",
    )
    limit_parser.add_argument(
        "--side",
        required=True,
        type=str,
        choices=["BUY", "SELL", "buy", "sell"],
        metavar="SIDE",
        help="Order side: BUY or SELL.",
    )
    limit_parser.add_argument(
        "--qty",
        required=True,
        type=float,
        metavar="QUANTITY",
        help="Order quantity as a positive decimal (e.g. 0.001).",
    )
    limit_parser.add_argument(
        "--price",
        required=True,
        type=float,
        metavar="PRICE",
        help="Limit price as a positive decimal (e.g. 120000). Required for LIMIT orders.",
    )

    return parser


# ─────────────────────────────────────────────
# Entry point
# ─────────────────────────────────────────────

def main() -> None:
    """Main entry point for the CLI application."""
    _print_banner()

    parser = build_parser()
    args = parser.parse_args()

    # Route to the correct handler based on sub-command
    if args.command == "market":
        exit_code = handle_market_order(args)
    elif args.command == "limit":
        exit_code = handle_limit_order(args)
    else:
        parser.print_help()
        exit_code = 1

    sys.exit(exit_code)


if __name__ == "__main__":
    main()
