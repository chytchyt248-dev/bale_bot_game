import json
import os

from app.services.bale_api import send_message
from app.config import OWNER_USERNAME

DATA_FILE = "app/data/admins.json"

# ساخت فایل اگر وجود نداشت
if not os.path.exists(DATA_FILE):

    with open(DATA_FILE, "w", encoding="utf-8") as f:

        json.dump([], f)

# خواندن ادمین‌ها
def load_admins():

    try:

        with open(DATA_FILE, "r", encoding="utf-8") as f:

            admins = json.load(f)

    except:

        admins = []

    # مالک همیشه ادمین باشد
    if OWNER_USERNAME not in admins:

        admins.append(OWNER_USERNAME)

    return admins

# ذخیره ادمین‌ها
def save_admins(admins):

    with open(DATA_FILE, "w", encoding="utf-8") as f:

        json.dump(admins, f, ensure_ascii=False, indent=4)

class AdminHandler:

    @staticmethod
    def is_admin(username):

        admins = load_admins()

        return username in admins

    @staticmethod
    def handle(chat_id, user, text):

        username = user.get(
            "username",
            "unknown"
        )

        admins = load_admins()

        # ---------------- ADD ADMIN ----------------

        if text.startswith("/addadmin"):

            # فقط ادمین‌ها
            if not AdminHandler.is_admin(username):

                send_message(
                    chat_id,
                    "⛔ فقط ادمین‌ها"
                )

                return True

            parts = text.split()

            if len(parts) < 2:

                send_message(
                    chat_id,
                    "❌ استفاده:\n/addadmin username"
                )

                return True

            new_admin = parts[1].replace("@", "")

            if new_admin in admins:

                send_message(
                    chat_id,
                    "✅ از قبل ادمین است"
                )

                return True

            admins.append(new_admin)

            save_admins(admins)

            send_message(
                chat_id,
                f"✅ @{new_admin} ادمین شد"
            )

            return True
        # در admin_handler.py، قبل از return False در انتهای متد handle اضافه کن:

        # ---------------- RESET USER SCORE ----------------
        if text.startswith("/resetscore"):
            if not AdminHandler.is_admin(username):
                send_message(chat_id, "⛔ فقط ادمین‌ها")
                return True
            
            parts = text.split()
            if len(parts) < 2:
                send_message(chat_id, "❌ استفاده:\n/resetscore username")
                return True
            
            target = parts[1].replace("@", "")
            
            from app.models.score_model import ScoreModel
            ScoreModel.reset_user_score(chat_id, target)
            
            send_message(chat_id, f"✅ امتیازات @{target} ریست شد!")
            return True

        # ---------------- ADD SCORE ----------------
        if text.startswith("/addscore"):
            if not AdminHandler.is_admin(username):
                send_message(chat_id, "⛔ فقط ادمین‌ها")
                return True
            
            parts = text.split()
            if len(parts) < 3:
                send_message(chat_id, "❌ استفاده:\n/addscore username amount")
                return True
            
            target = parts[1].replace("@", "")
            try:
                amount = int(parts[2])
            except:
                send_message(chat_id, "❌ مقدار باید عدد باشد")
                return True
            
            from app.models.score_model import ScoreModel
            result = ScoreModel.add_score(chat_id, target, amount)
            
            level_up_text = ""
            if result.get("level_up"):
                level_up = result["level_up"]
                level_up_text = f"\n✨ لول {level_up['old_level']} → لول {level_up['new_level']}!"
            
            send_message(
                chat_id, 
                f"✅ {amount} امتیاز به @{target} اضافه شد!{level_up_text}\n"
                f"📊 امتیاز کل: {result['total_score']}"
            )
            return True

        # ---------------- SET PENALTY POINTS ----------------
        if text.startswith("/set_penalty_points"):
            if not AdminHandler.is_admin(username):
                send_message(chat_id, "⛔ فقط ادمین‌ها")
                return True
            
            parts = text.split()
            if len(parts) < 2:
                send_message(chat_id, "❌ استفاده:\n/set_penalty_points 20")
                return True
            
            from app.handlers.penalty_handler import PenaltyHandler
            PenaltyHandler.PENALTY_WIN_POINTS = int(parts[1])
            
            send_message(chat_id, f"⚽ امتیاز بازی پنالتی شد {PenaltyHandler.PENALTY_WIN_POINTS}")
            return True
        # ---------------- REMOVE ADMIN ----------------

        if text.startswith("/deladmin"):

            # فقط OWNER
            if username != OWNER_USERNAME:

                send_message(
                    chat_id,
                    "⛔ فقط مالک"
                )

                return True

            parts = text.split()

            if len(parts) < 2:

                send_message(
                    chat_id,
                    "❌ استفاده:\n/deladmin username"
                )

                return True

            target = parts[1].replace("@", "")

            if target == OWNER_USERNAME:

                send_message(
                    chat_id,
                    "⛔ مالک حذف نمی‌شود"
                )

                return True

            if target not in admins:

                send_message(
                    chat_id,
                    "❌ ادمین یافت نشد"
                )

                return True

            admins.remove(target)

            save_admins(admins)

            send_message(
                chat_id,
                f"✅ @{target} حذف شد"
            )

            return True

        # ---------------- ADMIN LIST ----------------

        if text == "/admins":

            # فقط ادمین‌ها
            if not AdminHandler.is_admin(username):

                send_message(
                    chat_id,
                    "⛔ دسترسی ندارید"
                )

                return True

            admin_text = ""

            for admin in admins:

                admin_text += f"👤 @{admin}\n"

            send_message(
                chat_id,
                f"👮 لیست ادمین‌ها:\n\n{admin_text}"
            )

            return True
        
        return False
