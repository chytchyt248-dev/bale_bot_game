import time

from app.services.bale_api import send_message
from app.handlers.admin_handler import AdminHandler

muted_users = []
banned_users = []
warns = {}
welcome_sent = {}
spam_tracker = {}


class GroupHandler:

    @staticmethod
    def handle(chat_id, user, text):

        username = user.get("username", "unknown")

        # ---------------- BAN CHECK ----------------
        # دیگر پیام را بلاک نمی‌کند
        if username in banned_users:
            pass

        # ---------------- SPAM CHECK ----------------

        now = time.time()

        if username not in spam_tracker:
            spam_tracker[username] = []

        spam_tracker[username].append(now)

        spam_tracker[username] = [
            t for t in spam_tracker[username]
            if now - t < 5
        ]

        # فقط ثبت می‌کند ولی پیام را قطع نمی‌کند
        if len(spam_tracker[username]) > 5:
            pass

        # ---------------- MUTE CHECK ----------------
        # دیگر جلوی پیام را نمی‌گیرد
        if username in muted_users:
            pass

        # ---------------- MUTE ----------------

        if text.startswith("/mute"):

            if not AdminHandler.is_admin(username):
                send_message(chat_id, "⛔ دسترسی ندارید")
                return True

            parts = text.split()

            if len(parts) < 2:
                send_message(chat_id, "❌ نام کاربری را وارد کنید")
                return True

            target = parts[1].replace("@", "")

            if target in muted_users:
                send_message(chat_id, "✅ کاربر از قبل میوت است")
                return True

            muted_users.append(target)

            send_message(chat_id, f"🔇 @{target} میوت شد (فقط ثبت شد)")
            return True

        # ---------------- UNMUTE ----------------

        if text.startswith("/unmute"):

            if not AdminHandler.is_admin(username):
                send_message(chat_id, "⛔ دسترسی ندارید")
                return True

            parts = text.split()

            if len(parts) < 2:
                send_message(chat_id, "❌ نام کاربری را وارد کنید")
                return True

            target = parts[1].replace("@", "")

            if target not in muted_users:
                send_message(chat_id, "❌ کاربر میوت نیست")
                return True

            muted_users.remove(target)

            send_message(chat_id, f"🔊 @{target} آزاد شد")
            return True

        # ---------------- BAN ----------------

        if text.startswith("/ban"):

            if not AdminHandler.is_admin(username):
                send_message(chat_id, "⛔ دسترسی ندارید")
                return True

            parts = text.split()

            if len(parts) < 2:
                send_message(chat_id, "❌ نام کاربری وارد نشده")
                return True

            target = parts[1].replace("@", "")

            if target in banned_users:
                send_message(chat_id, "✅ کاربر از قبل بن است")
                return True

            banned_users.append(target)

            send_message(chat_id, f"🚫 @{target} بن شد (فقط ثبت شد)")
            return True

        # ---------------- WARN ----------------

        if text.startswith("/warn"):

            if not AdminHandler.is_admin(username):
                send_message(chat_id, "⛔ دسترسی ندارید")
                return True

            parts = text.split()

            if len(parts) < 2:
                send_message(chat_id, "❌ نام کاربری وارد نشده")
                return True

            target = parts[1].replace("@", "")

            if target not in warns:
                warns[target] = 0

            warns[target] += 1

            send_message(chat_id, f"⚠️ اخطار {warns[target]} برای @{target}")

            # دیگر بن خودکار انجام نمی‌شود
            if warns[target] >= 3:
                send_message(chat_id, f"ℹ️ @{target} سه اخطار دریافت کرد")

            return True

        return False
