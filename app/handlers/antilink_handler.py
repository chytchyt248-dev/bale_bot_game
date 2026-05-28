import json
import os
import re
import time

from app.services.bale_api import delete_message
from app.services.bale_api import send_message
from app.services.bale_api import restrict_user
from app.services.bale_api import ban_user
from app.handlers.admin_handler import AdminHandler

DATA_FILE = "app/data/violations.json"

if not os.path.exists(DATA_FILE):

    with open(DATA_FILE, "w", encoding="utf-8") as f:

        json.dump({}, f)


def load_data():

    try:

        with open(DATA_FILE, "r", encoding="utf-8") as f:

            return json.load(f)

    except:

        return {}


def save_data(data):

    with open(DATA_FILE, "w", encoding="utf-8") as f:

        json.dump(data, f, indent=4, ensure_ascii=False)


class AntiLinkHandler:

    LINK_PATTERN = r"(ble\.ir\/|bale\.ai\/|bale\.ir\/|@\w+)"

    @staticmethod
    def contains_link(text):

        return re.search(
            AntiLinkHandler.LINK_PATTERN,
            text
        )

    @staticmethod
    def handle(chat_id, message_id, user, text):

        username = user.get("username", "unknown")
        display_name = user.get("first_name", "کاربر")
        user_id = user.get("id")

        # ادمین‌ها آزاد هستند
        if AdminHandler.is_admin(username):
            return False

        if not AntiLinkHandler.contains_link(text):
            return False

        delete_message(
            chat_id,
            message_id
        )

        data = load_data()

        if username not in data:
            data[username] = 0

        data[username] += 1

        save_data(data)

        count = data[username]

        # اخطار اول
        if count == 1:

            until = int(time.time()) + (30 * 60)

            restrict_user(
                chat_id,
                user_id,
                until
            )

            send_message(
                chat_id,
                f"⚠️ {display_name}\n"
                f"ارسال لینک ممنوع است.\n"
                f"⛔ 30 دقیقه سکوت."
            )

        # اخطار دوم
        elif count == 2:

            until = int(time.time()) + (24 * 60 * 60)

            restrict_user(
                chat_id,
                user_id,
                until
            )

            send_message(
                chat_id,
                f"🚫 {display_name}\n"
                f"تخلف دوم.\n"
                f"⛔ 1 روز سکوت."
            )

        # اخطار سوم
        else:

            ban_user(
                chat_id,
                user_id
            )

            send_message(
                chat_id,
                f"❌ {display_name} به دلیل ارسال لینک اخراج شد."
            )

        return True
