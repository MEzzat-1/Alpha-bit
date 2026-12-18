import os
import re
import requests

BOT_TOKEN = os.environ.get("BOT_TOKEN")
CHAT_ID = os.environ.get("CHAT_ID")

TG_CHANNEL_URL = "https://" + "t.me/s/binance_announcements"
STATE_FILE = "last_id.txt"

def send_telegram(message):
    tg_url = "https://" + "api.telegram.org/bot" + BOT_TOKEN + "/sendMessage"
    payload = {
        "chat_id": CHAT_ID,
        "text": message,
        "parse_mode": "HTML"
    }
    try:
        requests.post(tg_url, json=payload, timeout=10)
    except Exception as e:
        print("Telegram Error:", e)

def get_last_id():
    if os.path.exists(STATE_FILE):
        with open(STATE_FILE, "r") as f:
            content = f.read().strip()
            if content.isdigit():
                return int(content)
    return 0

def save_last_id(post_id):
    with open(STATE_FILE, "w") as f:
        f.write(str(post_id))

def check_binance():
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
    }
    try:
        response = requests.get(TG_CHANNEL_URL, headers=headers, timeout=15)
        html = response.text
        blocks = html.split('data-post="binance_announcements/')[1:]
        
        last_sent_id = get_last_id()
        max_id = last_sent_id
        
        for block in blocks:
            post_id_str = block.split('"')[0]
            if not post_id_str.isdigit():
                continue
            post_id = int(post_id_str)
            
            # تجاهل أي إعلان تم إرساله سابقاً
            if post_id <= last_sent_id:
                continue
                
            if post_id > max_id:
                max_id = post_id
                
            text_match = re.search(r'js-message_text[^>]*>(.*?)</div>', block, re.DOTALL)
            if text_match:
                clean_text = re.sub(r'<[^>]+>', ' ', text_match.group(1)).strip()
                
                if "Alpha" in clean_text and ("Remove" in clean_text or "Delist" in clean_text):
                    post_link = "https://" + "t.me/binance_announcements/" + str(post_id)
                    msg = f"🚨 <b>تنبيه إزالة جديد (Binance Alpha)!</b>\n\n📌 <b>التفاصيل:</b>\n{clean_text[:600]}\n\n🔗 <a href='{post_link}'>اضغط هنا لفتح الإعلان الرسمي</a>"
                    send_telegram(msg)
                    print(f"Sent alert for new post {post_id}")
        
        # حفظ أحدث رقم إعلان لمنع التكرار مستقبلاً
        if max_id > last_sent_id:
            save_last_id(max_id)
            
    except Exception as e:
        print("Check Error:", e)

if __name__ == "__main__":
    check_binance()
