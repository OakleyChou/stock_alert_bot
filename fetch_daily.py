import pandas as pd
import requests

from pathlib import Path

URL = "https://openapi.twse.com.tw/v1/exchangeReport/STOCK_DAY_ALL"
WATCHLIST = ["0050", "00919", "00981A", "2330"]

# 抓資料
response = requests.get(URL, timeout=30)
response.raise_for_status()  # 狀態碼不是 200 就噴錯
data = response.json()

# 轉成 DataFrame
df = pd.DataFrame(data)
df = df[df["Code"].isin(WATCHLIST)]

# 民國日期轉西元
roc_year = df["Date"].str[:3].astype(int)
month_day = df["Date"].str[3:]
df["Date"] = pd.to_datetime((roc_year+1911).astype(str) + month_day, format="%Y%m%d")

# str to num
price_cols = ["OpeningPrice", "HighestPrice", "LowestPrice", "ClosingPrice", "TradeVolume"]
for col in price_cols:
    df[col] = pd.to_numeric(df[col], errors="coerce")

df = df.rename(columns={
    "Date": "date",
    "Code": "code",
    "Name": "name",
    "OpeningPrice": "open",
    "HighestPrice": "high",
    "LowestPrice": "low",
    "ClosingPrice": "close",
    "TradeVolume": "volume",
})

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
df = df.sort_values(["date", "code"])
df.to_csv(DATA_PATH, index=False, encoding="utf-8-sig")
print(f"已存檔，共 {len(df)} 筆")