"""
run.py
------
Convenience entry point for starting the FastAPI server with uvicorn.

Usage:
    python run.py
    python run.py --host 0.0.0.0 --port 8000 --reload

Equivalent to:
    uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
"""

import argparse
import sys
from pathlib import Path

# Ensure the trading_bot package root is importable
PROJECT_ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(PROJECT_ROOT))

import uvicorn  # noqa: E402


def build_parser() -> argparse.ArgumentParser:
    """Build argument parser for run.py."""
    parser = argparse.ArgumentParser(
        prog="run.py",
        description="Start the Binance Futures Testnet Trading Bot API server.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "Examples:\n"
            "  python run.py\n"
            "  python run.py --host 0.0.0.0 --port 8080\n"
            "  python run.py --reload\n"
        ),
    )
    parser.add_argument(
        "--host",
        type=str,
        default="127.0.0.1",
        help="Host address to bind the server to. Default: 127.0.0.1",
    )
    parser.add_argument(
        "--port",
        type=int,
        default=8000,
        help="Port number to listen on. Default: 8000",
    )
    parser.add_argument(
        "--reload",
        action="store_true",
        default=False,
        help="Enable auto-reload on code changes (development mode).",
    )
    parser.add_argument(
        "--log-level",
        type=str,
        default="info",
        choices=["critical", "error", "warning", "info", "debug", "trace"],
        help="Uvicorn log level. Default: info",
    )
    parser.add_argument(
        "--workers",
        type=int,
        default=1,
        help=(
            "Number of worker processes. Note: --reload is incompatible with workers > 1. "
            "Default: 1"
        ),
    )
    return parser


def main() -> None:
    """Parse arguments and start the uvicorn server."""
    parser = build_parser()
    args = parser.parse_args()

    # Guard: uvicorn does not support multiple workers with --reload
    if args.reload and args.workers > 1:
        print(
            "⚠️  Warning: --reload is incompatible with --workers > 1. "
            "Falling back to 1 worker.",
            file=sys.stderr,
        )
        args.workers = 1

    print(f"\n🚀  Starting Binance Futures Testnet Trading Bot API")
    print(f"    Host    : http://{args.host}:{args.port}")
    print(f"    Docs    : http://{args.host}:{args.port}/docs")
    print(f"    ReDoc   : http://{args.host}:{args.port}/redoc")
    print(f"    Reload  : {args.reload}")
    print(f"    Workers : {args.workers}")
    print(f"    LogLevel: {args.log_level}\n")

    uvicorn.run(
        app="app.main:app",
        host=args.host,
        port=args.port,
        reload=args.reload,
        log_level=args.log_level,
        workers=args.workers if not args.reload else 1,
    )


if __name__ == "__main__":
    main()
