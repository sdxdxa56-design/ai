import telebot
import subprocess
from datetime import datetime

# ⚠️ التوكن الخاص بك (احتفظ به سرياً)
BOT_TOKEN = "9184584742:AAFtaJTR3PATIutTAMAIxTbLikjnCjPvKdg"
bot = telebot.TeleBot(BOT_TOKEN)

@bot.message_handler(commands=['start', 'help'])
def send_welcome(message):
    welcome_text = (
        "مرحباً بك في بوت فحص الثغرات! 🛡️\n\n"
        "أرسل لي اسم الموقع أو عنوان IP (مثال: scanme.nmap.org) "
        "وسأقوم بفحصه فوراً وإرسال التقرير لك."
    )
    bot.reply_to(message, welcome_text)

@bot.message_handler(func=lambda message: True)
def handle_scan(message):
    target = message.text.strip()
    
    # التحقق من صحة المدخل (منع المسافات أو الرموز الغريبة)
    if not target or " " in target:
        bot.reply_to(message, "⚠️ الرجاء إرسال عنوان صحيح بدون مسافات (مثال: example.com).")
        return

    # إرسال رسالة البدء
    msg = bot.reply_to(message, f"⏳ جاري فحص `{target}`...\nقد يستغرق هذا من 1 إلى 5 دقائق، يرجى الانتظار.")
    
    try:
        # تشغيل سكريبت الفحص
        result = subprocess.run(
            ["python3", "scan.py", "--target", target],
            capture_output=True, text=True, timeout=900
        )
        
        output = result.stdout
        
        # استخراج التقرير النهائي
        if "--- SCAN COMPLETE ---" in output:
            final_report = output.split("--- SCAN COMPLETE ---")[1].strip()
        else:
            final_report = output if output else "لم يتم العثور على نتائج."

        # إرسال النتيجة (تقسيمها إذا كانت طويلة جداً لتوافق تليجرام)
        if len(final_report) > 4000:
            parts = [final_report[i:i+4000] for i in range(0, len(final_report), 4000)]
            for part in parts:
                bot.reply_to(message, f"```\n{part}\n```", parse_mode="Markdown")
        else:
            bot.reply_to(message, f"✅ تم الانتهاء من فحص `{target}`:\n\n```\n{final_report}\n```", parse_mode="Markdown")
            
    except subprocess.TimeoutExpired:
        bot.reply_to(message, f"❌ انتهت مهلة الفحص لـ `{target}`. قد يكون الهدف محمياً أو بطيئاً.")
    except Exception as e:
        bot.reply_to(message, f"❌ حدث خطأ غير متوقع: {str(e)}")
        print(f"[{datetime.now()}] Error: {e}")

if __name__ == "__main__":
    print(f"[{datetime.now()}] البوت يعمل الآن...")
    bot.infinity_polling(timeout=30, long_polling_timeout=30)