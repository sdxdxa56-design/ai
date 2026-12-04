import os
import json
import requests
import subprocess
import time

# ⚠️ ضع التوكن هنا (أو استخدم متغيرات البيئة في GitHub Secrets)
BOT_TOKEN = os.getenv("BOT_TOKEN", "9184584742:AAFtaJTR3PATIutTAMAIxTbLikjnCjPvKdg")
TELEGRAM_API = f"https://api.telegram.org/bot{BOT_TOKEN}"
OFFSET_FILE = "offset.json"

def load_offset():
    if os.path.exists(OFFSET_FILE):
        with open(OFFSET_FILE, "r") as f:
            return json.load(f).get("offset", 0)
    return 0

def save_offset(offset):
    with open(OFFSET_FILE, "w") as f:
        json.dump({"offset": offset}, f)

def send_message(chat_id, text):
    # تيليجرام يحدد طول الرسالة بـ 4096 حرف، نقوم بتقسيمها إذا كانت طويلة
    max_len = 4000
    for i in range(0, len(text), max_len):
        chunk = text[i:i+max_len]
        requests.post(f"{TELEGRAM_API}/sendMessage", json={
            "chat_id": chat_id,
            "text": chunk,
            "parse_mode": "Markdown"
        })

def process_update(update):
    if "message" not in update:
        return
    
    message = update["message"]
    chat_id = message["chat"]["id"]
    text = message.get("text", "").strip()

    if text.startswith("/start") or text.startswith("/help"):
        send_message(chat_id, "مرحباً بك! أرسل لي اسم الموقع (مثال: `scanme.nmap.org`) وسأقوم بفحصه.")
        return

    if not text or " " in text:
        send_message(chat_id, "⚠️ الرجاء إرسال عنوان صحيح بدون مسافات.")
        return

    # رسالة البدء
    send_message(chat_id, f"⏳ جاري فحص `{text}`... قد يستغرق من 1 إلى 5 دقائق.")
    
    try:
        result = subprocess.run(
            ["python3", "scan.py", "--target", text],
            capture_output=True, text=True, timeout=900
        )
        output = result.stdout
        final_report = output.split("--- SCAN COMPLETE ---")[-1].strip() if "--- SCAN COMPLETE ---" in output else output
        
        send_message(chat_id, f"✅ تم الانتهاء من فحص `{text}`:\n\n```\n{final_report}\n```")
    except Exception as e:
        send_message(chat_id, f"❌ حدث خطأ: {str(e)}")

def main():
    offset = load_offset()
    print(f"[*] بدء التشغيل. Offset الحالي: {offset}")
    
    try:
        # timeout=20 يخبر تيليجرام بالانتظار حتى 20 ثانية للرسائل الجديدة (Long Polling)
        resp = requests.get(f"{TELEGRAM_API}/getUpdates", params={"offset": offset, "timeout": 20}, timeout=30)
        data = resp.json()
        
        if data.get("ok") and data.get("result"):
            for update in data["result"]:
                process_update(update)
                offset = update["update_id"] + 1
            save_offset(offset)
            print(f"[*] تمت معالجة التحديثات. Offset الجديد: {offset}")
        else:
            print("[*] لا توجد رسائل جديدة.")
            
    except Exception as e:
        print(f"[!] خطأ أثناء جلب التحديثات: {e}")

if __name__ == "__main__":
    main()