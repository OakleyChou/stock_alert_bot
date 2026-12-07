import os
import requests
from dotenv import load_dotenv

load_dotenv()

token = os.getenv("LINE_CHANNEL_ACCESS_TOKEN")
user_id = os.getenv("LINE_USER_ID")

url = "https://api.line.me/v2/bot/message/push"

headers = {
    "Authorization": f"Bearer {token}",
    "Content-Type": "application/json",
}

body = {
    "to": user_id,
    "messages": [
        {"type": "text", "text": "first text"},
    ],
}

response = requests.post(url, headers=headers, json=body, timeout=10)

print("狀態碼: ", response.status_code)
print("回應內容: ", response.text)