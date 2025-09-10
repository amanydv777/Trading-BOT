import argparse
import logging
from flask import Flask, request, jsonify
from colorama import Fore, Style, init

try:
    from binance.client import Client
    from binance.exceptions import BinanceAPIException, BinanceOrderException
except ImportError:
    Client = None
    BinanceAPIException = Exception
    BinanceOrderException = Exception

# -------------------------
# Logging Configuration
# -------------------------
logging.basicConfig(
    filename="trading_bot.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
)

# Initialize colorama for CLI colors
init(autoreset=True)

# -------------------------
# Mock Client for Dry Run
# -------------------------
class MockClient:
    def futures_create_order(self, **kwargs):
        return {
            "status": "FILLED",
            "symbol": kwargs.get("symbol", "BTCUSDT"),
            "side": kwargs.get("side", "BUY"),
            "type": kwargs.get("type", "MARKET"),
            "price": kwargs.get("price", None),
            "quantity": kwargs.get("quantity", 0.01),
            "orderId": 123456,
            "mock": True,
        }

# -------------------------
# Basic Trading Bot
# -------------------------
class BasicBot:
    def __init__(self, api_key, api_secret, testnet=True, mock=False):
        if mock or Client is None:
            print(Fore.YELLOW + "⚠ Using Mock Client (no real API calls)" + Style.RESET_ALL)
            logging.warning("Using Mock Client (no real API calls)")
            self.client = MockClient()
        else:
            self.client = Client(api_key, api_secret, testnet=testnet)
            logging.info("Connected to Binance Testnet API")

    def place_order(self, symbol, side, order_type, quantity, price=None):
        try:
            logging.info(
                f"Placing order: symbol={symbol}, side={side}, type={order_type}, qty={quantity}, price={price}"
            )

            if order_type == "MARKET":
                order = self.client.futures_create_order(
                    symbol=symbol, side=side, type="MARKET", quantity=quantity
                )
            elif order_type == "LIMIT":
                order = self.client.futures_create_order(
                    symbol=symbol,
                    side=side,
                    type="LIMIT",
                    timeInForce="GTC",
                    quantity=quantity,
                    price=price,
                )
            else:
                logging.warning(f"Unsupported order type: {order_type}")
                return {"error": "Unsupported order type"}

            logging.info(f"Order Success: {order}")
            return order

        except (BinanceAPIException, BinanceOrderException) as e:
            logging.error(f"API Error: {str(e)}")
            return {"error": str(e)}
        except Exception as e:
            logging.error(f"Unexpected Error: {str(e)}")
            return {"error": str(e)}

# -------------------------
# CLI Interface
# -------------------------
def cli_interface(bot):
    print(Fore.CYAN + "=== Trading Bot CLI ===" + Style.RESET_ALL)
    while True:
        try:
            symbol = input("Enter symbol (e.g., BTCUSDT): ").upper()
            side = input("Enter side (BUY/SELL): ").upper()
            order_type = input("Enter order type (MARKET/LIMIT): ").upper()
            quantity = float(input("Enter quantity: "))
            price = None
            if order_type == "LIMIT":
                price = float(input("Enter price: "))

            result = bot.place_order(symbol, side, order_type, quantity, price)
            print(Fore.GREEN + f"Order Result: {result}" + Style.RESET_ALL)

        except KeyboardInterrupt:
            print(Fore.YELLOW + "\nExiting CLI..." + Style.RESET_ALL)
            logging.info("CLI stopped by user")
            break
        except Exception as e:
            print(Fore.RED + f"Error: {str(e)}" + Style.RESET_ALL)
            logging.error(f"CLI Error: {str(e)}")

# -------------------------
# Flask UI
# -------------------------
app = Flask(__name__)
bot_instance = None

@app.route("/order", methods=["POST"])
def place_order_api():
    data = request.json
    symbol = data.get("symbol", "BTCUSDT")
    side = data.get("side", "BUY")
    order_type = data.get("type", "MARKET")
    quantity = float(data.get("quantity", 0.01))
    price = data.get("price", None)

    result = bot_instance.place_order(symbol, side, order_type, quantity, price)
    logging.info(f"Flask API Order: {result}")
    return jsonify(result)

# -------------------------
# Main
# -------------------------
if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Simplified Trading Bot")
    parser.add_argument("--mode", choices=["cli", "flask"], default="cli", help="Run mode")
    parser.add_argument("--mock", action="store_true", help="Use Mock Client (no real API calls)")
    parser.add_argument("--host", default="127.0.0.1", help="Flask host")
    parser.add_argument("--port", default=5000, type=int, help="Flask port")

    args = parser.parse_args()

    # Dummy keys (replace later with real Testnet keys)
    api_key = "DUMMY_API_KEY"
    api_secret = "DUMMY_SECRET_KEY"

    bot_instance = BasicBot(api_key, api_secret, testnet=True, mock=args.mock)

    if args.mode == "cli":
        cli_interface(bot_instance)
    else:
        app.run(host=args.host, port=args.port, debug=True)
