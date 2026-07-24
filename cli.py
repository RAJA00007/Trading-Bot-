import argparse
import sys
import random
from colorama import init, Fore, Style

from bot.client import BinanceFuturesClient, BinanceAPIError
from bot.orders import OrderService
from bot.validators import ValidationError
from bot.logging_config import logger

init(autoreset=True)


def print_card(title, data):
    """Prints a styled text summary block in terminal."""
    print(f"\n{Fore.CYAN}--- {title} ---{Style.RESET_ALL}")
    for key, val in data.items():
        if val is not None:
            print(f"  {Fore.WHITE}{key:<15}:{Style.RESET_ALL} {val}")
    print(f"{Fore.CYAN}-------------------------{Style.RESET_ALL}\n")


def mock_order(symbol, side, order_type, quantity, price=None, stop_price=None):
    """Simulates an order execution for testing CLI and logging without live API keys."""
    order_id = random.randint(1000000000, 9999999999)
    status = "FILLED" if order_type.upper() == "MARKET" else "NEW"
    executed_qty = quantity if status == "FILLED" else 0.0
    avg_price = price if price is not None else 65420.50

    logger.info(f"[MOCK DEMO] Simulated order: {side} {quantity} {symbol} @ {order_type}")

    return {
        "order_id": order_id,
        "symbol": symbol.upper(),
        "side": side.upper(),
        "type": order_type.upper(),
        "status": status,
        "orig_qty": quantity,
        "executed_qty": executed_qty,
        "avg_price": avg_price,
        "raw": {"mock": True}
    }


def main():
    parser = argparse.ArgumentParser(description="Simplified Trading Bot for Binance Futures Testnet")

    parser.add_argument("--symbol", "-s", type=str, help="Trading pair symbol (e.g. BTCUSDT)")
    parser.add_argument("--side", "-d", type=str, choices=["BUY", "SELL", "buy", "sell"], help="Order side (BUY or SELL)")
    parser.add_argument("--type", "-t", type=str, choices=["MARKET", "LIMIT", "STOP_LIMIT", "market", "limit", "stop_limit"], help="Order type (MARKET, LIMIT, STOP_LIMIT)")
    parser.add_argument("--quantity", "-q", type=float, help="Order quantity")
    parser.add_argument("--price", "-p", type=float, help="Limit price (required for LIMIT / STOP_LIMIT)")
    parser.add_argument("--stop-price", "-sp", type=float, help="Trigger price (required for STOP_LIMIT)")
    parser.add_argument("--test-connection", action="store_true", help="Test connection to Binance Futures Testnet")
    parser.add_argument("--mock-demo", action="store_true", help="Run simulated order execution without needing API keys")

    args = parser.parse_args()

    print(f"\n{Fore.YELLOW}{Style.BRIGHT}=== BINANCE FUTURES TRADING BOT ==={Style.RESET_ALL}")

    # Handle --test-connection
    if args.test_connection:
        print("Testing connection to Binance Futures Testnet...")
        client = BinanceFuturesClient()
        if client.ping():
            print(f"{Fore.GREEN}Connection successful! Testnet server is online.{Style.RESET_ALL}\n")
        else:
            print(f"{Fore.RED}Connection failed. Could not reach Binance Testnet.{Style.RESET_ALL}\n")
        return

    # Check required CLI parameters
    if not (args.symbol and args.side and args.type and args.quantity is not None):
        print(f"{Fore.RED}Error: Missing required CLI arguments.{Style.RESET_ALL}")
        print("Usage examples:")
        print("  python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001 --mock-demo")
        print("  python cli.py --symbol ETHUSDT --side SELL --type LIMIT --quantity 0.05 --price 3500.0 --mock-demo")
        sys.exit(1)

    # Print Request Summary
    print_card("ORDER REQUEST SUMMARY", {
        "Symbol": args.symbol.upper(),
        "Side": args.side.upper(),
        "Type": args.type.upper(),
        "Quantity": args.quantity,
        "Price": args.price,
        "Stop Price": args.stop_price
    })

    # Execute Order
    try:
        if args.mock_demo:
            print(f"{Fore.MAGENTA}[Running in Mock Demo Mode]{Style.RESET_ALL}")
            res = mock_order(
                symbol=args.symbol,
                side=args.side,
                order_type=args.type,
                quantity=args.quantity,
                price=args.price,
                stop_price=args.stop_price
            )
        else:
            service = OrderService()
            res = service.place_order(
                symbol=args.symbol,
                side=args.side,
                order_type=args.type,
                quantity=args.quantity,
                price=args.price,
                stop_price=args.stop_price
            )

        # Print Response Details
        print_card("ORDER RESPONSE DETAILS", {
            "Order ID": res["order_id"],
            "Status": res["status"],
            "Symbol": res["symbol"],
            "Side": res["side"],
            "Type": res["type"],
            "Executed Qty": f"{res['executed_qty']} / {res['orig_qty']}",
            "Avg Price": res["avg_price"]
        })

        print(f"{Fore.GREEN}Order executed successfully! Log saved to 'trading_bot.log'.{Style.RESET_ALL}\n")

    except ValidationError as ve:
        print(f"{Fore.RED}[Validation Error] {ve}{Style.RESET_ALL}\n")
        sys.exit(1)
    except BinanceAPIError as ae:
        print(f"{Fore.RED}[API Error] {ae}{Style.RESET_ALL}\n")
        sys.exit(1)
    except Exception as e:
        print(f"{Fore.RED}[Error] {e}{Style.RESET_ALL}\n")
        sys.exit(1)


if __name__ == "__main__":
    main()
