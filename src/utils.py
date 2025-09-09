import os
import time
import uuid
import logging
from typing import Callable, Any, Dict
from dotenv import load_dotenv
from binance.client import Client
from binance.exceptions import BinanceAPIException, BinanceRequestException

load_dotenv()

API_KEY = os.getenv("BINANCE_API_KEY")
API_SECRET = os.getenv("BINANCE_API_SECRET")
USE_TESTNET = os.getenv("USE_TESTNET", "true").lower() == "true"

# Initialize Binance USDⓈ-M Futures client
client = Client(API_KEY, API_SECRET, testnet=USE_TESTNET)

# Logging
logging.basicConfig(
    filename="bot.log",
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
)

def log_info(msg: str):
    logging.info(msg)
    print(msg)

def log_error(msg: str):
    logging.error(msg)
    print(msg)

def unique_id(prefix: str = "bot") -> str:
    """Generate a unique newClientOrderId to avoid -4116 duplicates."""
    return f"{prefix}_{int(time.time()*1000)}_{uuid.uuid4().hex[:8]}"

def explain_api_error(e: BinanceAPIException) -> str:
    """Human-readable hints for common/2024–2025 changes."""
    code = getattr(e, "code", None)
    if code == -4109:
        return ("This Futures account is inactive (archived). "
                "➡️ Activate it by transferring any amount to your USDⓈ-M Futures wallet, then retry.")
    if code == -4116:
        return ("ClientOrderId is duplicated. "
                "➡️ Use a fresh newClientOrderId (the bot now generates unique IDs automatically).")
    if code == -4117:
        return ("Stop order is currently triggering. "
                "➡️ Retry shortly; the bot will backoff and retry.")
    if code == -21015:
        return ("Endpoint is gone (e.g., BFUSD mint/redeem deprecated). ➡️ Use Binance Earn instead.")
    return str(e)

def safe_call(fn: Callable, *args, **kwargs) -> Any:
    """Wrap Binance calls with targeted retries for transient conditions."""
    retries = kwargs.pop("_retries", 2)
    base_delay = kwargs.pop("_base_delay", 0.75)

    for attempt in range(retries + 1):
        try:
            return fn(*args, **kwargs)
        except BinanceAPIException as e:
            hint = explain_api_error(e)
            log_error(f"BinanceAPIException(code={e.code}): {hint}")
            # Backoff for known transient cases
            if getattr(e, "code", None) in (-4117,):
                if attempt < retries:
                    time.sleep(base_delay * (2 ** attempt))
                    continue
            raise
        except BinanceRequestException as e:
            log_error(f"Network/Request error: {e}")
            if attempt < retries:
                time.sleep(base_delay * (2 ** attempt))
                continue
            raise
        except Exception as e:
            log_error(f"Unexpected error: {e}")
            raise

def test_connection():
    try:
        t = safe_call(client.futures_ping)
        log_info("✅ Connected to Binance USDⓈ-M Futures (testnet=%s)" % USE_TESTNET)
    except Exception:
        log_error("❌ Connection check failed")

if __name__ == "__main__":
    test_connection()
