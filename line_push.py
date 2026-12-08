import os
import requests
from dotenv import load_dotenv

load_dotenv()

token = os.getenv("LINE_CHANNEL_ACCESS_TOKEN")
user_id = os.getenv("LINE_USER_ID")
if not token or not user_id:
    raise RuntimeError("找不到 LINE_CHANNEL_ACCESS_TOKEN 或 LINE_USER_ID，請檢查 .env")

url = "https://api.line.me/v2/bot/message/push"

def push_message(text):
    """把 text 用 push message 發給自己"""

    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
    }

    body = {
        "to": user_id,
        "messages": [
            {"type": "text", "text": text},
        ],
    }

    response = requests.post(url, headers=headers, json=body, timeout=10)
    response.raise_for_status()

    return response

if __name__ == "__main__":
    text = 'test'
    response = push_message(text)
    print("狀態碼: ", response.status_code)
    print("回應內容: ", response.text)