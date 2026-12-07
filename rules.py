import pandas as pd

df = pd.read_csv("data/prices.csv", dtype={"code": str}, parse_dates=["date"])
df = df.sort_values(["code", "date"])

g = df.groupby("code")

# 20 日均線(包含今天)(與看盤軟體的 20MA 一致)
df["ma20"] = g["close"].transform(lambda s: s.rolling(20).mean())

# 20 日均量(不包含今天)(基準不應包含被比較的那天)
df["vol_ma20"] = g["volume"].transform(lambda s: s.shift(1).rolling(20).mean())

# 規則 1：成交量 > 20 日均量（不含今天）的 2 倍
df["rule_volume_spike"] = df["volume"] > df["vol_ma20"] * 2

# 規則 2：收盤價在 20 日均線下方（狀態，不是「跌破」那天的事件）
df["rule_below_ma20"] = df["close"] < df["ma20"]

RULE_NAMES = {
    "rule_volume_spike": "爆量(> 20 日均量兩倍)",
    "rule_below_ma20": "收盤在 20 日均線之下"
}

latest = df.groupby("code").tail(1)

for _, row in latest.iterrows():
    hits = [label for col, label in RULE_NAMES.items() if row[col]]
    if hits:
        print(f"{row['date'].date()} {row['code']} {row['name']} : {'、'.join(hits)}")

    else:
        print(f"{row['date'].date()} {row['code']} {row['name']} : 無")
# print(latest[["date", "code", "name", "close", "ma20", "volume", "vol_ma20"]])