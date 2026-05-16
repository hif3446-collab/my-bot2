import telebot
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton
import yt_dlp
import os

TOKEN = "6851548049:AAFba-f4REfPBIn-ICBcu0tLD5SP-gmzwp8"
bot = telebot.TeleBot(TOKEN)

HEADERS = {
    'user_agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36'
}

@bot.message_handler(commands=['start'])
def start(message):
    markup = InlineKeyboardMarkup()
    markup.row(InlineKeyboardButton("📥 تحميل من فيسبوك", callback_data="facebook"))
    markup.row(InlineKeyboardButton("🎵 تحميل من تيك توك", callback_data="tiktok"))
    markup.row(InlineKeyboardButton("📸 تحميل من إنستجرام", callback_data="instagram"))
    markup.row(InlineKeyboardButton("📌 تحميل من بنترست", callback_data="pinterest"))
    bot.send_message(message.chat.id,
        "👋 أهلاً بك!\nاختر المنصة التي تريد التحميل منها:",
        reply_markup=markup)

@bot.callback_query_handler(func=lambda call: True)
def callback(call):
    if call.data == "facebook":
        markup = InlineKeyboardMarkup()
        markup.row(InlineKeyboardButton("🔇 صامت 480p", callback_data="fb_silent_480"))
        markup.row(InlineKeyboardButton("🔇 صامت 720p", callback_data="fb_silent_720"))
        markup.row(InlineKeyboardButton("🔇 صامت 1080p", callback_data="fb_silent_1080"))
        markup.row(InlineKeyboardButton("🔊 بصوت 480p", callback_data="fb_sound_480"))
        markup.row(InlineKeyboardButton("🔊 بصوت 720p", callback_data="fb_sound_720"))
        markup.row(InlineKeyboardButton("🔊 بصوت 1080p", callback_data="fb_sound_1080"))
        bot.send_message(call.message.chat.id, "اختر نوع التحميل والدقة:", reply_markup=markup)

    elif call.data.startswith("fb_silent_"):
        quality = call.data.split("_")[2]
        bot.send_message(call.message.chat.id, f"أرسل رابط الفيديو (صامت {quality}p):")
        bot.register_next_step_handler(call.message, lambda m: download_facebook(m, quality, silent=True))

    elif call.data.startswith("fb_sound_"):
        quality = call.data.split("_")[2]
        bot.send_message(call.message.chat.id, f"أرسل رابط الفيديو (بصوت {quality}p):")
        bot.register_next_step_handler(call.message, lambda m: download_facebook(m, quality, silent=False))

    elif call.data == "tiktok":
        markup = InlineKeyboardMarkup()
        markup.row(InlineKeyboardButton("480p", callback_data="tt_480"))
        markup.row(InlineKeyboardButton("720p", callback_data="tt_720"))
        bot.send_message(call.message.chat.id, "اختر الدقة:", reply_markup=markup)

    elif call.data == "instagram":
        bot.send_message(call.message.chat.id, "أرسل رابط الإنستجرام:")
        bot.register_next_step_handler(call.message, download_instagram)

    elif call.data == "pinterest":
        bot.send_message(call.message.chat.id, "أرسل رابط البنترست:")
        bot.register_next_step_handler(call.message, download_pinterest)

    elif call.data.startswith("tt_"):
        quality = call.data.split("_")[1]
        bot.send_message(call.message.chat.id, f"أرسل رابط التيك توك (بدقة {quality}p):")
        bot.register_next_step_handler(call.message, lambda m: download_tiktok(m, quality))

def send_video_file(message):
    for f in os.listdir():
        if f.startswith("video"):
            with open(f, 'rb') as video:
                bot.send_video(message.chat.id, video)
            os.remove(f)
            return True
    return False

def download_facebook(message, quality, silent=True):
    url = message.text
    bot.send_message(message.chat.id, "⏳ جاري التحميل...")

    if silent:
        fmt = f'bestvideo[height<={quality}]/bestvideo/best'
    else:
        fmt = f'best[height<={quality}]/best'

    ydl_opts = {
        'format': fmt,
        'outtmpl': 'video.%(ext)s',
        'quiet': True,
        'nocheckcertificate': True,
        'user_agent': HEADERS['user_agent'],
    }
    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            ydl.download([url])
        if not send_video_file(message):
            bot.send_message(message.chat.id, "❌ لم يتم العثور على الملف")
    except Exception as e:
        bot.send_message(message.chat.id, f"❌ فشل التحميل: {str(e)}")

def download_tiktok(message, quality):
    url = message.text
    bot.send_message(message.chat.id, "⏳ جاري التحميل...")
    ydl_opts = {
        'format': f'best[height<={quality}]/best',
        'outtmpl': 'video.%(ext)s',
        'quiet': True,
        'nocheckcertificate': True,
        'user_agent': HEADERS['user_agent'],
    }
    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            ydl.download([url])
        if not send_video_file(message):
            bot.send_message(message.chat.id, "❌ لم يتم العثور على الملف")
    except Exception as e:
        bot.send_message(message.chat.id, f"❌ فشل التحميل: {str(e)}")

def download_instagram(message):
    url = message.text
    bot.send_message(message.chat.id, "⏳ جاري التحميل...")
    ydl_opts = {
        'format': 'best',
        'outtmpl': 'video.%(ext)s',
        'quiet': True,
        'nocheckcertificate': True,
        'user_agent': HEADERS['user_agent'],
    }
    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            ydl.download([url])
        if not send_video_file(message):
            bot.send_message(message.chat.id, "❌ لم يتم العثور على الملف")
    except Exception as e:
        bot.send_message(message.chat.id, f"❌ فشل التحميل: {str(e)}")

def download_pinterest(message):
    url = message.text
    bot.send_message(message.chat.id, "⏳ جاري التحميل...")
    ydl_opts = {
        'format': 'best',
        'outtmpl': 'video.%(ext)s',
        'quiet': True,
        'nocheckcertificate': True,
        'user_agent': HEADERS['user_agent'],
    }
    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            ydl.download([url])
        if not send_video_file(message):
            bot.send_message(message.chat.id, "❌ لم يتم العثور على الملف")
    except Exception as e:
        bot.send_message(message.chat.id, f"❌ فشل التحميل: {str(e)}")

print("✅ البوت يعمل...")
bot.polling()
