# Trading Bot (Binance Trading Testnet)

A simplified trading bot that can place **market** and **limit** orders on the Binance Futures Testnet.  
It supports both **CLI** (Command Line Interface) and a **Flask-based UI**, with logging enabled for all trades.  

1.Works with **real Testnet API keys**  
2.Can also run in **Mock Mode** (no API needed) for offline testing  
3.Logs all actions to `trading_bot.log`

---

## Features
- Place **Market** and **Limit** orders
- Supports **BUY** and **SELL** sides
- **CLI Mode** for interactive trading
- **Flask UI** (`/order` endpoint) for API-based trading
- **Mock Mode** → Test without Binance API keys
- **Logging** of all orders, responses, and errors

---

## Requirements

- Python
- Install dependencies:
  ```bash
  python -m pip install python-binance
