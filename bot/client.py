import hmac
import hashlib
import time
import urllib.parse
import os
import requests
from dotenv import load_dotenv

from bot.logging_config import logger

load_dotenv()


class BinanceAPIError(Exception):
    """Exception class for errors returned by Binance API."""
    def __init__(self, code, msg):
        self.code = code
        self.msg = msg
        super().__init__(f"Binance API Error [{code}]: {msg}")


class BinanceFuturesClient:
    """
    REST client wrapper for Binance USDT-M Futures Testnet.
    Target endpoint: https://testnet.binancefuture.com
    """
    BASE_URL = "https://testnet.binancefuture.com"

    def __init__(self, api_key=None, api_secret=None):
        self.api_key = api_key or os.getenv("BINANCE_API_KEY", "").strip()
        self.api_secret = api_secret or os.getenv("BINANCE_API_SECRET", "").strip()

    def _sign(self, params):
        """Generates HMAC-SHA256 signature for private endpoints."""
        query_string = urllib.parse.urlencode(params)
        return hmac.new(
            self.api_secret.encode("utf-8"),
            query_string.encode("utf-8"),
            hashlib.sha256
        ).hexdigest()

    def request(self, method, endpoint, params=None, signed=True):
        """Sends HTTP request to Binance API with signature calculation."""
        url = self.BASE_URL + endpoint
        params = params.copy() if params else {}

        headers = {}
        if self.api_key:
            headers["X-MBX-APIKEY"] = self.api_key

        if signed:
            if not self.api_key or not self.api_secret:
                raise ValueError("API key and secret must be configured in .env file.")
            params["recvWindow"] = 5000
            params["timestamp"] = int(time.time() * 1000)
            params["signature"] = self._sign(params)

        logger.info(f"Sending {method} request to {endpoint} with params: {params}")

        try:
            if method.upper() == "GET":
                res = requests.get(url, params=params, headers=headers, timeout=10)
            elif method.upper() == "POST":
                res = requests.post(url, params=params, headers=headers, timeout=10)
            else:
                raise ValueError(f"HTTP method '{method}' is not supported.")

            data = res.json()
            logger.info(f"Response status [{res.status_code}]: {data}")

        except requests.exceptions.RequestException as e:
            logger.error(f"Network request error: {e}")
            raise Exception(f"Failed to connect to Binance Testnet: {e}")

        # Check if Binance returned an error object
        if isinstance(data, dict) and "code" in data and data["code"] != 200:
            if data["code"] != 0:
                raise BinanceAPIError(data.get("code", -1), data.get("msg", "Unknown API error"))

        return data

    def ping(self):
        """Pings the Binance Testnet server to test network connection."""
        try:
            self.request("GET", "/fapi/v1/ping", signed=False)
            return True
        except Exception:
            return False

    def create_order(self, symbol, side, order_type, quantity, price=None, stop_price=None):
        """Places a new order on Binance Futures Testnet."""
        payload = {
            "symbol": symbol,
            "side": side,
            "type": order_type,
            "quantity": quantity
        }

        if order_type == "LIMIT":
            payload["price"] = price
            payload["timeInForce"] = "GTC"
        elif order_type == "STOP_LIMIT":
            payload["type"] = "STOP"
            payload["price"] = price
            payload["stopPrice"] = stop_price
            payload["timeInForce"] = "GTC"

        return self.request("POST", "/fapi/v1/order", params=payload, signed=True)
