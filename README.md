# 台股警訊 LINE Bot

每個交易日收盤後，自動檢查關注的台股與 ETF，符合警訊規則就推播一則彙整訊息到 LINE。

> ⚠️ 本專案為個人學習與研究用途，警訊規則僅為技術練習，**不構成任何投資建議**。

## 運作方式

```
GitHub Actions 排程（週一到週五 17:23 台灣時間）
  → 從 FinMind 抓追蹤清單近 60 天的日資料
  → 套用警訊規則
  → 組成一則彙整訊息，用 LINE Messaging API 的 push message 發送
```

目前的規則：

| 規則 | 定義 |
| --- | --- |
| 爆量 | 當日成交量 > 前 20 個交易日平均成交量（不含當日）的 2 倍 |
| 收盤在 20 日均線之下 | 當日收盤價 < 20 日均線（含當日） |

資料日期與預期不符時（休市日，或資料源尚未更新），只發送「沒有新資料」的通知，不重發舊的警訊。

## 本機執行

```bash
python -m venv .venv
pip install -r requirements.txt
cp .env.example .env   # 填入 LINE_CHANNEL_ACCESS_TOKEN、LINE_USER_ID

python main.py --dry-run   # 只印出訊息，不發送
python main.py             # 發送到 LINE
```

## 開發中

- 🚧 回測報告：用事件研究法比較每條規則觸發後的報酬與隨機日，判斷哪些警訊真的有用
