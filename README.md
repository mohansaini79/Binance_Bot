# 🤖 Binance Futures Testnet Trading Bot

A **production-quality** FastAPI backend for placing MARKET and LIMIT orders on **Binance Futures Testnet**. Built for the Python Developer Internship Assignment with clean modular architecture, comprehensive logging, input validation, and both REST API and CLI interfaces.

---

## 📋 Table of Contents

1. [Project Overview](#-project-overview)
2. [Features](#-features)
3. [Folder Structure](#-folder-structure)
4. [Tech Stack](#-tech-stack)
5. [Installation](#-installation)
6. [Virtual Environment Setup](#-virtual-environment-setup)
7. [Dependency Installation](#-dependency-installation)
8. [Binance Testnet Setup](#-binance-testnet-setup)
9. [API Key Setup](#-api-key-setup)
10. [Running the Server](#-running-the-fastapi-server)
11. [Swagger Documentation](#-swagger-documentation)
12. [CLI Usage](#-cli-usage)
13. [API Reference](#-api-reference)
14. [Logging](#-logging)
15. [Error Handling](#-error-handling)
16. [Architecture](#-architecture)
17. [Example Responses](#-example-responses)

---

## 📌 Project Overview

This project is a fully functional trading bot backend that connects to the **Binance Futures Testnet** — a paper-trading environment that mirrors the real Binance Futures exchange. It allows you to:

- Place **MARKET** orders (executed instantly at best price)
- Place **LIMIT** orders (executed when price target is reached)
- Support both **BUY** and **SELL** directions
- Interact via **REST API** (FastAPI) or **CLI** (argparse)

> ⚠️ **TESTNET ONLY** — No real money is involved. All trades execute on Binance's paper-trading environment.

---

## ✨ Features

| Feature | Description |
|---|---|
| 🚀 FastAPI | Async-ready REST API with automatic OpenAPI docs |
| 📊 MARKET Orders | Instant execution at best available price |
| 📉 LIMIT Orders | Execution at a specified target price (GTC) |
| 🔄 BUY & SELL | Full support for both order directions |
| ✅ Input Validation | Pydantic v2 schemas + custom validators |
| 🛡️ Error Handling | Custom exception hierarchy with proper HTTP codes |
| 📝 Logging | Rotating file logs + colored console output |
| 💻 CLI Interface | Full argparse-based command line tool |
| 🔌 Singleton Client | Reusable Binance client instance |
| 📖 Swagger UI | Auto-generated interactive API documentation |

---

## 📁 Folder Structure

```
trading_bot/
│
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI app factory + lifespan
│   ├── config.py            # Centralised config from .env
│   │
│   ├── client/
│   │   ├── __init__.py
│   │   └── binance_client.py    # Binance SDK wrapper (singleton)
│   │
│   ├── routes/
│   │   ├── __init__.py
│   │   └── orders.py            # GET /health, POST /orders/market, POST /orders/limit
│   │
│   ├── services/
│   │   ├── __init__.py
│   │   └── trading_service.py   # Business logic layer
│   │
│   ├── schemas/
│   │   ├── __init__.py
│   │   └── order_schema.py      # Pydantic v2 request/response models
│   │
│   ├── utils/
│   │   ├── __init__.py
│   │   ├── logger.py            # Colored console + rotating file logger
│   │   └── validators.py        # Input validation helpers
│   │
│   └── core/
│       ├── __init__.py
│       └── exceptions.py        # Custom exception hierarchy
│
├── logs/
│   └── trading.log          # Auto-rotating log file
│
├── cli.py                   # CLI interface (argparse)
├── run.py                   # Uvicorn launcher with CLI flags
├── .env                     # Your actual credentials (DO NOT COMMIT)
├── .env.example             # Template for .env (safe to commit)
├── .gitignore
├── requirements.txt
└── README.md
```

---

## 🛠️ Tech Stack

| Technology | Version | Purpose |
|---|---|---|
| Python | 3.11+ | Core language |
| FastAPI | 0.111.0 | REST API framework |
| Uvicorn | 0.29.0 | ASGI web server |
| Pydantic v2 | 2.7.1 | Request/response validation |
| python-binance | 1.0.19 | Binance API SDK |
| python-dotenv | 1.0.1 | Environment variable loading |
| argparse | stdlib | CLI argument parsing |
| logging | stdlib | Application logging |
| asyncio | stdlib | Async architecture |

---

## 🔧 Installation

### Prerequisites

- Python **3.11 or higher**
- `pip` package manager
- A Binance account (free) for Testnet key generation

### Clone / Download

```bash
# If using git
git clone <your-repo-url>
cd trading_bot

# Or simply navigate to the project folder
cd trading_bot
```

---

## 🐍 Virtual Environment Setup

It is strongly recommended to use a virtual environment to isolate project dependencies.

```bash
# Windows (PowerShell)
python -m venv venv
venv\Scripts\activate

# macOS / Linux
python3 -m venv venv
source venv/bin/activate
```

You should see `(venv)` in your terminal prompt after activation.

---

## 📦 Dependency Installation

```bash
pip install -r requirements.txt
```

This installs:
- FastAPI + Uvicorn (web server)
- Pydantic v2 (data validation)
- python-binance (exchange SDK)
- python-dotenv (env file loading)
- All supporting libraries

---

## 🌐 Binance Testnet Setup

1. Go to **[https://testnet.binancefuture.com](https://testnet.binancefuture.com)**
2. Click **"Log In"** → use your GitHub or Google account
3. Navigate to **API Management** (top-right menu)
4. Click **"Create New Key"**
5. Copy your **API Key** and **Secret Key**

> ⚠️ The Testnet Secret Key is only shown **once**. Copy and save it immediately.

---

## 🔑 API Key Setup

1. Copy the example environment file:

```bash
# Windows
copy .env.example .env

# macOS / Linux
cp .env.example .env
```

2. Open `.env` in your editor and fill in your keys:

```env
BINANCE_API_KEY=paste_your_testnet_api_key_here
BINANCE_API_SECRET=paste_your_testnet_secret_key_here
BASE_URL=https://testnet.binancefuture.com
LOG_LEVEL=INFO
```

> ✅ The `.env` file is already in `.gitignore` — your keys will **never** be committed.

---

## 🚀 Running the FastAPI Server

### Method 1 — Using `run.py` (recommended)

```bash
python run.py
```

With options:

```bash
python run.py --host 0.0.0.0 --port 8000 --reload
```

### Method 2 — Direct uvicorn

```bash
uvicorn app.main:app --reload
```

### Method 3 — Production (multiple workers)

```bash
python run.py --host 0.0.0.0 --port 8000 --workers 4
```

**Expected startup output:**

```
🚀  Starting Binance Futures Testnet Trading Bot API
    Host    : http://127.0.0.1:8000
    Docs    : http://127.0.0.1:8000/docs
    ReDoc   : http://127.0.0.1:8000/redoc

INFO  Binance Futures Testnet client initialised successfully.
INFO  Application startup complete.
```

---

## 📖 Swagger Documentation

Once the server is running, open your browser:

| Interface | URL |
|---|---|
| **Swagger UI** (interactive) | [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs) |
| **ReDoc** (clean reference) | [http://127.0.0.1:8000/redoc](http://127.0.0.1:8000/redoc) |
| **OpenAPI JSON** | [http://127.0.0.1:8000/openapi.json](http://127.0.0.1:8000/openapi.json) |

Swagger UI lets you test all endpoints directly from your browser — no Postman needed.

---

## 💻 CLI Usage

The CLI allows you to place orders directly from your terminal without running the server.

### Market Order

```bash
# BUY 0.001 BTC at market price
python cli.py market --symbol BTCUSDT --side BUY --qty 0.001

# SELL 0.5 ETH at market price
python cli.py market --symbol ETHUSDT --side SELL --qty 0.5
```

### Limit Order

```bash
# Place a SELL LIMIT order at $120,000
python cli.py limit --symbol BTCUSDT --side SELL --qty 0.001 --price 120000

# Place a BUY LIMIT order at $3,000
python cli.py limit --symbol ETHUSDT --side BUY --qty 0.1 --price 3000
```

### Help

```bash
python cli.py --help
python cli.py market --help
python cli.py limit --help
```

### CLI Output Example

```
══════════════════════════════════════════════════════
   Binance Futures Testnet – Trading Bot CLI
══════════════════════════════════════════════════════

Placing MARKET order → symbol=BTCUSDT | side=BUY | qty=0.001

✓  Order Placed Successfully
──────────────────────────────────────────────────────
{
  "success": true,
  "message": "Order placed successfully",
  "data": {
    "orderId": 3951822674,
    "symbol": "BTCUSDT",
    "side": "BUY",
    "type": "MARKET",
    "status": "FILLED",
    "executedQty": "0.001",
    "avgPrice": "65432.10",
    "origQty": "0.001"
  }
}
──────────────────────────────────────────────────────
```

---

## 📡 API Reference

### `GET /health`

Returns the server status.

**Response:**
```json
{
  "status": "running"
}
```

---

### `POST /orders/market`

Place a MARKET order.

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
    "orderId": 3951822674,
    "symbol": "BTCUSDT",
    "side": "BUY",
    "type": "MARKET",
    "status": "FILLED",
    "executedQty": "0.001",
    "avgPrice": "65432.10",
    "origQty": "0.001",
    "timeInForce": "GTC",
    "price": "0",
    "clientOrderId": "abc123def456",
    "updateTime": 1700000000000
  }
}
```

---

### `POST /orders/limit`

Place a LIMIT order.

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
    "orderId": 3951822675,
    "symbol": "BTCUSDT",
    "side": "SELL",
    "type": "LIMIT",
    "status": "NEW",
    "executedQty": "0",
    "avgPrice": "0",
    "origQty": "0.001",
    "timeInForce": "GTC",
    "price": "120000.00",
    "clientOrderId": "xyz789",
    "updateTime": 1700000001000
  }
}
```

---

### cURL Examples

```bash
# Health check
curl -X GET http://127.0.0.1:8000/health

# Market order
curl -X POST http://127.0.0.1:8000/orders/market \
  -H "Content-Type: application/json" \
  -d '{"symbol": "BTCUSDT", "side": "BUY", "quantity": 0.001}'

# Limit order
curl -X POST http://127.0.0.1:8000/orders/limit \
  -H "Content-Type: application/json" \
  -d '{"symbol": "BTCUSDT", "side": "SELL", "quantity": 0.001, "price": 120000}'
```

---

## 📝 Logging

All application activity is logged to two destinations simultaneously:

| Destination | Location | Format |
|---|---|---|
| **File** | `logs/trading.log` | Timestamped, structured, rotating (5 MB max, 5 backups) |
| **Console** | Terminal stdout | Colored by log level |

### Log Levels (by color)

| Level | Color | Usage |
|---|---|---|
| `DEBUG` | Cyan | Detailed internal data (full API responses) |
| `INFO` | Green | Normal operations (orders placed, server started) |
| `WARNING` | Yellow | Unexpected but handled conditions |
| `ERROR` | Red | Failed operations with context |
| `CRITICAL` | Red BG | Fatal errors (missing API keys, crash) |

### Sample Log Output

```
[2025-01-15T10:32:01] [INFO    ] [app.routes.orders] POST /orders/market → symbol=BTCUSDT | side=BUY | qty=0.001
[2025-01-15T10:32:01] [INFO    ] [app.services.trading_service] Service: place_market_order called → symbol=BTCUSDT | side=BUY | qty=0.001
[2025-01-15T10:32:02] [INFO    ] [app.client.binance_client] MARKET order placed successfully → orderId=3951822674 | status=FILLED | executedQty=0.001
```

### Change Log Level

In your `.env` file:
```env
LOG_LEVEL=DEBUG   # Show all messages including full API responses
LOG_LEVEL=INFO    # Show normal operations (default)
LOG_LEVEL=WARNING # Show only warnings and errors
```

---

## 🛡️ Error Handling

The bot implements a multi-layer exception hierarchy. Every error returns a consistent JSON structure:

```json
{
  "success": false,
  "message": "Human-readable error description",
  "error_code": 400
}
```

### HTTP Status Codes

| Code | Meaning | Trigger |
|---|---|---|
| `201` | Order Created | Order placed successfully |
| `400` | Bad Request | Invalid symbol, side, quantity, or price |
| `422` | Unprocessable Entity | Pydantic schema validation failure |
| `500` | Internal Server Error | Missing API keys, unexpected exceptions |
| `502` | Bad Gateway | Binance server error (5xx from Binance) |
| `503` | Service Unavailable | Network timeout or connectivity failure |

### Exception Classes

| Exception | HTTP Code | Trigger |
|---|---|---|
| `InvalidSymbolException` | 400 | Symbol is empty, too short, or non-alphanumeric |
| `InvalidSideException` | 400 | Side is not BUY or SELL |
| `InvalidQuantityException` | 400 | Quantity ≤ 0 |
| `InvalidPriceException` | 400 | Price ≤ 0 |
| `MissingPriceException` | 400 | No price provided for a LIMIT order |
| `MissingAPIKeyException` | 500 | API key or secret missing from .env |
| `BinanceClientException` | 400 | Binance rejected the request (bad symbol, etc.) |
| `BinanceServerException` | 502 | Binance internal server error |
| `NetworkException` | 503 | Connection timeout or DNS failure |
| `OrderPlacementException` | 400 | Order was structurally rejected by Binance |

---

## 🏗️ Architecture

```
Client (HTTP / CLI)
        │
        ▼
┌───────────────────┐
│   FastAPI Routes  │  ← Input validation via Pydantic schemas
│   (orders.py)     │  ← Maps exceptions to HTTP responses
└────────┬──────────┘
         │
         ▼
┌───────────────────┐
│  Trading Service  │  ← Business logic
│ (trading_service) │  ← Validates data, formats responses
└────────┬──────────┘
         │
         ▼
┌───────────────────┐
│  Binance Client   │  ← SDK wrapper (singleton)
│ (binance_client)  │  ← Translates exceptions
└────────┬──────────┘
         │
         ▼
  Binance Futures Testnet API
  (https://testnet.binancefuture.com)
```

### Key Design Decisions

- **Singleton Client** — The Binance SDK client is created once and reused across all requests, avoiding repeated authentication overhead.
- **Layered Architecture** — Routes → Services → Client. Each layer has a single responsibility.
- **Custom Exception Hierarchy** — All errors inherit from `TradingBotException`, enabling unified handling.
- **Async-Ready** — Synchronous Binance SDK calls are offloaded to a thread pool via `run_in_executor`, keeping FastAPI's event loop unblocked.
- **Structured Logging** — Every inbound request, outbound API call, and response is logged with context.

---

## 🖼️ Example Screenshots

> *Start the server and visit http://127.0.0.1:8000/docs to see the interactive Swagger UI.*

**Swagger UI** — Test all endpoints in your browser with auto-generated forms and example payloads.

**CLI Terminal** — Colored, formatted output for every order placed or error encountered.

---

## 📄 License

MIT License — free to use, modify, and distribute.

---

## 👨‍💻 Author

Built for the **Python Developer Internship Assignment** — demonstrating production-quality architecture, clean code, and Binance Futures Testnet integration.
# Binance_Bot
