import pandas as pd
import requests

from datetime import date, timedelta
from pathlib import Path

URL = "https://api.finmindtrade.com/api/v4/data"

WATCHLIST = ["0050","00919", "00981A", "2330"]


def get_finmind(params):
    """呼叫 FinMind API，檢查HTTP & JSON兩層狀態，回傳 data"""
    response = requests.get(URL, params=params, timeout=30)
    response.raise_for_status() # 第一層 HTTP 狀態碼
    payload = response.json()

    # 第二層: FinMind 出錯時 HTTP 可能還是 200，錯誤寫在 JSON 裡
    if payload.get("status") != 200:
        raise RuntimeError(f"FinMind 回傳錯誤 ({params}): {payload.get('msg')}")

    return payload["data"]

def fetch_names(codes):
    """抓取股票代號對應名稱，回傳{代號: 名稱}"""
    info = pd.DataFrame(get_finmind({"dataset": "TaiwanStockInfo"}))
    # 去重覆(同一檔可能隸屬多個產業類別)
    info = info[info["stock_id"].isin(codes)].drop_duplicates(subset="stock_id")

    return dict(zip(info["stock_id"], info["stock_name"]))


def fetch_history(code, start_date):
    """抓一檔股票從 start_date 到最新的日資料"""
    df = pd.DataFrame(get_finmind({
        "dataset": "TaiwanStockPrice",
        "data_id": code,
        "start_date": start_date,
    }))
    # 代號打錯時 FinMind 不會報錯，只會給空資料
    if df.empty:
        raise RuntimeError(f"{code} 沒有資料，請確認代號是否正確")

    df = df.rename(columns={
        "stock_id": "code",
        "max": "high",
        "min": "low",
        "Trading_Volume": "volume",
    })
    df["date"] = pd.to_datetime(df["date"])
    return df[["date", "code", "open", "high", "low", "close", "volume"]]


# 往回抓 60 個日曆天，確保至少有 20 個交易日
start_date = (date.today() - timedelta(days=60)).isoformat()

frames = [fetch_history(code, start_date) for code in WATCHLIST]
df = pd.concat(frames, ignore_index=True)

# 補上名稱，查不到就用代號代替
names = fetch_names(WATCHLIST)
df["name"] = df["code"].map(names).fillna(df["code"])
df = df[["date", "code", "name", "open", "high", "low", "close", "volume"]]

print(df)
print(df.dtypes)
print(df.isna().sum())  # 每一欄有幾個空值

# 存檔：同一天同一檔重複抓，只保留最新一筆
DATA_PATH = Path("data/prices.csv")
DATA_PATH.parent.mkdir(exist_ok=True)

if DATA_PATH.exists():
    old = pd.read_csv(DATA_PATH, dtype={"code": str}, parse_dates=["date"])
    df = pd.concat([old, df])

df = df.drop_duplicates(subset=["date", "code"], keep="last")
df = df.sort_values(["code", "date"])
df.to_csv(DATA_PATH, index=False, encoding="utf-8-sig")
print(f"已存檔，共 {len(df)} 筆")