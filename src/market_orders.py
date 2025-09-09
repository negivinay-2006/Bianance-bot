import argparse
from binance.enums import SIDE_BUY, SIDE_SELL, ORDER_TYPE_MARKET
from utils import client, log_info, log_error, safe_call, unique_id

def place_market_order(symbol: str, side: str, quantity: float, leverage: int = None):
    """
    Place a market order on Binance USDⓈ-M Futures
    """
    side = side.upper()
    if side not in (SIDE_BUY, SIDE_SELL):
        raise ValueError("side must be BUY or SELL")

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
        type=ORDER_TYPE_MARKET,
        quantity=quantity,
        newClientOrderId=unique_id("mkt"),  # unique ID to avoid duplication
    )

    try:
        order = safe_call(client.futures_create_order, **params)
        log_info(f"✅ Market {side} {quantity} {symbol} | orderId={order.get('orderId')}")
        return order
    except Exception as e:
        log_error(f"❌ Market order failed: {e}")
        return None

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Place a USDⓈ-M market order")
    parser.add_argument("symbol", help="e.g., BTCUSDT")
    parser.add_argument("side", help="BUY or SELL")
    parser.add_argument("quantity", type=float, help="Order quantity")
    parser.add_argument("--leverage", type=int, default=None, help="Optional leverage")

    args = parser.parse_args()
    place_market_order(args.symbol, args.side, args.quantity, args.leverage)
