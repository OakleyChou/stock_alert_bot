from fetch_daily import WATCHLIST, fetch_watchlist, save_prices
from rules import add_rules, latest_alerts
from line_push import push_message


def build_message(alerts):
    """把 alerts 組成一則 LINE 訊息文字"""
    lines = []
    # 日期
    lines.append(f"{alerts[0]['date'].date()}")
    
    # 篩出有觸發警訊的標的
    triggered = [w for w in alerts if w['hits']]

    if triggered:
        for w in triggered:
            lines.append("")
            lines.append(f"⚠️ {w['code']} {w['name']}")
            for hit in w['hits']:
                lines.append(f"・{hit}")
    else:
        lines.append("")
        lines.append("今日無警訊")

    return "\n".join(lines)
    


def main():
    df = fetch_watchlist(WATCHLIST)
    df = save_prices(df)
    df = add_rules(df)
    alerts = latest_alerts(df)

    text = build_message(alerts)
    print(text)
    push_message(text)  #   ← 先註解掉，確認訊息內容沒問題再打開


if __name__ == "__main__":
    main()