class ValidationError(Exception):
    """Custom exception for invalid user inputs."""
    pass


def validate_order_params(symbol, side, order_type, quantity, price=None, stop_price=None):
    """
    Validates CLI input arguments before placing an order.
    Returns sanitized inputs as a dictionary.
    """
    # 1. Symbol check
    if not symbol or not isinstance(symbol, str):
        raise ValidationError("Trading symbol is required (e.g. BTCUSDT).")
    symbol = symbol.strip().upper()

    # 2. Side check
    side = side.strip().upper() if side else ""
    if side not in ["BUY", "SELL"]:
        raise ValidationError(f"Invalid order side '{side}'. Must be BUY or SELL.")

    # 3. Order type check
    order_type = order_type.strip().upper() if order_type else ""
    if order_type not in ["MARKET", "LIMIT", "STOP_LIMIT"]:
        raise ValidationError(f"Invalid order type '{order_type}'. Must be MARKET, LIMIT, or STOP_LIMIT.")

    # 4. Quantity check
    try:
        quantity = float(quantity)
        if quantity <= 0:
            raise ValueError()
    except (ValueError, TypeError):
        raise ValidationError(f"Quantity must be a positive number. Got: '{quantity}'")

    # 5. Price check for LIMIT / STOP_LIMIT
    if order_type in ["LIMIT", "STOP_LIMIT"]:
        if price is None:
            raise ValidationError(f"--price is required for {order_type} orders.")
        try:
            price = float(price)
            if price <= 0:
                raise ValueError()
        except (ValueError, TypeError):
            raise ValidationError(f"Price must be a positive number. Got: '{price}'")
    else:
        price = None

    # 6. Stop price check for STOP_LIMIT
    if order_type == "STOP_LIMIT":
        if stop_price is None:
            raise ValidationError("--stop-price is required for STOP_LIMIT orders.")
        try:
            stop_price = float(stop_price)
            if stop_price <= 0:
                raise ValueError()
        except (ValueError, TypeError):
            raise ValidationError(f"Stop price must be a positive number. Got: '{stop_price}'")
    else:
        stop_price = None

    return {
        "symbol": symbol,
        "side": side,
        "order_type": order_type,
        "quantity": quantity,
        "price": price,
        "stop_price": stop_price,
    }
