import argparse
from binance.enums import SIDE_BUY, SIDE_SELL, ORDER_TYPE_LIMIT, TIME_IN_FORCE_GTC
from utils import client, log_info, log_error, safe_call, unique_id

def place_limit_order(symbol: str, side: str, quantity: float, price: float,
                      tif: str = TIME_IN_FORCE_GTC, leverage: int = None):
    """
    Place a limit order on Binance USDⓈ-M Futures
    """
    side = side.upper()
    if side not in (SIDE_BUY, SIDE_SELL):
        raise ValueError("side must be BUY or SELL")

    if price <= 0:
        raise ValueError("price must be > 0")

    # Optionally set leverage
    if leverage:
        try:
            safe_call(client.futures_change_leverage, symbol=symbol, leverage=int(leverage))
            log_info(f"Leverage set to {leverage}x for {symbol}")
        except Exception as e:
            log_error(f"Could not set leverage: {e}")

    params = dict(
        symbol=symbol,
        side=side,
        type=ORDER_TYPE_LIMIT,
        timeInForce=tif,  # GTC (Good Till Cancel) default
        quantity=quantity,
        price=price,
        newClientOrderId=unique_id("lim"),  # avoid duplicate order IDs
    )

    try:
        order = safe_call(client.futures_create_order, **params)
        log_info(f"✅ Limit {side} {quantity} {symbol} @ {price} | orderId={order.get('orderId')}")
        return order
    except Exception as e:
        log_error(f"❌ Limit order failed: {e}")
        return None

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Place a USDⓈ-M limit order")
    parser.add_argument("symbol", help="e.g., BTCUSDT")
    parser.add_argument("side", help="BUY or SELL")
    parser.add_argument("quantity", type=float, help="Order quantity")
    parser.add_argument("--price", type=float, required=True, help="Limit price")
    parser.add_argument("--tif", default=TIME_IN_FORCE_GTC, help="Time in Force (default GTC)")
    parser.add_argument("--leverage", type=int, default=None, help="Optional leverage")

    args = parser.parse_args()
    place_limit_order(args.symbol, args.side, args.quantity, args.price, args.tif, args.leverage)
