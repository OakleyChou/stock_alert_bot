import pandas as pd

RULE_NAMES = {
    "rule_volume_spike": "爆量(> 20 日均量兩倍)",
    "rule_below_ma20": "收盤在 20 日均線之下"
}


def add_rules(df):
    """加上 ma20、vol_ma20 和規則欄位，回傳 df"""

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

    return df

def latest_alerts(df):
    """取每檔最新一天，回傳觸發的規則"""
    latest = df.groupby("code").tail(1)
    alerts = []
    for _, row in latest.iterrows():
        hits = [label for col, label in RULE_NAMES.items() if row[col]]
        alerts.append({
            "date": row["date"],
            "code": row["code"],
            "name": row["name"],
            "hits": hits,
        })

    return alerts

if __name__ == "__main__":
    df = pd.read_csv("data/prices.csv", dtype={"code": str}, parse_dates=["date"])
    df = add_rules(df)
    alerts = latest_alerts(df)
    print(alerts)
    # 把 alerts 印出來，效果跟現在一樣