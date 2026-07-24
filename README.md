# Simplified Trading Bot (Binance Futures Testnet)

A clean, modular Python application to place **MARKET**, **LIMIT**, and **STOP_LIMIT** orders on **Binance Futures Testnet (USDT-M)** with parameter validation, structured file logging, and exception handling.

---

## Project Structure

```
trading_bot/
├── bot/
│   ├── __init__.py         # Package initialization
│   ├── client.py           # Binance Futures REST API Client (HMAC SHA-256)
│   ├── orders.py           # Order placement manager
│   ├── validators.py       # Input validation logic
│   └── logging_config.py   # File & console logging setup
├── tests/
│   └── test_bot.py         # Unit test suite
├── cli.py                  # CLI entry point
├── trading_bot.log         # Log file output
├── .env.example            # Environment variables template
├── requirements.txt        # Python dependencies
└── README.md               # Documentation
```

---

## Code Explanation for Interviews

When explaining this codebase during an interview, here is how each component works:

1. **`bot/validators.py`**:
   - Sanitizes and validates user inputs before sending any HTTP request.
   - Ensures `symbol` format, `side` (`BUY`/`SELL`), `order_type` (`MARKET`/`LIMIT`/`STOP_LIMIT`), positive `quantity`, and conditional `price` requirements for LIMIT/STOP_LIMIT orders.
2. **`bot/client.py`**:
   - Direct REST client connecting to Binance Futures Testnet (`https://testnet.binancefuture.com`).
   - Uses `hmac` and `hashlib.sha256` to create API request signatures using `BINANCE_API_SECRET`.
   - Sends headers with `X-MBX-APIKEY`.
3. **`bot/orders.py`**:
   - `OrderManager` class connecting `validators.py` and `client.py`.
   - Normalizes raw JSON response from Binance into a clean result dictionary (Order ID, Status, Executed Qty, Avg Price).
4. **`bot/logging_config.py`**:
   - Centralized logging configuration writing timestamps, log levels, line numbers, and payloads to `trading_bot.log`.
5. **`cli.py`**:
   - Entry point using standard `argparse` library.
   - Parses arguments, prints request/response summary cards, and handles exceptions cleanly.

---

## Setup & Running

### 1. Virtual Environment & Dependencies
```bash
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Configure Credentials (Optional for Live Testnet)
Copy `.env.example` to `.env` and insert your testnet API keys:
```env
BINANCE_API_KEY=your_binance_testnet_api_key
BINANCE_API_SECRET=your_binance_testnet_api_secret
```

### 3. CLI Command Examples

* **Test connection**:
  ```bash
  python cli.py --test-connection
  ```

* **Place MARKET Order**:
  ```bash
  python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001 --mock-demo
  ```

* **Place LIMIT Order**:
  ```bash
  python cli.py --symbol ETHUSDT --side SELL --type LIMIT --quantity 0.05 --price 3500.0 --mock-demo
  ```

* **Run Unit Tests**:
  ```bash
  python -m unittest discover -s tests
  ```
