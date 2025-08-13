import os
import telebot
import ffmpeg
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton, ReplyKeyboardMarkup, KeyboardButton

# ==========================
TOKEN = "6847465146:AAGFw0LRd3fOvSFzioLuku7WaCEv-vJFgH8"
bot = telebot.TeleBot(TOKEN)

FFMPEG_PATH = r"C:\Users\david.shahbazyan.m\Downloads\ffmpeg-7.1.1-full_build\ffmpeg-7.1.1-full_build\bin\ffmpeg.exe"
DOWNLOAD_FOLDER = "downloads"
os.makedirs(DOWNLOAD_FOLDER, exist_ok=True)

user_files = {}

# ==========================
# /start handler
@bot.message_handler(commands=['start'])
def start(message):
    markup = ReplyKeyboardMarkup(resize_keyboard=True)
    markup.add(KeyboardButton("🎤 Start Voice Change"))
    bot.send_message(
        message.chat.id,
        "Բարի գալուստ 🎉\n\nՍեղմեք կոճակը և ուղարկեք ձայնային հաղորդագրություն՝ այն փոխելու համար:",
        reply_markup=markup
    )

# ==========================
# When pressing the start voice change button
@bot.message_handler(func=lambda message: message.text == "🎤 Start Voice Change")
def ask_voice(message):
    bot.send_message(message.chat.id, "Խնդրում եմ ուղարկեք ձայնային հաղորդագրություն 📢")

# ==========================
# Clear voice button
@bot.message_handler(func=lambda message: message.text == "🗑 Clear Voice")
def clear_voice(message):
    user_id = message.from_user.id
    if user_id in user_files:
        try:
            if os.path.exists(user_files[user_id]):
                os.remove(user_files[user_id])
        except:
            pass
        user_files.pop(user_id, None)
        bot.send_message(message.chat.id, "Ձայնը մաքրվել է ✅")
    else:
        bot.send_message(message.chat.id, "Չկա պահված ձայն մաքրելու համար ❌")

# ==========================
@bot.message_handler(content_types=['voice'])
def receive_voice(message):
    try:
        file_info = bot.get_file(message.voice.file_id)
        ogg_path = os.path.join(DOWNLOAD_FOLDER, f"{message.voice.file_id}.ogg")

        downloaded_file = bot.download_file(file_info.file_path)
        with open(ogg_path, 'wb') as f:
            f.write(downloaded_file)

        user_files[message.from_user.id] = ogg_path

        markup = InlineKeyboardMarkup()
        # Existing effects
        markup.add(InlineKeyboardButton("Robot", callback_data="robot"))
        markup.add(InlineKeyboardButton("Alien", callback_data="alien"))
        markup.add(InlineKeyboardButton("Pitch Up", callback_data="pitch_up"))
        markup.add(InlineKeyboardButton("Pitch Down", callback_data="pitch_down"))
        markup.add(InlineKeyboardButton("Chipmunk", callback_data="chipmunk"))
        markup.add(InlineKeyboardButton("Deep", callback_data="deep"))
        markup.add(InlineKeyboardButton("Echo", callback_data="echo"))
        markup.add(InlineKeyboardButton("Fast", callback_data="fast"))
        markup.add(InlineKeyboardButton("Slow", callback_data="slow"))
        markup.add(InlineKeyboardButton("Distortion", callback_data="distortion"))
        # New effects
        markup.add(InlineKeyboardButton("Girl → Boy", callback_data="girl_to_boy"))
        markup.add(InlineKeyboardButton("Boy → Girl", callback_data="boy_to_girl"))
        markup.add(InlineKeyboardButton("Thin Voice", callback_data="thin"))
        markup.add(InlineKeyboardButton("Monster", callback_data="monster"))
        markup.add(InlineKeyboardButton("Telephone", callback_data="telephone"))
        markup.add(InlineKeyboardButton("Radio", callback_data="radio"))

        # Clear voice option
        bot.send_message(message.chat.id, "Ընտրեք ձայնի էֆեկտը:", reply_markup=markup)
        clear_btn = ReplyKeyboardMarkup(resize_keyboard=True)
        clear_btn.add(KeyboardButton("🎤 Start Voice Change"), KeyboardButton("🗑 Clear Voice"))
        bot.send_message(message.chat.id, "Կարող եք նաև մաքրել ձայնը կամ նորից սկսել:", reply_markup=clear_btn)

    except Exception as e:
        bot.reply_to(message, f"Error: {str(e)}")

# ==========================
@bot.callback_query_handler(func=lambda call: True)
def callback_query(call):
    try:
        user_id = call.from_user.id
        if user_id not in user_files:
            bot.answer_callback_query(call.id, "No audio found for conversion.")
            return

        ogg_path = user_files[user_id]  # վերջին վոյսի ուղին
        base_name = os.path.splitext(os.path.basename(ogg_path))[0]
        chat_id = call.message.chat.id
        out_path = os.path.join(DOWNLOAD_FOLDER, f"{base_name}_{call.data}.wav")

        filter_str = None
        # Existing filters
        if call.data == "robot":
            filter_str = "afftfilt=real='hypot(re,im)':imag='0'"
        elif call.data == "alien":
            filter_str = "asetrate=44100*0.7,atempo=1.4"
        elif call.data == "pitch_up":
            filter_str = "asetrate=44100*1.2,atempo=0.83"
        elif call.data == "pitch_down":
            filter_str = "asetrate=44100*0.8,atempo=1.25"
        elif call.data == "chipmunk":
            filter_str = "asetrate=44100*1.5,atempo=0.67"
        elif call.data == "deep":
            filter_str = "asetrate=44100*0.6,atempo=1.5"
        elif call.data == "echo":
            filter_str = "aecho=0.8:0.9:1000:0.3"
        elif call.data == "fast":
            filter_str = "atempo=1.5"
        elif call.data == "slow":
            filter_str = "atempo=0.7"
        elif call.data == "distortion":
            filter_str = "acrusher=level_in=1:level_out=1:bits=8:mode=log"

        # New filters
        elif call.data == "girl_to_boy":
            filter_str = "asetrate=44100*0.85,atempo=1.18"
        elif call.data == "boy_to_girl":
            filter_str = "asetrate=44100*1.25,atempo=0.8"
        elif call.data == "thin":
            filter_str = "asetrate=44100*1.35,atempo=0.74"
        elif call.data == "monster":
            filter_str = "asetrate=44100*0.5,atempo=1.8"
        elif call.data == "telephone":
            filter_str = "highpass=f=300, lowpass=f=3400"
        elif call.data == "radio":
            filter_str = "highpass=f=100, lowpass=f=4000, aecho=0.8:0.88:60:0.4"

        if filter_str:
            ffmpeg.input(ogg_path).output(out_path, af=filter_str).run(
                cmd=FFMPEG_PATH,
                overwrite_output=True,
                quiet=True
            )

        with open(out_path, 'rb') as f:
            bot.send_audio(chat_id, f, title=f"{base_name}_{call.data}.wav")

        os.remove(out_path)  # ջնջում ենք միայն wav արդյունքը

        bot.answer_callback_query(call.id, f"Converted with {call.data} effect!")

    except Exception as e:
        bot.reply_to(call.message, f"Error: {str(e)}")

# ==========================
print("Bot is running...")
bot.polling(none_stop=True)
