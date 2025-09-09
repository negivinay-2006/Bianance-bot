import streamlit as st
from market_orders import place_market_order
from advanced.grid_startagy import place_grid_orders
from advanced.twap import place_twap_order
from advanced.oco import place_oco_order
from advanced.stop_limit import place_stop_limit_order

st.title("Binance Futures Bot UI")

strategy = st.selectbox("Choose Strategy", ["Market", "Limit", "Grid", "TWAP", "OCO", "Stop-Limit"])

symbol = st.text_input("Symbol (e.g., BTCUSDT)")
side = st.selectbox("Side", ["BUY", "SELL"])
quantity = st.number_input("Quantity", min_value=0.000001, format="%.6f")
leverage = st.number_input("Leverage (optional)", min_value=1, step=1, value=1)

if strategy == "Market":
    if st.button("Place Market Order"):
        place_market_order(symbol, side, quantity, leverage)

elif strategy == "Grid":
    lower = st.number_input("Lower Price")
    upper = st.number_input("Upper Price")
    grids = st.number_input("Grid Levels", min_value=2, step=1)
    if st.button("Place Grid Order"):
        place_grid_orders(symbol, lower, upper, grids, quantity, leverage)

elif strategy == "TWAP":
    parts = st.number_input("Parts", min_value=1, step=1)
    interval = st.number_input("Interval (sec)", min_value=1, step=1)
    if st.button("Place TWAP Order"):
        place_twap_order(symbol, side, quantity, parts, interval, leverage)

elif strategy == "OCO":
    tp = st.number_input("Take-Profit Price")
    stop = st.number_input("Stop Price")
    limit = st.number_input("Stop-Limit Price")
    if st.button("Place OCO Order"):
        place_oco_order(symbol, side, quantity, tp, stop, limit, leverage)

elif strategy == "Stop-Limit":
    stop = st.number_input("Stop Price")
    limit = st.number_input("Limit Price")
    if st.button("Place Stop-Limit Order"):
        place_stop_limit_order(symbol, side, quantity, stop, limit, leverage)
