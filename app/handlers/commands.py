from app.services.bale_api import send_message
from app.models.user_model import UserModel

class Commands:

    @staticmethod
    def handle(chat_id, text):
        from app.models.score_model import ScoreModel

        if text == "/start":
            send_message(chat_id, "ربات حرفه‌ای فعال شد ✅")
            return

        if text == "/ping":
            send_message(chat_id, "pong 🏓")
            return

        if text == "/users":
            count = UserModel.count_users()
            send_message(chat_id, f"تعداد کاربران: {count}")
            return

        if text == "/help" or text == "/راهنما":
            help_text = (
                "📘 **راهنمای جامع ربات**\n\n"
                "🔹 **دستورات عمومی:**\n"
                "/start - شروع ربات\n"
                "/ping - تست زنده بودن ربات\n"
                "/users - تعداد کاربران\n"
                "/score - نمایش امتیاز شما\n"
                "/rank - نمایش رتبه شما\n"
                "/level - نمایش لول شما\n"
                "/leaderboard - جدول برترین‌ها\n\n"
                "🎮 **بازی‌ها:**\n"
                "/gamenumber - شروع بازی حدس عدد\n"
                "/penalty - شروع تورنمنت پنالتی\n"
                "/cancel - لغو بازی فعال\n\n"
                "👮 **مدیریت ادمین:**\n"
                "/panel - پنل مدیریت\n"
                "/addadmin - اضافه کردن ادمین\n"
                "/deladmin - حذف ادمین\n"
                "/admins - لیست ادمین‌ها\n"
                "/games - پنل بازی‌ها\n\n"
                "⚙️ **تنظیمات بازی عدد (ادمین):**\n"
                "/set_number_max - تنظیم سقف عدد\n"
                "/set_number_points - تنظیم امتیاز برنده\n\n"
                "⚙️ **مدیریت امتیاز (ادمین):**\n"
                "/addscore - اضافه کردن امتیاز\n"
                "/resetscore - ریست امتیاز کاربر"
            )
            send_message(chat_id, help_text)
            return