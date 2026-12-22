import os
import requests
import yfinance as yf

BOT_TOKEN = os.environ["BOT_TOKEN"]
CHAT_ID = os.environ["CHAT_ID"]

# Your NSE Watchlist: "TICKER": TARGET_BUY_PRICE_IN_INR
WATCHLIST = {
    "RELIANCE.NS": 1350.00,
    "TCS.NS": 4100.00,
    "INFY.NS": 1900.00,
    "ETERNAL.NS": 260.00,
    "TMPV.NS": 800.00,
}

def send_telegram_alert(message):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    payload = {"chat_id": CHAT_ID, "text": message, "parse_mode": "Markdown"}
    requests.post(url, json=payload)

def check_stocks():
    print("Scanning live NSE prices...")
    alerts_triggered = []

    for ticker, target_price in WATCHLIST.items():
        stock = yf.Ticker(ticker)
        # Get the latest 1-minute or daily closing price
        data = stock.history(period="1d")
        if data.empty:
            continue

        current_price = round(float(data["Close"].iloc[-1]), 2)
        print(f"{ticker}: ₹{current_price} (Target: ₹{target_price})")

        if current_price <= target_price:
            alerts_triggered.append(
                f"🟢 *{ticker}* hit buy zone!\n"
                f"   Current: *₹{current_price}* | Target: ₹{target_price}"
            )

    if alerts_triggered:
        report = "🚨 *NSE TARGET BUY ALERT* 🚨\n\n" + "\n\n".join(alerts_triggered)
        send_telegram_alert(report)
        print("Alert sent to Telegram!")
    else:
        print("No stocks hit target buy prices right now.")

if __name__ == "__main__":
    check_stocks()
