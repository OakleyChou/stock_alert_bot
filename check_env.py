import os
from dotenv import load_dotenv

load_dotenv()  # 讀取 .env，放進環境變數

token = os.getenv("LINE_CHANNEL_ACCESS_TOKEN")
user_id = os.getenv("LINE_USER_ID")

# 只檢查格式，不列出內容
print("token 有值:", bool(token))
print("token 長度:", len(token) if token else 0)
print("token 前後沒有空白:", token == token.strip() if token else False)
print("user_id 開頭是 U:", user_id.startswith("U") if user_id else False)
print("user_id 長度:", len(user_id) if user_id else 0)