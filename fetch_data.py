import json
from datetime import datetime, timezone, timedelta
import yfinance as yf

# 감시할 11개 ETF 리스트
TICKERS = [
    {"symbol": "SOXX", "name": "SOXX (미국 반도체)", "currency": "USD"},
    {"symbol": "QQQ", "name": "QQQ (나스닥 100)", "currency": "USD"},
    {"symbol": "IBIT", "name": "IBIT (비트코인 현물)", "currency": "USD"},
    {"symbol": "ETHA", "name": "ETHA (이더리움 현물)", "currency": "USD"},
    {"symbol": "GLD", "name": "GLD (금 현물)", "currency": "USD"},
    {"symbol": "069500.KS", "name": "KODEX 200", "currency": "KRW"},
    {"symbol": "229200.KS", "name": "KODEX 코스닥150", "currency": "KRW"},
    {"symbol": "TLT", "name": "TLT (미 국채 20년+)", "currency": "USD"},
    {"symbol": "SLV", "name": "SLV (은 현물)", "currency": "USD"},
    {"symbol": "USO", "name": "USO (WTI 원유)", "currency": "USD"},
    {"symbol": "EWY", "name": "EWY (MSCI 한국)", "currency": "USD"},
]

def fetch_all():
    kst = timezone(timedelta(hours=9))
    result = {
        "updated_at": datetime.now(kst).strftime("%Y-%m-%d %H:%M KST"),
        "assets": {}
    }

    for item in TICKERS:
        sym = item["symbol"]
        try:
            ticker = yf.Ticker(sym)
            df = ticker.history(period="6mo", interval="1d")
            df = df.dropna(subset=["Close"])

            candles = []
            prev_close = None
            for date, row in df.iterrows():
                close_val = round(float(row["Close"]), 2)
                change_pct = 0.0
                if prev_close and prev_close > 0:
                    change_pct = round(((close_val - prev_close) / prev_close) * 100, 2)

                candles.append({
                    "date": date.strftime("%Y-%m-%d"),
                    "open": round(float(row["Open"]), 2),
                    "high": round(float(row["High"]), 2),
                    "low": round(float(row["Low"]), 2),
                    "close": close_val,
                    "volume": int(row["Volume"]),
                    "changePct": change_pct
                })
                prev_close = close_val

            result["assets"][sym] = {
                "name": item["name"],
                "currency": item["currency"],
                "candles": candles
            }
            print(f"[성공] {sym}: {len(candles)}일치 데이터 수집 완료")

        except Exception as e:
            print(f"[실패] {sym}: {e}")

    with open("data.json", "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)

if __name__ == "__main__":
    fetch_all()
