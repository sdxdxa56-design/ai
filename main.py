import telebot
import subprocess
import os
from datetime import datetime

# ⚠️ التوكن الخاص بك
BOT_TOKEN = "9184584742:AAFtaJTR3PATIutTAMAIxTbLikjnCjPvKdg"
bot = telebot.TeleBot(BOT_TOKEN, parse_mode="Markdown", threaded=False)

@bot.message_handler(commands=['start', 'help'])
def send_welcome(message):
    welcome_text = (
        "مرحباً بك في بوت فحص الثغرات! 🛡️\n\n"
        "أرسل لي اسم الموقع أو عنوان IP (مثال: `scanme.nmap.org`) "
        "وسأقوم بفحصه باستخدام Nmap و Nuclei."
    )
    bot.reply_to(message, welcome_text)

@bot.message_handler(func=lambda message: True)
def handle_scan(message):
    target = message.text.strip()
    # التحقق من صحة المدخل
    if not target or " " in target or "." not in target:
        bot.reply_to(message, "⚠️ الرجاء إرسال عنوان صحيح (مثل: `example.com` أو `192.168.1.1`).")
        return

    # إرسال رسالة البدء
    start_msg = bot.reply_to(message, f"⏳ جاري فحص `{target}`...\nقد يستغرق هذا من 1 إلى 5 دقائق، يرجى الانتظار.")
    
    try:
        # تشغيل سكريبت الفحص
        result = subprocess.run(
            ["python3", "scan.py", "--target", target],
            capture_output=True, text=True, timeout=900  # مهلة 15 دقيقة
        )
        
        output = result.stdout
        stderr = result.stderr
        
        # استخراج التقرير النهائي
        if "--- SCAN COMPLETE ---" in output:
            final_report = output.split("--- SCAN COMPLETE ---")[1].strip()
        else:
            final_report = output

        # إذا كان التقرير طويلاً جداً، قم بتقسيمه
        if len(final_report) > 4000:
            parts = [final_report[i:i+4000] for i in range(0, len(final_report), 4000)]
            for part in parts:
                bot.reply_to(message, f"```json\n{part}\n```")
        else:
            bot.reply_to(message, f"✅ تم الانتهاء من فحص `{target}`:\n\n```json\n{final_report}\n```")
            
    except subprocess.TimeoutExpired:
        bot.reply_to(message, f"❌ انتهت مهلة الفحص لـ `{target}`. قد يكون الهدف بطيئاً أو محمياً.")
    except Exception as e:
        bot.reply_to(message, f"❌ حدث خطأ غير متوقع: `{str(e)}`")
        # طباعة الخطأ في السجلات لمراجعته لاحقاً
        print(f"Error scanning {target}: {e}")

if __name__ == "__main__":
    print(f"[{datetime.now()}] البوت يعمل الآن...")
    # إعدادات لضمان استقرار البوت
    bot.infinity_polling(timeout=30, long_polling_timeout=30, logger_level=20)