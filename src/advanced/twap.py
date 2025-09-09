import argparse
import time
from binance.enums import SIDE_BUY, SIDE_SELL, ORDER_TYPE_MARKET
from utils import client, log_info, log_error, safe_call, unique_id

def place_twap_order(symbol: str, side: str, total_qty: float, parts: int, interval: int, leverage: int = None):
    """
    Place a TWAP (Time-Weighted Average Price) order.
    Splits a large order into smaller market orders executed over time.
    
    Args:
        symbol (str): Trading pair, e.g., BTCUSDT
        side (str): BUY or SELL
        total_qty (float): Total quantity to trade
        parts (int): How many chunks to split into
        interval (int): Seconds between each chunk
        leverage (int, optional): Futures leverage
    """
    side = side.upper()
    if side not in (SIDE_BUY, SIDE_SELL):
        raise ValueError("side must be BUY or SELL")
    if total_qty <= 0 or parts <= 0:
        raise ValueError("total_qty and parts must be > 0")

    qty_per_order = round(total_qty / parts, 6)  # round to avoid precision issues

    if leverage:
        try:
            safe_call(client.futures_change_leverage, symbol=symbol, leverage=int(leverage))
            log_info(f"Leverage set to {leverage}x for {symbol}")
        except Exception as e:
            log_error(f"Could not set leverage: {e}")

    log_info(f"🚀 Starting TWAP: {total_qty} {symbol} split into {parts} orders of {qty_per_order} every {interval}s")

    orders = []
    for i in range(parts):
        try:
            params = dict(
                symbol=symbol,
                side=side,
                type=ORDER_TYPE_MARKET,
                quantity=qty_per_order,
                newClientOrderId=unique_id("twap"),
            )
            order = safe_call(client.futures_create_order, **params)
            log_info(f"✅ TWAP part {i+1}/{parts}: {side} {qty_per_order} {symbol} | orderId={order.get('orderId')}")
            orders.append(order)
        except Exception as e:
            log_error(f"❌ TWAP part {i+1} failed: {e}")
        if i < parts - 1:  # wait between chunks
            time.sleep(interval)

    log_info("🎯 TWAP strategy completed")
    return orders

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Place a USDⓈ-M TWAP order")
    parser.add_argument("symbol", help="e.g., BTCUSDT")
    parser.add_argument("side", help="BUY or SELL")
    parser.add_argument("quantity", type=float, help="Total order quantity")
    parser.add_argument("--parts", type=int, default=5, help="Number of chunks (default 5)")
    parser.add_argument("--interval", type=int, default=10, help="Seconds between orders (default 10s)")
    parser.add_argument("--leverage", type=int, default=None, help="Optional leverage")

    args = parser.parse_args()
    place_twap_order(args.symbol, args.side, args.quantity, args.parts, args.interval, args.leverage)
