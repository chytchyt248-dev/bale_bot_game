from app.services.bale_api import send_message
from app.handlers.admin_handler import AdminHandler
from app.handlers.game_handler import GameHandler
from app.handlers.game_handler import games

panel_waiting = {}


class PanelHandler:

    # =========================================================
    # پنل اصلی
    # =========================================================
    @staticmethod
    def show_admin_panel(chat_id):
        keyboard = {
            "inline_keyboard": [
                [
                    {"text": "🎯 بازی حدس عدد", "callback_data": "panel_number"},
                    {"text": "⚽ بازی پنالتی", "callback_data": "panel_penalty"}
                ],
                [
                    {"text": "⚙️ تنظیمات بازی عدد", "callback_data": "panel_number_settings"},
                    {"text": "⚙️ تنظیمات پنالتی", "callback_data": "panel_penalty_settings"}
                ],
                [
                    {"text": "ℹ️ راهنما", "callback_data": "panel_help"},
                    {"text": "🔙 بستن", "callback_data": "close_panel"}
                ]
            ]
        }
        send_message(chat_id, "🛠 **پنل مدیریت بازی‌ها**\n\n🔹 یک گزینه را انتخاب کنید:", reply_markup=keyboard)

    # =========================================================
    # پنل تنظیمات پنالتی
    # =========================================================
    @staticmethod
    def show_penalty_settings_panel(chat_id):
        from app.handlers.penalty_handler import PenaltyHandler
        
        keyboard = {
            "inline_keyboard": [
                [
                    {"text": "🏆 تغییر امتیاز پنالتی", "callback_data": "set_penalty_points_panel"}
                ],
                [
                    {"text": "🎯 تغییر حداکثر بازیکن", "callback_data": "set_team_size_panel"},
                    {"text": "⚽ تغییر تعداد راندها", "callback_data": "set_max_rounds_panel"}
                ],
                [
                    {"text": "🔙 بازگشت", "callback_data": "back_to_main_panel"}
                ]
            ]
        }
        
        text = (
            "⚙️ **تنظیمات بازی پنالتی**\n\n"
            f"🏆 امتیاز هر بازیکن برنده: `{PenaltyHandler.PENALTY_WIN_POINTS}`\n"
            f"🎯 حداکثر بازیکن در هر تیم: `{PenaltyHandler.MAX_TEAM_SIZE}`\n"
            f"⚽ تعداد راندها: `{PenaltyHandler.MAX_ROUNDS}`"
        )
        
        send_message(chat_id, text, reply_markup=keyboard)

    # =========================================================
    # پنل راهنما
    # =========================================================
    @staticmethod
    def show_help_panel(chat_id):
        keyboard = {
            "inline_keyboard": [
                [
                    {"text": "🔙 بازگشت", "callback_data": "back_to_main_panel"}
                ]
            ]
        }
        
        text = (
            "📘 **راهنمای جامع ربات**\n\n"
            "🎯 **بازی حدس عدد:**\n"
            "• عددی بین 1 تا سقف تعیین شده حدس بزنید\n"
            "• هر نفر تعداد حدس محدود دارد\n"
            "• به برنده امتیاز تعلق می‌گیرد\n"
            "• در پایان زمان، نزدیک‌ترین حدس نیز جایزه می‌گیرد\n\n"
            "⚽ **بازی پنالتی:**\n"
            "• در تیم‌های ایرانی عضو شوید\n"
            "• هر تیم حداکثر ۲ بازیکن\n"
            "• تیم برنده به مرحله بعد می‌رود\n"
            "• هر بازیکن تیم برنده امتیاز می‌گیرد\n\n"
            "📊 **سیستم امتیازدهی:**\n"
            "• هر برد امتیاز دارد\n"
            "• با جمع امتیاز لول شما بالا می‌رود\n"
            "• هر لول نیاز به دو برابر امتیاز قبلی دارد\n\n"
            "👑 **لول‌ها:**\n"
            "لول 1: 0-99 امتیاز\n"
            "لول 2: 100-199 امتیاز\n"
            "لول 3: 200-399 امتیاز\n"
            "لول 4: 400-799 امتیاز\n"
            "لول 5: 800-1599 امتیاز\n"
            "لول 6: 1600-3199 امتیاز\n"
            "و الی آخر...\n\n"
            "💡 **دستورات مفید:**\n"
            "/score - نمایش امتیاز شما\n"
            "/rank - نمایش رتبه شما\n"
            "/level - نمایش لول شما\n"
            "/leaderboard - جدول برترین‌ها"
        )
        send_message(chat_id, text, reply_markup=keyboard)

    # =========================================================
    # پنل بازی عدد
    # =========================================================
    @staticmethod
    def show_number_panel(chat_id):
        keyboard = {
            "inline_keyboard": [
                [
                    {"text": "🎮 شروع بازی عدد", "callback_data": "start_number_game"},
                    {"text": "🛑 لغو بازی عدد", "callback_data": "cancel_number_game"}
                ],
                [
                    {"text": "⚙️ تنظیمات", "callback_data": "panel_number_settings"}
                ],
                [
                    {"text": "🔙 بازگشت", "callback_data": "back_to_main_panel"}
                ]
            ]
        }

        send_message(
            chat_id,
            "🎯 **پنل بازی حدس عدد**\n\n"
            "🔹 شروع کنید یا تنظیمات را تغییر دهید:",
            reply_markup=keyboard
        )

    # =========================================================
    # پنل بازی پنالتی
    # =========================================================
    @staticmethod
    def show_penalty_panel(chat_id):
        keyboard = {
            "inline_keyboard": [
                [
                    {"text": "🚀 شروع تورنمنت پنالتی", "callback_data": "start_penalty_game"}
                ],
                [
                    {"text": "🔙 بازگشت", "callback_data": "back_to_main_panel"}
                ]
            ]
        }

        send_message(
            chat_id,
            "⚽ **پنل بازی پنالتی**\n\n"
            "🔹 برای شروع تورنمنت پنالتی کلیک کنید:\n"
            "• پس از شروع، بازیکنان می‌توانند در تیم‌ها عضو شوند\n"
            "• هر تیم حداکثر ۲ بازیکن\n"
            "• مسابقات به صورت حذفی برگزار می‌شود",
            reply_markup=keyboard
        )

    # =========================================================
    # پنل تنظیمات بازی عدد
    # =========================================================
    @staticmethod
    def show_number_settings_panel(chat_id):
        keyboard = {
            "inline_keyboard": [
                [
                    {"text": "🏆 تغییر امتیاز", "callback_data": "set_number_points_panel"},
                    {"text": "⏱ تغییر زمان", "callback_data": "set_number_time_panel"}
                ],
                [
                    {"text": "🔢 تغییر تعداد حدس", "callback_data": "set_guess_limit_panel"},
                    {"text": "🎲 تغییر سقف عدد", "callback_data": "set_number_max_panel"}
                ],
                [
                    {"text": "🔙 بازگشت", "callback_data": "panel_number"},
                    {"text": "ℹ️ راهنما", "callback_data": "panel_help"}
                ]
            ]
        }

        duration_minutes = GameHandler.GAME_DURATION // 60
        if duration_minutes >= 60:
            duration_hours = duration_minutes // 60
            duration_remain_minutes = duration_minutes % 60
            if duration_remain_minutes > 0:
                duration_text = f"{duration_hours} ساعت و {duration_remain_minutes} دقیقه"
            else:
                duration_text = f"{duration_hours} ساعت"
        else:
            duration_text = f"{duration_minutes} دقیقه"

        text = (
            "⚙️ **تنظیمات بازی حدس عدد**\n\n"
            f"🏆 امتیاز برنده: `{GameHandler.NUMBER_GAME_POINTS}`\n"
            f"⏱ زمان بازی: `{duration_text}`\n"
            f"🔢 تعداد حدس هر نفر: `{GameHandler.MAX_GUESSES}`\n"
            f"🎲 محدوده اعداد: `1 تا {GameHandler.MAX_NUMBER}`"
        )

        send_message(chat_id, text, reply_markup=keyboard)

    # =========================================================
    # مدیریت Callback
    # =========================================================
    @staticmethod
    def handle_callback(callback):
        data = callback.get("data", "")
        msg = callback.get("message", {})
        user = callback.get("from", {})
        chat_id = msg.get("chat", {}).get("id")
        username = user.get("username", "unknown")

        if not chat_id:
            return False

        # ========== بستن پنل ==========
        if data == "close_panel":
            send_message(chat_id, "🔒 پنل بسته شد.")
            return True

        # ========== تنظیمات پنالتی ==========
        if data == "panel_penalty_settings":
            PanelHandler.show_penalty_settings_panel(chat_id)
            return True

        if data == "set_penalty_points_panel":
            panel_waiting[chat_id] = {
                "action": "set_penalty_points",
                "admin": username
            }
            send_message(chat_id, "🏆 **امتیاز جدید بازی پنالتی را به صورت عدد ارسال کنید:**\n(مثال: 20)")
            return True

        if data == "set_team_size_panel":
            panel_waiting[chat_id] = {
                "action": "set_team_size",
                "admin": username
            }
            send_message(chat_id, "🎯 **حداکثر تعداد بازیکن در هر تیم را ارسال کنید:**\n(مثال: 2)")
            return True

        if data == "set_max_rounds_panel":
            panel_waiting[chat_id] = {
                "action": "set_max_rounds",
                "admin": username
            }
            send_message(chat_id, "⚽ **تعداد راندهای هر مسابقه را ارسال کنید:**\n(مثال: 5)")
            return True

        # ========== عبور callback های بازی پنالتی ==========
        if (
            data.startswith("join_")
            or data in ["چپ", "وسط", "راست"]
            or data in ["begin_tournament", "cancel_tournament"]
        ):
            return False

        # ========== پنل راهنما ==========
        if data == "panel_help":
            PanelHandler.show_help_panel(chat_id)
            return True

        # ========== بررسی ادمین برای بقیه گزینه‌ها ==========
        if not AdminHandler.is_admin(username):
            send_message(
                chat_id,
                f"⛔ @{username} فقط ادمین‌ها به پنل مدیریت دسترسی دارند."
            )
            return True

        # ========== ناوبری اصلی ==========
        if data == "panel_number":
            PanelHandler.show_number_panel(chat_id)
            return True

        if data == "panel_penalty":
            PanelHandler.show_penalty_panel(chat_id)
            return True

        if data == "panel_number_settings":
            PanelHandler.show_number_settings_panel(chat_id)
            return True

        if data == "back_to_main_panel":
            PanelHandler.show_admin_panel(chat_id)
            return True

        # ========== شروع / لغو بازی عدد ==========
        if data == "start_number_game":
            if chat_id in games:
                send_message(chat_id, "🎮 یک بازی در حال حاضر فعال است!")
                return True
            GameHandler.start_game(chat_id, username)
            return True

        if data == "cancel_number_game":
            if chat_id in games:
                del games[chat_id]
                send_message(chat_id, "🛑 **بازی عدد لغو شد.**")
            else:
                send_message(chat_id, "ℹ️ هیچ بازی فعالی وجود ندارد.")
            return True

        # ========== شروع پنالتی ==========
        if data == "start_penalty_game":
            from app.handlers.penalty_handler import PenaltyHandler
            fake_user = {"username": username}
            PenaltyHandler.handle(chat_id, None, fake_user, "/penalty")
            return True

        # ========== تنظیمات بازی عدد ==========
        if data == "set_number_points_panel":
            panel_waiting[chat_id] = {
                "action": "set_number_points",
                "admin": username
            }
            send_message(chat_id, "🏆 **امتیاز جدید بازی عدد را ارسال کنید:**\n(مثال: 10)")
            return True

        if data == "set_number_time_panel":
            panel_waiting[chat_id] = {
                "action": "set_number_time",
                "admin": username
            }
            send_message(chat_id, "⏱ **زمان جدید بازی را به دقیقه ارسال کنید:**\n(مثال: 30)")
            return True

        if data == "set_guess_limit_panel":
            panel_waiting[chat_id] = {
                "action": "set_guess_limit",
                "admin": username
            }
            send_message(chat_id, "🔢 **تعداد حدس جدید برای هر نفر را ارسال کنید:**\n(مثال: 5)")
            return True

        if data == "set_number_max_panel":
            panel_waiting[chat_id] = {
                "action": "set_number_max",
                "admin": username
            }
            send_message(chat_id, "🎲 **سقف عدد جدید را ارسال کنید:**\n(مثال: 1000)")
            return True

        return False

    # =========================================================
    # دریافت متن تنظیمات
    # =========================================================
    @staticmethod
    def handle_text(chat_id, user, text):
        username = user.get("username", "unknown")

        if chat_id not in panel_waiting:
            return False

        state = panel_waiting[chat_id]

        if state["admin"] != username:
            send_message(
                chat_id,
                f"⛔ @{username} فقط ادمینی که تنظیمات را باز کرده می‌تواند مقدار وارد کند."
            )
            return True

        if not text.isdigit():
            send_message(chat_id, "❌ لطفاً فقط عدد ارسال کنید.")
            return True

        value = int(text)
        action = state["action"]

        # ========== تنظیمات پنالتی ==========
        if action == "set_penalty_points":
            if value < 1:
                send_message(chat_id, "❌ امتیاز باید حداقل 1 باشد.")
                return True
            
            from app.handlers.penalty_handler import PenaltyHandler
            PenaltyHandler.PENALTY_WIN_POINTS = value
            send_message(chat_id, f"✅ امتیاز بازی پنالتی به **{value}** تغییر کرد.")
            
            del panel_waiting[chat_id]
            PanelHandler.show_penalty_settings_panel(chat_id)
            return True

        if action == "set_team_size":
            if value < 1 or value > 5:
                send_message(chat_id, "❌ تعداد بازیکن باید بین 1 تا 5 باشد.")
                return True
            
            from app.handlers.penalty_handler import PenaltyHandler
            PenaltyHandler.MAX_TEAM_SIZE = value
            send_message(chat_id, f"✅ حداکثر بازیکن در هر تیم به **{value}** تغییر کرد.")
            
            del panel_waiting[chat_id]
            PanelHandler.show_penalty_settings_panel(chat_id)
            return True

        if action == "set_max_rounds":
            if value < 1 or value > 10:
                send_message(chat_id, "❌ تعداد راندها باید بین 1 تا 10 باشد.")
                return True
            
            from app.handlers.penalty_handler import PenaltyHandler
            PenaltyHandler.MAX_ROUNDS = value
            send_message(chat_id, f"✅ تعداد راندهای هر مسابقه به **{value}** تغییر کرد.")
            
            del panel_waiting[chat_id]
            PanelHandler.show_penalty_settings_panel(chat_id)
            return True

        # ========== تنظیمات بازی عدد ==========
        if action == "set_number_points":
            if value < 1:
                send_message(chat_id, "❌ امتیاز باید حداقل 1 باشد.")
                return True

            GameHandler.NUMBER_GAME_POINTS = value
            send_message(chat_id, f"✅ امتیاز بازی عدد به **{value}** تغییر کرد.")

        elif action == "set_number_time":
            if value < 1:
                send_message(chat_id, "❌ زمان باید حداقل 1 دقیقه باشد.")
                return True

            GameHandler.GAME_DURATION = value * 60
            if value >= 60:
                hours = value // 60
                mins = value % 60
                if mins > 0:
                    time_text = f"{hours} ساعت و {mins} دقیقه"
                else:
                    time_text = f"{hours} ساعت"
            else:
                time_text = f"{value} دقیقه"
            send_message(chat_id, f"✅ زمان بازی عدد به **{time_text}** تغییر کرد.")

        elif action == "set_guess_limit":
            if value < 1:
                send_message(chat_id, "❌ تعداد حدس باید حداقل 1 باشد.")
                return True

            GameHandler.MAX_GUESSES = value
            send_message(chat_id, f"✅ تعداد حدس هر نفر به **{value}** تغییر کرد.")

        elif action == "set_number_max":
            if value < 10:
                send_message(chat_id, "❌ سقف عدد باید حداقل 10 باشد.")
                return True

            GameHandler.MAX_NUMBER = value
            send_message(chat_id, f"✅ محدوده اعداد به **1 تا {value}** تغییر کرد.")

        else:
            send_message(chat_id, "❌ عمل نامعتبر است.")
            return True

        del panel_waiting[chat_id]
        PanelHandler.show_number_settings_panel(chat_id)
        return True