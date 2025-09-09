import argparse
from binance.enums import SIDE_BUY, SIDE_SELL, ORDER_TYPE_LIMIT, TIME_IN_FORCE_GTC
from utils import client, log_info, log_error, safe_call, unique_id

def place_grid_orders(symbol: str, lower_price: float, upper_price: float, grids: int,
                      quantity: float, leverage: int = None):
    """
    Place Grid Trading orders: multiple BUY & SELL limit orders between a price range.
    
    Args:
        symbol (str): Trading pair, e.g., BTCUSDT
        lower_price (float): Lowest price in grid
        upper_price (float): Highest price in grid
        grids (int): Number of grid levels
        quantity (float): Quantity per order
        leverage (int, optional): Futures leverage
    """
    if lower_price >= upper_price:
        raise ValueError("lower_price must be < upper_price")
    if grids < 2:
        raise ValueError("grids must be at least 2")

    if leverage:
        try:
            safe_call(client.futures_change_leverage, symbol=symbol, leverage=int(leverage))
            log_info(f"Leverage set to {leverage}x for {symbol}")
        except Exception as e:
            log_error(f"Could not set leverage: {e}")

    step = (upper_price - lower_price) / grids
    orders = []

    log_info(f"📈 Starting Grid Strategy {symbol}: {grids} levels from {lower_price} to {upper_price}")

    for i in range(grids + 1):
        price = round(lower_price + i * step, 2)

        # Alternate: Buy below mid-price, Sell above mid-price
        side = SIDE_BUY if price < (lower_price + upper_price) / 2 else SIDE_SELL

        params = dict(
            symbol=symbol,
            side=side,
            type=ORDER_TYPE_LIMIT,
            timeInForce=TIME_IN_FORCE_GTC,
            quantity=quantity,
            price=price,
            newClientOrderId=unique_id("grid"),
        )

        try:
            order = safe_call(client.futures_create_order, **params)
            log_info(f"✅ Grid {side} {quantity} {symbol} @ {price} | orderId={order.get('orderId')}")
            orders.append(order)
        except Exception as e:
            log_error(f"❌ Grid order at {price} failed: {e}")

    log_info("🎯 Grid Strategy orders placed")
    return orders

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Place a USDⓈ-M Grid Strategy")
    parser.add_argument("symbol", help="e.g., BTCUSDT")
    parser.add_argument("lower", type=float, help="Lower price range")
    parser.add_argument("upper", type=float, help="Upper price range")
    parser.add_argument("grids", type=int, help="Number of grids")
    parser.add_argument("quantity", type=float, help="Quantity per order")
    parser.add_argument("--leverage", type=int, default=None, help="Optional leverage")

    args = parser.parse_args()
    place_grid_orders(args.symbol, args.lower, args.upper, args.grids, args.quantity, args.leverage)
