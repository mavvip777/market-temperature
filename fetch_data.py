import json
from datetime import datetime, timezone, timedelta
import yfinance as yf

# 감시할 11개 핵심 ETF 리스트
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

# 매크로 리스크 지표 3종
MACRO_TICKERS = [
    {"symbol": "^VIX", "key": "VIX", "name": "VIX 공포지수", "unit": ""},
    {"symbol": "^TNX", "key": "US10Y", "name": "미 국채 10년물", "unit": "%"},
    {"symbol": "KRW=X", "key": "USDKRW", "name": "원/달러 환율", "unit": "원"},
]

def fetch_all():
    kst = timezone(timedelta(hours=9))
    result = {
        "updated_at": datetime.now(kst).strftime("%Y-%m-%d %H:%M KST"),
        "macro": {},
        "assets": {}
    }

    # 1. 매크로 지표 수집
    for m in MACRO_TICKERS:
        try:
            df = yf.Ticker(m["symbol"]).history(period="1mo", interval="1d").dropna(subset=["Close"])
            if len(df) >= 2:
                last_val = round(float(df["Close"].iloc[-1]), 2)
                prev_val = round(float(df["Close"].iloc[-2]), 2)
                change_pct = round(((last_val - prev_val) / prev_val) * 100, 2) if prev_val else 0.0
                result["macro"][m["key"]] = {
                    "name": m["name"],
                    "unit": m["unit"],
                    "value": last_val,
                    "changePct": change_pct,
                    "date": df.index[-1].strftime("%Y-%m-%d")
                }
                print(f"[매크로 성공] {m['key']}: {last_val}")
        except Exception as e:
            print(f"[매크로 실패] {m['key']}: {e}")

    # 2. 11개 ETF 6개월 일봉 수집
    for item in TICKERS:
        sym = item["symbol"]
        try:
            df = yf.Ticker(sym).history(period="6mo", interval="1d").dropna(subset=["Close"])
            candles = []
            prev_close = None
            for date, row in df.iterrows():
                close_val = round(float(row["Close"]), 2)
                change_pct = round(((close_val - prev_close) / prev_close) * 100, 2) if prev_close else 0.0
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
            print(f"[ETF 성공] {sym}: {len(candles)}일치")
        except Exception as e:
            print(f"[ETF 실패] {sym}: {e}")

    with open("data.json", "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)

if __name__ == "__main__":
    fetch_all()
