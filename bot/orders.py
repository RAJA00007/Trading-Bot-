from bot.client import BinanceFuturesClient
from bot.validators import validate_order_params
from bot.logging_config import logger


class OrderService:
    """
    Handles order placement by connecting validation logic with the API client.
    """

    def __init__(self, client=None):
        self.client = client or BinanceFuturesClient()

    def place_order(self, symbol, side, order_type, quantity, price=None, stop_price=None):
        """
        Validates CLI input parameters, sends the order request, and formats the result dictionary.
        """
        # Step 1: Validate parameters
        validated = validate_order_params(
            symbol=symbol,
            side=side,
            order_type=order_type,
            quantity=quantity,
            price=price,
            stop_price=stop_price
        )

        # Step 2: Send order request to Binance Testnet
        raw = self.client.create_order(
            symbol=validated["symbol"],
            side=validated["side"],
            order_type=validated["order_type"],
            quantity=validated["quantity"],
            price=validated["price"],
            stop_price=validated["stop_price"]
        )

        # Step 3: Parse and summarize response
        summary = {
            "order_id": raw.get("orderId"),
            "symbol": raw.get("symbol"),
            "side": raw.get("side"),
            "type": raw.get("type"),
            "status": raw.get("status"),
            "orig_qty": raw.get("origQty"),
            "executed_qty": raw.get("executedQty"),
            "avg_price": raw.get("avgPrice", raw.get("price")),
            "raw": raw
        }

        logger.info(f"Order executed: ID {summary['order_id']} | Status: {summary['status']}")
        return summary
