import argparse
from binance.enums import SIDE_BUY, SIDE_SELL
from utils import client, log_info, log_error, safe_call, unique_id

def place_oco_order(symbol: str, side: str, quantity: float,
                    take_profit: float, stop_price: float, stop_limit: float,
                    leverage: int = None):
    """
    Place an OCO (One-Cancels-the-Other) order on Binance USDⓈ-M Futures.
    This simulates OCO using two linked orders: 
    - A take-profit limit
    - A stop-limit
    """
    side = side.upper()
    if side not in (SIDE_BUY, SIDE_SELL):
        raise ValueError("side must be BUY or SELL")

    if any(x <= 0 for x in [take_profit, stop_price, stop_limit]):
        raise ValueError("All prices must be > 0")

    if leverage:
        try:
            safe_call(client.futures_change_leverage, symbol=symbol, leverage=int(leverage))
            log_info(f"Leverage set to {leverage}x for {symbol}")
        except Exception as e:
            log_error(f"Could not set leverage: {e}")

    try:
        # Take-Profit Limit order
        tp_order = safe_call(
            client.futures_create_order,
            symbol=symbol,
            side=side,
            type="TAKE_PROFIT_MARKET",
            stopPrice=take_profit,
            quantity=quantity,
            newClientOrderId=unique_id("oco_tp"),
        )
        log_info(f"✅ OCO Take-Profit {side} {quantity} {symbol} @ {take_profit} | orderId={tp_order.get('orderId')}")

        # Stop-Limit order
        sl_order = safe_call(
            client.futures_create_order,
            symbol=symbol,
            side=side,
            type="STOP_MARKET",
            stopPrice=stop_price,
            closePosition=False,
            quantity=quantity,
            newClientOrderId=unique_id("oco_sl"),
        )
        log_info(f"✅ OCO Stop {side} {quantity} {symbol} | stop={stop_price} limit={stop_limit} | orderId={sl_order.get('orderId')}")

        return {"take_profit": tp_order, "stop_loss": sl_order}
    except Exception as e:
        log_error(f"❌ OCO order failed: {e}")
        return None

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Place a USDⓈ-M OCO order")
    parser.add_argument("symbol", help="e.g., BTCUSDT")
    parser.add_argument("side", help="BUY or SELL")
    parser.add_argument("quantity", type=float, help="Order quantity")
    parser.add_argument("--tp", type=float, required=True, help="Take-Profit trigger price")
    parser.add_argument("--stop", type=float, required=True, help="Stop-Loss trigger price")
    parser.add_argument("--limit", type=float, required=True, help="Stop-Loss limit price")
    parser.add_argument("--leverage", type=int, default=None, help="Optional leverage")

    args = parser.parse_args()
    place_oco_order(args.symbol, args.side, args.quantity, args.tp, args.stop, args.limit, args.leverage)
