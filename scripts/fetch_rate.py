"""네이버(하나은행 고시) 위안 환율을 받아 rate.json으로 저장. GitHub Actions에서 실행."""
import json
import urllib.request
from datetime import datetime, timezone, timedelta
from pathlib import Path

URL = "https://api.stock.naver.com/marketindex/exchange/FX_CNYKRW/prices?page=1&pageSize=1"
OUT = Path(__file__).resolve().parent.parent / "rate.json"

req = urllib.request.Request(URL, headers={"User-Agent": "Mozilla/5.0"})
with urllib.request.urlopen(req, timeout=20) as r:
    row = json.load(r)[0]

cash_buy = float(row["cashBuyValue"])
if not 100 < cash_buy < 400:  # 이상값이면 기존 파일 유지
    raise SystemExit(f"비정상 환율: {cash_buy}")

data = {
    "cashBuy": cash_buy,
    "base": float(row["closePrice"]),
    "date": row["localTradedAt"],
    "updatedAt": datetime.now(timezone(timedelta(hours=9))).strftime("%Y-%m-%d %H:%M"),
}
old = json.loads(OUT.read_text()) if OUT.exists() else {}
if {k: old.get(k) for k in ("cashBuy", "base", "date")} != {k: data[k] for k in ("cashBuy", "base", "date")}:
    OUT.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n")
    print("updated", data)
else:
    print("no change")
