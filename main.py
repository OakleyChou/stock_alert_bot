import argparse

from fetch_daily import WATCHLIST, fetch_watchlist, save_prices
from rules import add_rules, latest_alerts
from line_push import push_message
from datetime import datetime, timedelta, timezone

# 台灣時區 UTC+8
TAIPEI = timezone(timedelta(hours=8))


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
    parser = argparse.ArgumentParser()
    parser.add_argument("--dry-run", action="store_true", help="只印出訊息，不發送 LINE")
    parser.add_argument("--fake-tomorrow", action="store_true", help="假裝今天是明天，測試「沒有新資料」")
    args = parser.parse_args()

    df = fetch_watchlist(WATCHLIST)
    df = save_prices(df)
    df = add_rules(df)
    alerts = latest_alerts(df)
    today = datetime.now(TAIPEI).date()
    if args.fake_tomorrow:
        today += timedelta(days=1)
    latest_date = max(a['date'] for a in alerts).date()
    if latest_date == today:
        text = build_message(alerts)
    else:
        text = (
            f"今日: {today} 沒有新資料\n"
            f"最新資料日期: {latest_date}"
        )
    print(text)
    if not args.dry_run:
        push_message(text)


if __name__ == "__main__":
    main()