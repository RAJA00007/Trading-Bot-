import unittest
from bot.validators import validate_order_params, ValidationError
from bot.client import BinanceFuturesClient


class TestValidators(unittest.TestCase):

    def test_valid_market_order(self):
        res = validate_order_params("btcusdt", "buy", "market", 0.001)
        self.assertEqual(res["symbol"], "BTCUSDT")
        self.assertEqual(res["side"], "BUY")
        self.assertEqual(res["order_type"], "MARKET")
        self.assertEqual(res["quantity"], 0.001)

    def test_valid_limit_order(self):
        res = validate_order_params("ethusdt", "sell", "limit", 0.05, price=3500.0)
        self.assertEqual(res["symbol"], "ETHUSDT")
        self.assertEqual(res["side"], "SELL")
        self.assertEqual(res["order_type"], "LIMIT")
        self.assertEqual(res["price"], 3500.0)

    def test_missing_price_raises_error(self):
        with self.assertRaises(ValidationError):
            validate_order_params("BTCUSDT", "BUY", "LIMIT", 0.001, price=None)

    def test_invalid_side_raises_error(self):
        with self.assertRaises(ValidationError):
            validate_order_params("BTCUSDT", "HOLD", "MARKET", 0.001)

    def test_invalid_quantity_raises_error(self):
        with self.assertRaises(ValidationError):
            validate_order_params("BTCUSDT", "BUY", "MARKET", -1)


class TestClientSignature(unittest.TestCase):

    def test_hmac_signature_length(self):
        client = BinanceFuturesClient(api_key="key", api_secret="secret")
        sig = client._sign({"symbol": "BTCUSDT", "timestamp": 1690000000000})
        self.assertIsInstance(sig, str)
        self.assertEqual(len(sig), 64)


if __name__ == "__main__":
    unittest.main()
