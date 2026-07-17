import requests
import json
import sqlite3
import random
import string
import time
import threading
import re
from datetime import datetime, timedelta

TOKEN = "8144001932:AAGfBLyoyBZdBI8uxG2xPSabp6FQ3sOjoGc"
ADMIN_ID = 7575502917
BOT_USERNAME = "NOORI_BOT_SAZ_BOT"
CHANNEL_1 = "FARSHAD_CHINAL"
CHANNEL_2 = "noori_team_810"
SUPPORT_LINK = "https://t.me/NOORI_SAHIB_810"

conn = sqlite3.connect('bot_data.db', check_same_thread=False)
cursor = conn.cursor()

cursor.execute('''CREATE TABLE IF NOT EXISTS users (
    user_id INTEGER PRIMARY KEY,
    username TEXT,
    first_name TEXT,
    language TEXT DEFAULT 'fa',
    join_date TEXT,
    points INTEGER DEFAULT 0,
    invite_code TEXT UNIQUE,
    is_admin INTEGER DEFAULT 0,
    is_banned INTEGER DEFAULT 0
)''')

cursor.execute('''CREATE TABLE IF NOT EXISTS sub_bots (
    bot_token TEXT PRIMARY KEY,
    bot_username TEXT,
    bot_name TEXT,
    owner_id INTEGER,
    join_date TEXT,
    is_active INTEGER DEFAULT 1,
    welcome_message TEXT DEFAULT 'به ربات خوش آمدید!',
    admins TEXT DEFAULT '[]',
    watermark_end TEXT
)''')

cursor.execute('''CREATE TABLE IF NOT EXISTS sub_bot_users (
    bot_token TEXT,
    user_id INTEGER,
    username TEXT,
    first_name TEXT,
    join_date TEXT,
    last_activity TEXT,
    PRIMARY KEY (bot_token, user_id)
)''')

cursor.execute('''CREATE TABLE IF NOT EXISTS invites (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER,
    invited_id INTEGER,
    invite_date TEXT,
    points INTEGER DEFAULT 1
)''')

cursor.execute('''CREATE TABLE IF NOT EXISTS sub_bot_messages (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    bot_token TEXT,
    user_id INTEGER,
    message TEXT,
    date TEXT,
    replied INTEGER DEFAULT 0
)''')

conn.commit()

def send_message(chat_id, text, keyboard=None, parse_mode='HTML'):
    url = f"https://api.telegram.org/bot{TOKEN}/sendMessage"
    data = {"chat_id": chat_id, "text": text, "parse_mode": parse_mode}
    if keyboard:
        data["reply_markup"] = json.dumps({"inline_keyboard": keyboard})
    try:
        return requests.post(url, json=data, timeout=30).json()
    except:
        return None

def edit_message(chat_id, message_id, text, keyboard=None, parse_mode='HTML'):
    url = f"https://api.telegram.org/bot{TOKEN}/editMessageText"
    data = {"chat_id": chat_id, "message_id": message_id, "text": text, "parse_mode": parse_mode}
    if keyboard:
        data["reply_markup"] = json.dumps({"inline_keyboard": keyboard})
    try:
        requests.post(url, json=data, timeout=30)
    except:
        pass

def answer_callback(callback_id, text="", show_alert=False):
    url = f"https://api.telegram.org/bot{TOKEN}/answerCallbackQuery"
    data = {"callback_query_id": callback_id, "text": text, "show_alert": show_alert}
    try:
        requests.post(url, json=data, timeout=30)
    except:
        pass

def delete_message(chat_id, message_id):
    url = f"https://api.telegram.org/bot{TOKEN}/deleteMessage"
    data = {"chat_id": chat_id, "message_id": message_id}
    try:
        requests.post(url, json=data, timeout=30)
    except:
        pass

def get_chat_member(chat_id, user_id):
    url = f"https://api.telegram.org/bot{TOKEN}/getChatMember"
    data = {"chat_id": chat_id, "user_id": user_id}
    try:
        return requests.post(url, json=data, timeout=30).json()
    except:
        return None

def check_all_membership(user_id):
    channels = [
        {"name": CHANNEL_1, "link": f"https://t.me/{CHANNEL_1}"},
        {"name": CHANNEL_2, "link": f"https://t.me/{CHANNEL_2}"}
    ]
    not_joined = []
    for channel in channels:
        result = get_chat_member(f"@{channel['name']}", user_id)
        if not result or result.get('result', {}).get('status') not in ['member', 'administrator', 'creator']:
            not_joined.append(channel)
    return not_joined

def get_membership_keyboard(not_joined):
    keyboard = []
    for channel in not_joined:
        keyboard.append([{"text": f"📢 عضویت در @{channel['name']}", "url": channel['link']}])
    keyboard.append([{"text": "✅ تایید عضویت", "callback_data": "check_membership"}])
    return keyboard

def generate_invite_code():
    return ''.join(random.choices(string.ascii_letters + string.digits, k=12))

def get_user_language(user_id):
    try:
        cursor.execute("SELECT language FROM users WHERE user_id=?", (user_id,))
        result = cursor.fetchone()
        return result[0] if result else None
    except:
        return None

def get_language_keyboard():
    return [
        [{"text": "🇦🇫 فارسی / دری", "callback_data": "lang_fa"}],
        [{"text": "🇬🇧 English", "callback_data": "lang_en"}]
    ]

def get_main_menu(lang="fa", first_name="کاربر"):
    if lang == "fa":
        text = f"""سلام کاربر عزیز {first_name} 👋🏼

به رباتساز ریس نوری خوش آمدید ✅ 

برای ساخت ربات خود از گزینه های پایین استفاده کن"""
        keyboard = [
            [{"text": "🇦🇫 ساخت ربات", "callback_data": "build_bot"}],
            [{"text": "🤖 ربات‌های من", "callback_data": "my_bots"}],
            [{"text": "📋 گزینه‌های بیشتر", "callback_data": "more_options"}],
            [{"text": "💰 جوایز", "callback_data": "rewards"}],
            [{"text": "❌ حذف واترمارک", "callback_data": "remove_watermark"}],
            [{"text": "🆘 پشتیبانی", "callback_data": "support"}]
        ]
    else:
        text = f"""Hello dear user {first_name} 👋🏼

Welcome to Reis Nouri Bot Builder ✅ 

Use the options below to build your bot"""
        keyboard = [
            [{"text": "🇦🇫 Build Bot", "callback_data": "build_bot"}],
            [{"text": "🤖 My Bots", "callback_data": "my_bots"}],
            [{"text": "📋 More Options", "callback_data": "more_options"}],
            [{"text": "💰 Rewards", "callback_data": "rewards"}],
            [{"text": "❌ Remove Watermark", "callback_data": "remove_watermark"}],
            [{"text": "🆘 Support", "callback_data": "support"}]
        ]
    return text, keyboard

def get_sub_bot_menu(bot_token, lang="fa", first_name="کاربر", is_admin=False):
    if lang == "fa":
        text = f"""سلام کاربر عزیز {first_name} 👋🏼

به ربات خوش آمدید! 

برای ارسال پیام به ادمین از گزینه زیر استفاده کنید"""
        keyboard = [
            [{"text": "✉️ ارسال پیام به ادمین", "callback_data": f"sub_send_{bot_token}"}]
        ]
        if is_admin:
            keyboard.append([{"text": "🔧 پنل مدیریت", "callback_data": f"sub_admin_{bot_token}"}])
    else:
        text = f"""Hello dear user {first_name} 👋🏼

Welcome to the bot! 

Use the option below to send message to admin"""
        keyboard = [
            [{"text": "✉️ Send Message to Admin", "callback_data": f"sub_send_{bot_token}"}]
        ]
        if is_admin:
            keyboard.append([{"text": "🔧 Admin Panel", "callback_data": f"sub_admin_{bot_token}"}])
    return text, keyboard

def get_sub_admin_menu(bot_token, lang="fa"):
    if lang == "fa":
        keyboard = [
            [{"text": "📊 تعداد کاربران", "callback_data": f"sub_stats_{bot_token}"}],
            [{"text": "👥 افزودن ادمین", "callback_data": f"sub_add_admin_{bot_token}"}],
            [{"text": "📢 ارسال همگانی", "callback_data": f"sub_broadcast_{bot_token}"}],
            [{"text": "✏️ پیام جواب استارت", "callback_data": f"set_welcome_{bot_token}"}],
            [{"text": "🔙 بازگشت", "callback_data": f"sub_back_{bot_token}"}]
        ]
        text = "🔧 پنل مدیریت ربات:"
    else:
        keyboard = [
            [{"text": "📊 User Count", "callback_data": f"sub_stats_{bot_token}"}],
            [{"text": "👥 Add Admin", "callback_data": f"sub_add_admin_{bot_token}"}],
            [{"text": "📢 Broadcast", "callback_data": f"sub_broadcast_{bot_token}"}],
            [{"text": "✏️ Start Message", "callback_data": f"set_welcome_{bot_token}"}],
            [{"text": "🔙 Back", "callback_data": f"sub_back_{bot_token}"}]
        ]
        text = "🔧 Admin Panel:"
    return text, keyboard
def send_sub_bot_message(bot_token, chat_id, text, keyboard=None):
    url = f"https://api.telegram.org/bot{bot_token}/sendMessage"
    data = {"chat_id": chat_id, "text": text, "parse_mode": "HTML"}
    if keyboard:
        data["reply_markup"] = json.dumps({"inline_keyboard": keyboard})
    try:
        requests.post(url, json=data, timeout=30)
    except:
        pass

def handle_sub_bot_message(bot_token, user_id, text, username=None, first_name=None):
    cursor.execute("INSERT OR IGNORE INTO sub_bot_users (bot_token, user_id, username, first_name, join_date, last_activity) VALUES (?, ?, ?, ?, ?, ?)",
                  (bot_token, user_id, username, first_name, datetime.now().strftime("%Y-%m-%d %H:%M:%S"), datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
    conn.commit()
    
    cursor.execute("INSERT INTO sub_bot_messages (bot_token, user_id, message, date) VALUES (?, ?, ?, ?)",
                  (bot_token, user_id, text, datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
    conn.commit()
    
    # دریافت ادمین‌ها
    cursor.execute("SELECT owner_id, admins FROM sub_bots WHERE bot_token=?", (bot_token,))
    result = cursor.fetchone()
    if result:
        owner_id = result[0]
        admins = json.loads(result[1]) if result[1] else [owner_id]
        for admin in admins:
            # ارسال پیام به ادمین با دکمه ریپلای
            keyboard = [[{"text": "✉️ پاسخ به کاربر", "callback_data": f"reply_{user_id}_{bot_token}"}]]
            send_message(admin, f"📩 پیام جدید از {first_name or user_id}:\n\n{text}", keyboard)
    
    msg = send_message(user_id, "✅ پیام شما به ادمین ارسال شد")
    if msg and msg.get('result'):
        message_id = msg['result']['message_id']
        threading.Timer(3.0, lambda: delete_message(user_id, message_id)).start()

def send_sub_bot_reply(bot_token, user_id, reply_text, admin_id):
    send_message(user_id, f"📩 پاسخ ادمین:\n\n{reply_text}")
    send_message(admin_id, "✅ پاسخ شما به کاربر ارسال شد")
    cursor.execute("UPDATE sub_bot_messages SET replied=1 WHERE bot_token=? AND user_id=? AND message=?", 
                  (bot_token, user_id, reply_text))
    conn.commit()

def get_sub_bot_stats(bot_token):
    cursor.execute("SELECT COUNT(*) FROM sub_bot_users WHERE bot_token=?", (bot_token,))
    return cursor.fetchone()[0]

def start_sub_bot_polling(bot_token):
    last_update_id = 0
    while True:
        try:
            url = f"https://api.telegram.org/bot{bot_token}/getUpdates"
            response = requests.get(url, params={"offset": last_update_id + 1, "timeout": 30})
            updates = response.json()
            if "result" in updates:
                for update in updates["result"]:
                    last_update_id = update["update_id"]
                    if "message" in update:
                        message = update["message"]
                        chat_id = message["chat"]["id"]
                        user_id = message["from"]["id"]
                        first_name = message["from"].get("first_name", "کاربر")
                        username = message["from"].get("username", "")
                        text = message.get("text", "")
                        
                        cursor.execute("SELECT welcome_message, owner_id, admins FROM sub_bots WHERE bot_token=?", (bot_token,))
                        result = cursor.fetchone()
                        welcome_msg = result[0] if result else "به ربات خوش آمدید!"
                        owner_id = result[1] if result else None
                        admins = json.loads(result[2]) if result and result[2] else []
                        is_admin = user_id == owner_id or user_id in admins
                        
                        if text == "/start":
                            lang = get_user_language(user_id) or "fa"
                            text_menu, keyboard = get_sub_bot_menu(bot_token, lang, first_name, is_admin)
                            send_sub_bot_message(bot_token, chat_id, text_menu, keyboard)
                        else:
                            handle_sub_bot_message(bot_token, user_id, text, username, first_name)
                    
                    elif "callback_query" in update:
                        callback = update["callback_query"]
                        chat_id = callback["message"]["chat"]["id"]
                        message_id = callback["message"]["message_id"]
                        user_id = callback["from"]["id"]
                        data = callback["data"]
                        callback_id = callback["id"]
                        first_name = callback["from"].get("first_name", "کاربر")
                        lang = get_user_language(user_id) or "fa"
                        
                        if data.startswith("reply_"):
                            answer_callback(callback_id)
                            parts = data.split("_")
                            target_user = int(parts[1])
                            token = parts[2]
                            send_sub_bot_message(token, chat_id, f"✉️ پاسخ به کاربر {target_user} را بنویسید:")
                            # ذخیره وضعیت برای پاسخ
                            cursor.execute("UPDATE sub_bots SET admins=? WHERE bot_token=?", 
                                          (json.dumps([target_user, user_id]), token))
                            conn.commit()
                        
                        elif data.startswith("sub_send_"):
                            answer_callback(callback_id)
                            token = data.split("_")[2]
                            send_sub_bot_message(token, chat_id, "✉️ لطفاً پیام خود را ارسال کنید:")
                        
                        elif data.startswith("sub_admin_"):
                            answer_callback(callback_id)
                            token = data.split("_")[2]
                            text_menu, keyboard = get_sub_admin_menu(token, lang)
                            edit_message(chat_id, message_id, text_menu, keyboard)
                        
                        elif data.startswith("sub_stats_"):
                            answer_callback(callback_id)
                            token = data.split("_")[2]
                            count = get_sub_bot_stats(token)
                            edit_message(chat_id, message_id, f"📊 تعداد کاربران ربات: {count} نفر")
                        
                        elif data.startswith("sub_add_admin_"):
                            answer_callback(callback_id)
                            token = data.split("_")[2]
                            edit_message(chat_id, message_id, "👥 لطفاً آیدی عددی فردی که می‌خواهید ادمین کنید را ارسال کنید:")
                            cursor.execute("UPDATE sub_bots SET admins=? WHERE bot_token=?", (json.dumps(["add_admin"]), token))
                            conn.commit()
                        
                        elif data.startswith("sub_broadcast_"):
                            answer_callback(callback_id)
                            token = data.split("_")[2]
                            edit_message(chat_id, message_id, "📢 متن یا فایل خود را برای ارسال همگانی بفرستید:")
                        
                        elif data.startswith("set_welcome_"):
                            answer_callback(callback_id)
                            token = data.split("_")[2]
                            edit_message(chat_id, message_id, "✏️ پیام جدید استارت را ارسال کنید:\n\n(بعد از ارسال، واترمارک DEV ☛ NOORI به انتها اضافه میشود)")
                            cursor.execute("UPDATE sub_bots SET admins=? WHERE bot_token=?", (json.dumps(["set_welcome"]), token))
                            conn.commit()
                        
                        elif data.startswith("sub_back_"):
                            answer_callback(callback_id)
                            token = data.split("_")[2]
                            text_menu, keyboard = get_sub_bot_menu(token, lang, first_name, True)
                            edit_message(chat_id, message_id, text_menu, keyboard)
        except:
            time.sleep(5)
def register_user(user_id, username, first_name):
    cursor.execute("SELECT * FROM users WHERE user_id=?", (user_id,))
    if not cursor.fetchone():
        invite_code = generate_invite_code()
        cursor.execute("INSERT INTO users (user_id, username, first_name, join_date, invite_code, language) VALUES (?, ?, ?, ?, ?, ?)",
                      (user_id, username, first_name, datetime.now().strftime("%Y-%m-%d %H:%M:%S"), invite_code, "fa"))
        conn.commit()

def handle_token(chat_id, user_id, text):
    try:
        test_url = f"https://api.telegram.org/bot{text}/getMe"
        test_response = requests.get(test_url, timeout=10)
        if test_response.status_code == 200:
            bot_info = test_response.json().get("result", {})
            bot_username = bot_info.get("username", "")
            bot_name = bot_info.get("first_name", "")
            cursor.execute("INSERT INTO sub_bots (bot_token, bot_username, bot_name, owner_id, join_date, admins) VALUES (?, ?, ?, ?, ?, ?)",
                          (text, bot_username, bot_name, user_id, datetime.now().strftime("%Y-%m-%d %H:%M:%S"), json.dumps([user_id])))
            conn.commit()
            threading.Thread(target=start_sub_bot_polling, args=(text,), daemon=True).start()
            keyboard = [[{"text": "🔗 لینک ربات", "url": f"https://t.me/{bot_username}"}]]
            send_message(chat_id, f"✅ ربات شما با موفقیت ثبت شد!\n\nلینک ربات:\nhttps://t.me/{bot_username}\n\nتشکر از انتخاب شما", keyboard)
        else:
            send_message(chat_id, "❌ توکن نامعتبر است!")
    except:
        send_message(chat_id, "❌ توکن نامعتبر است!")

def handle_updates():
    last_update_id = 0
    while True:
        try:
            url = f"https://api.telegram.org/bot{TOKEN}/getUpdates"
            response = requests.get(url, params={"offset": last_update_id + 1, "timeout": 30})
            updates = response.json()
            if "result" in updates:
                for update in updates["result"]:
                    last_update_id = update["update_id"]
                    
                    if "message" in update:
                        message = update["message"]
                        chat_id = message["chat"]["id"]
                        user_id = message["from"]["id"]
                        first_name = message["from"].get("first_name", "کاربر")
                        username = message["from"].get("username", "")
                        text = message.get("text", "")
                        
                        register_user(user_id, username, first_name)
                        
                        not_joined = check_all_membership(user_id)
                        if not_joined:
                            text_msg = "🔐 لطفاً در کانال‌های زیر عضو شوید:\n\n"
                            for channel in not_joined:
                                text_msg += f"📢 @{channel['name']}\n"
                            text_msg += "\n✅ پس از عضویت، دکمه تایید را بزنید."
                            keyboard = get_membership_keyboard(not_joined)
                            send_message(chat_id, text_msg, keyboard)
                            continue
                        
                        lang = get_user_language(user_id)
                        if not lang:
                            keyboard = get_language_keyboard()
                            send_message(chat_id, "🌍 لطفاً زبان خود را انتخاب کنید:\nPlease select your language:", keyboard)
                            continue
                        
                        if text == "/start":
                            text_menu, keyboard = get_main_menu(lang, first_name)
                            send_message(chat_id, text_menu, keyboard)
                        elif text == "/help":
                            if lang == "fa":
                                send_message(chat_id, "🤖 راهنمای ربات:\n/start - شروع\n/help - راهنما\n/language - تغییر زبان")
                            else:
                                send_message(chat_id, "🤖 Help:\n/start - Start\n/help - Help\n/language - Change language")
                        elif text == "/language":
                            keyboard = get_language_keyboard()
                            send_message(chat_id, "🌍 زبان خود را انتخاب کنید:", keyboard)
                        elif ":" in text and len(text) > 30 and text.count(":") == 1:
                            handle_token(chat_id, user_id, text)
                        else:
                            if user_id != ADMIN_ID:
                                send_message(ADMIN_ID, f"📩 پیام از {first_name}:\n{text}")
                                send_message(chat_id, "✅ پیام شما ارسال شد")
                    
                    elif "callback_query" in update:
                        callback = update["callback_query"]
                        chat_id = callback["message"]["chat"]["id"]
                        message_id = callback["message"]["message_id"]
                        user_id = callback["from"]["id"]
                        data = callback["data"]
                        callback_id = callback["id"]
                        first_name = callback["from"].get("first_name", "کاربر")
                        
                        if data == "check_membership":
                            not_joined = check_all_membership(user_id)
                            if not not_joined:
                                answer_callback(callback_id, "✅ عضویت تایید شد!", False)
                                keyboard = get_language_keyboard()
                                edit_message(chat_id, message_id, "🌍 لطفاً زبان خود را انتخاب کنید:\nPlease select your language:", keyboard)
                            else:
                                answer_callback(callback_id, "❌ هنوز در همه کانال‌ها عضو نشده‌اید!", True)
                            continue
                        
                        if data.startswith("lang_"):
                            lang = data.split("_")[1]
                            cursor.execute("UPDATE users SET language=? WHERE user_id=?", (lang, user_id))
                            conn.commit()
                            answer_callback(callback_id)
                            text_menu, keyboard = get_main_menu(lang, first_name)
                            edit_message(chat_id, message_id, text_menu, keyboard)
                            continue
                        
                        if data == "build_bot":
                            answer_callback(callback_id)
                            text = """𓆩𓈳ساخت ربات𓀌

برای ساخت ربات مراحل زیر را دنبال کنید:

1 ☚ به @botfather بروید
2 ☚ دستور /newbot را بزنید
3 ☚ یک اسم و یوزرنیم برای ربات خود انتخاب کنید
4 ☚ توکن را کپی کرده اینجا ارسال کنید
5 ☚ ربات خود را تحویل بگیرید

در انتظار برای توکن ربات شما...

(توکن خود را ارسال کنید)"""
                            edit_message(chat_id, message_id, text)
                        
                        elif data == "my_bots":
                            answer_callback(callback_id)
                            cursor.execute("SELECT bot_token, bot_username, bot_name FROM sub_bots WHERE owner_id=? AND is_active=1", (user_id,))
                            bots = cursor.fetchall()
                            if not bots:
                                edit_message(chat_id, message_id, "❌ شما روی سرور ما ربات اجرا نکرده‌اید")
                                continue
                            keyboard = []
                            for bot in bots:
                                keyboard.append([{"text": f"🤖 {bot[2]}", "callback_data": f"bot_select_{bot[0]}"}])
                            keyboard.append([{"text": "🔙 بازگشت به مینو", "callback_data": "back_to_main"}])
                            edit_message(chat_id, message_id, "ربات‌های که شما تا هنوز روی سرور ما اجرا کرده‌اید:\n☟", keyboard)
                        
                        elif data.startswith("bot_select_"):
                            answer_callback(callback_id)
                            token = data.split("_")[2]
                            cursor.execute("SELECT bot_username, bot_token FROM sub_bots WHERE bot_token=?", (token,))
                            result = cursor.fetchone()
                            if not result:
                                edit_message(chat_id, message_id, "❌ ربات یافت نشد")
                                continue
                            keyboard = [
                                [{"text": "༑⎋حذف ربات✗༑", "callback_data": f"delete_bot_{token}"}],
                                [{"text": "☚↻بازگشت به مینو⎋☛", "callback_data": "back_to_main"}]
                            ]
                            edit_message(chat_id, message_id, f"شما ربات {result[0]} را انتخاب کردید", keyboard)
                        
                        elif data.startswith("delete_bot_"):
                            answer_callback(callback_id)
                            token = data.split("_")[2]
                            cursor.execute("UPDATE sub_bots SET is_active=0 WHERE bot_token=?", (token,))
                            conn.commit()
                            edit_message(chat_id, message_id, "✅ ربات با موفقیت حذف شد")
                        
                        elif data == "more_options":
                            answer_callback(callback_id)
                            edit_message(chat_id, message_id, "در حال ساخت گزینه‌های بیشتر برای شما\nنسخه جدید به زودی به نشر می‌رسد.....")
                        
                        elif data == "rewards":
                            answer_callback(callback_id)
                            cursor.execute("SELECT first_name, points, invite_code FROM users WHERE user_id=?", (user_id,))
                            result = cursor.fetchone()
                            if not result:
                                edit_message(chat_id, message_id, "❌ کاربر یافت نشد")
                                continue
                            first_name_db, points, invite_code = result
                            text = f"""❗جوایز✅

سلام دوست عزیز {first_name_db} 👋🏼

به بخش جوایز خوش آمدی 

هر هفته جوایز که ما برای برنده میدهیم که شامل لیست زیر هست 

تعداد باید دعوت کنی تا برنده شوی

برنده اول 75 دعوت : 300 افغانی کریدیت یا 360 یوسی برای پابجی 
برنده دوم 50 دعوت : 150 افغانی کریدیت یا 150 یوسی برای پابجی 
برنده سوم 25 دعوت : 50 افغانی کریدیت یا 60 یوسی برای پابجی 

با هر دعوت 1 امتیاز به دست بیار 

لینک دعوت شما :
https://t.me/{BOT_USERNAME}?start=ref_{invite_code}

امتیاز شما: {points}

نوت : تعداد دعوت های شما بعد از هر هفت روز به صفر تغییر می یابد"""
                            keyboard = [[{"text": "📩 ارتباط با سازنده", "url": SUPPORT_LINK}]]
                            edit_message(chat_id, message_id, text, keyboard)
                        
                        elif data == "remove_watermark":
                            answer_callback(callback_id)
                            keyboard = [
                                [{"text": "3 ماه ☚ 250 AFG", "callback_data": "wm_3month"}],
                                [{"text": "6 ماه ☚ 500 AFG", "callback_data": "wm_6month"}],
                                [{"text": "1 سال ☚ 800 AFG", "callback_data": "wm_1year"}],
                                [{"text": "دایم ☚ 1000 AFG", "callback_data": "wm_forever"}],
                                [{"text": "📩 ارتباط با سازنده", "url": SUPPORT_LINK}]
                            ]
                            text = """برای حذف واترمارک یکی از گزینه‌های زیر را انتخاب کنید:

3 ماه ☚ 250 AFG
6 ماه ☚ 500 AFG
1 سال ☚ 800 AFG
دایم ☚ 1000 AFG

برای خرید با سازنده به ارتباط شوید"""
                            edit_message(chat_id, message_id, text, keyboard)
                        
                        elif data == "support":
                            answer_callback(callback_id)
                            edit_message(chat_id, message_id, "🆘 لطفاً متن خود را برای ادمین ارسال کنید:")
                        
                        elif data == "back_to_main":
                            answer_callback(callback_id)
                            lang = get_user_language(user_id) or "fa"
                            text_menu, keyboard = get_main_menu(lang, first_name)
                            edit_message(chat_id, message_id, text_menu, keyboard)
                        
                        elif data.startswith("wm_"):
                            answer_callback(callback_id)
                            edit_message(chat_id, message_id, "✅ درخواست شما ثبت شد. برای پرداخت با سازنده ارتباط بگیرید.")
        except Exception as e:
            print(f"Error: {e}")
            time.sleep(5)

def handle_admin_commands():
    last_update_id = 0
    while True:
        try:
            url = f"https://api.telegram.org/bot{TOKEN}/getUpdates"
            response = requests.get(url, params={"offset": last_update_id + 1, "timeout": 30})
            updates = response.json()
            if "result" in updates:
                for update in updates["result"]:
                    last_update_id = update["update_id"]
                    if "message" in update:
                        message = update["message"]
                        chat_id = message["chat"]["id"]
                        user_id = message["from"]["id"]
                        text = message.get("text", "")
                        
                        if user_id != ADMIN_ID:
                            continue
                        
                        if text.startswith("/broadcast_all"):
                            msg = text.replace("/broadcast_all", "").strip()
                            if msg:
                                cursor.execute("SELECT user_id FROM users")
                                users = cursor.fetchall()
                                count = 0
                                for user in users:
                                    try:
                                        send_message(user[0], msg)
                                        count += 1
                                    except:
                                        continue
                                send_message(chat_id, f"✅ به {count} نفر ارسال شد")
                            else:
                                send_message(chat_id, "❌ متن را وارد کنید: /broadcast_all [متن]")
                        
                        elif text.startswith("/wm_remove"):
                            parts = text.split()
                            if len(parts) == 3:
                                token = parts[1]
                                duration = parts[2]
                                cursor.execute("UPDATE sub_bots SET watermark_end=? WHERE bot_token=?", (duration, token))
                                conn.commit()
                                send_message(chat_id, f"✅ واترمارک ربات {token} به مدت {duration} حذف شد")
                            else:
                                send_message(chat_id, "❌ /wm_remove [TOKEN] [مدت]")
                        
                        elif text.startswith("/user_info"):
                            parts = text.split()
                            if len(parts) == 2:
                                target_id = int(parts[1])
                                cursor.execute("SELECT * FROM users WHERE user_id=?", (target_id,))
                                user = cursor.fetchone()
                                if user:
                                    cursor.execute("SELECT COUNT(*) FROM invites WHERE user_id=?", (target_id,))
                                    total = cursor.fetchone()[0]
                                    cursor.execute("SELECT COUNT(*) FROM invites WHERE user_id=? AND invite_date > ?", 
                                                  (target_id, (datetime.now() - timedelta(days=7)).strftime("%Y-%m-%d %H:%M:%S")))
                                    weekly = cursor.fetchone()[0]
                                    send_message(chat_id, f"""📊 اطلاعات کاربر:
آیدی: {user[0]}
نام: {user[2]}
امتیاز: {user[5]}
تعداد دعوت: {total}
دعوت هفتگی: {weekly}""")
                                else:
                                    send_message(chat_id, "❌ کاربر یافت نشد")
                            else:
                                send_message(chat_id, "❌ /user_info [USER_ID]")
                        
                        elif text == "/stats":
                            cursor.execute("SELECT COUNT(*) FROM users")
                            total_users = cursor.fetchone()[0]
                            cursor.execute("SELECT COUNT(*) FROM sub_bots WHERE is_active=1")
                            total_bots = cursor.fetchone()[0]
                            send_message(chat_id, f"""📊 آمار کلی:
کاربران: {total_users}
ربات‌های فعال: {total_bots}""")
        except:
            time.sleep(5)

if __name__ == "__main__":
    print("✅ ربات با موفقیت راه‌اندازی شد!")
    threading.Thread(target=handle_admin_commands, daemon=True).start()
    handle_updates()
