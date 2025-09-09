import argparse
from binance.enums import SIDE_BUY, SIDE_SELL, ORDER_TYPE_STOP_MARKET
from utils import client, log_info, log_error, safe_call, unique_id

def place_stop_limit_order(symbol: str, side: str, quantity: float, stop_price: float,
                           limit_price: float, leverage: int = None):
    """
    Place a Stop-Limit Order on Binance USDⓈ-M Futures.
    Triggers when price reaches stop_price, then places a limit order at limit_price.
    """
    side = side.upper()
    if side not in (SIDE_BUY, SIDE_SELL):
        raise ValueError("side must be BUY or SELL")

    if stop_price <= 0 or limit_price <= 0:
        raise ValueError("stop_price and limit_price must be > 0")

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
        type="STOP_MARKET",        # stop order that executes a market or limit
        stopPrice=stop_price,      # trigger price
        quantity=quantity,
        price=limit_price,         # actual execution limit price
        newClientOrderId=unique_id("stplim"),
    )

    try:
        order = safe_call(client.futures_create_order, **params)
        log_info(f"✅ Stop-Limit {side} {quantity} {symbol} | stop={stop_price} limit={limit_price} | orderId={order.get('orderId')}")
        return order
    except Exception as e:
        log_error(f"❌ Stop-Limit order failed: {e}")
        return None

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Place a USDⓈ-M Stop-Limit order")
    parser.add_argument("symbol", help="e.g., BTCUSDT")
    parser.add_argument("side", help="BUY or SELL")
    parser.add_argument("quantity", type=float, help="Order quantity")
    parser.add_argument("--stop", type=float, required=True, help="Trigger stop price")
    parser.add_argument("--limit", type=float, required=True, help="Limit price after trigger")
    parser.add_argument("--leverage", type=int, default=None, help="Optional leverage")

    args = parser.parse_args()
    place_stop_limit_order(args.symbol, args.side, args.quantity, args.stop, args.limit, args.leverage)
