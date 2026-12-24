import json
import os
import gspread
import requests
import yfinance as yf
from google.oauth2.service_account import Credentials

BOT_TOKEN = os.environ["BOT_TOKEN"]
CHAT_ID = os.environ["CHAT_ID"]
SHEET_URL = os.environ["SHEET_URL"]
GCP_JSON = json.loads(os.environ["GCP_SERVICE_ACCOUNT"])

# 1. Connect to Google Sheets Database
scopes = ["https://googleapis.com"]
creds = Credentials.from_service_account_info(GCP_JSON, scopes=scopes)
gc = gspread.authorize(creds)
sheet = gc.open_by_url(SHEET_URL).worksheet("watchlist")

# Fetch all user-submitted rows: [{'user_name': 'Sam', 'ticker': 'RELIANCE.NS', 'target_price': 1250}, ...]
records = sheet.get_all_records()

def send_telegram_alert(message):
    url = "https://api.telegram.org/bot" + BOT_TOKEN + "/sendMessage"
    payload = {"chat_id": CHAT_ID, "text": message, "parse_mode": "Markdown"}
    res = requests.post(url, json=payload)
    print("Telegram reply:", res.status_code)

def check_cloud_watchlist():
    if not records:
        print("Watchlist database is currently empty.")
        return

    print(f"Scanning {len(records)} custom user alerts from Google Sheets...")
    price_cache = {}
    alerts_triggered = []

    for row in records:
        user = str(row.get("user_name", "Trader")).strip()
        ticker = str(row.get("ticker", "")).strip()
        target_price = float(row.get("target_price", 0))

        if not ticker or target_price <= 0:
            continue

        # Cache price per ticker so we don't fetch the same stock twice
        if ticker not in price_cache:
            data = yf.Ticker(ticker).history(period="1d")
            if not data.empty:
                price_cache[ticker] = round(float(data["Close"].iloc[-1]), 2)

        current_price = price_cache.get(ticker)
        if current_price is None:
            continue

        print(f"[{user}] {ticker}: ₹{current_price} (Target: ₹{target_price})")

        if current_price <= target_price:
            alerts_triggered.append(
                f"🟢 *{ticker}* hit *{user}'s* target!\n"
                f"   Current: *₹{current_price}* | Target: ₹{target_price}"
            )

    if alerts_triggered:
        report = (
            "🚨 *CUSTOM COMMUNITY NSE WATCHLIST ALERT* 🚨\n\n"
            + "\n\n".join(alerts_triggered)
            + "\n\n➕ *Add your own stock alert:*\nhttps://streamlit.app"
        )
        send_telegram_alert(report)
    else:
        print("No user targets triggered on this scan.")

if __name__ == "__main__":
    check_cloud_watchlist()
