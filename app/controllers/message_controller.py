import time
import threading
import re

from app.models.user_model import UserModel
from app.services.logger import log
from app.services.bale_api import delete_message, send_message


class MessageController:

    bot_messages = {}

    @staticmethod
    def register_bot_message(chat_id, message_id):

        if chat_id not in MessageController.bot_messages:
            MessageController.bot_messages[chat_id] = []

        MessageController.bot_messages[chat_id].append(message_id)

        # اگر بیشتر از 3 پیام شد
        if len(MessageController.bot_messages[chat_id]) > 3:

            old_message = MessageController.bot_messages[chat_id].pop(0)

            try:
                delete_message(chat_id, old_message)
            except:
                pass

    @staticmethod
    def send_and_track(chat_id, text, reply_markup=None):

        result = send_message(
            chat_id,
            text,
            reply_markup=reply_markup
        )

        if isinstance(result, dict):

            msg = result.get("result", {})
            msg_id = msg.get("message_id")

            if msg_id:
                MessageController.register_bot_message(
                    chat_id,
                    msg_id
                )

        return result

    @staticmethod
    def auto_delete(chat_id, message_id):

        time.sleep(1)

        try:
            delete_message(chat_id, message_id)
        except:
            pass

    @staticmethod
    def handle(update):

        from app.handlers.penalty_handler import PenaltyHandler
        from app.handlers.commands import Commands
        from app.handlers.game_handler import GameHandler
        from app.handlers.admin_handler import AdminHandler
        from app.handlers.group_handler import GroupHandler
        from app.handlers.antilink_handler import AntiLinkHandler
        from app.handlers.panel_handler import PanelHandler

        try:

            callback = update.get("callback_query")

            if callback:

                if PanelHandler.handle_callback(callback):
                    return

                if GameHandler.handle_callback(callback):
                    return

                if PenaltyHandler.handle_callback(callback):
                    return

                return

            message = update.get("message")

            if not message:
                return

            message_id = message.get("message_id")

            chat = message.get("chat", {})
            user = message.get("from", {})

            chat_id = chat.get("id")

            if not chat_id:
                return

            text = message.get("text", "").strip()

            # سیستم ضد لینک
            antilink = AntiLinkHandler.handle(
                chat_id,
                message_id,
                user,
                text
            )

            if antilink:
                return

            # حذف خودکار دستورات
            if text.startswith("/") and message_id:

                threading.Thread(
                    target=MessageController.auto_delete,
                    args=(chat_id, message_id)
                ).start()

            username = user.get("username", "unknown")

            # پنل ادمین
            if text == "/panel":

                if not AdminHandler.is_admin(username):
                    return

                PanelHandler.show_admin_panel(chat_id)
                return

            if text == "":
                return

            # مدیریت پنل
            panel_used = PanelHandler.handle_text(
                chat_id,
                user,
                text
            )

            if panel_used:
                return

            log(f"{username}: {text}")

            # ثبت کاربر
            UserModel.add_user(
                str(chat_id),
                username
            )

            # سیستم بازی
            game_used = GameHandler.handle(
                chat_id,
                user,
                text
            )

            if game_used:
                return

            # سیستم جریمه
            penalty_used = PenaltyHandler.handle(
                chat_id,
                message_id,
                user,
                text
            )

            if penalty_used:
                return

            # مدیریت گروه
            group_used = GroupHandler.handle(
                chat_id,
                user,
                text
            )

            if group_used:
                return

            # مدیریت ادمین
            admin_used = AdminHandler.handle(
                chat_id,
                user,
                text
            )

            # ========== دستورات امتیاز و لول ==========

            if text in ["/score", "/امتیاز"]:
                from app.models.score_model import ScoreModel
                score_data = ScoreModel.get_user_score(chat_id, username)
                level_info = ScoreModel.get_level_info(score_data["level"])
                
                next_level_required = level_info["required_for_next"]
                current_score = score_data["total_score"]
                
                if level_info["max_score"] > level_info["min_score"]:
                    progress_percent = min(100, int((current_score - level_info["min_score"]) / (level_info["max_score"] - level_info["min_score"] + 1) * 100))
                else:
                    progress_percent = 100
                
                progress_bar = "█" * (progress_percent // 10) + "░" * (10 - (progress_percent // 10))
                
                send_message(
                    chat_id,
                    f"📊 **آمار شما**\n\n"
                    f"👤 کاربر: @{username}\n"
                    f"👑 لول: {score_data['level']}\n"
                    f"⭐ امتیاز کل: {score_data['total_score']}\n"
                    f"💰 امتیاز قابل استفاده: {score_data['score']}\n\n"
                    f"📈 پیشرفت به لول بعدی:\n"
                    f"`[{progress_bar}]` {progress_percent}%\n"
                    f"🔜 نیاز به {next_level_required - current_score} امتیاز دیگر برای لول {score_data['level'] + 1}"
                )
                return

            if text in ["/rank", "/رتبه"]:
                from app.models.score_model import ScoreModel
                rank = ScoreModel.get_user_rank(chat_id, username)
                score_data = ScoreModel.get_user_score(chat_id, username)
                
                send_message(
                    chat_id,
                    f"🏅 **رتبه شما**\n\n"
                    f"👤 @{username}\n"
                    f"📊 رتبه: {rank if rank else 'نامشخص'}\n"
                    f"⭐ امتیاز کل: {score_data['total_score']}\n"
                    f"👑 لول: {score_data['level']}"
                )
                return

            if text in ["/level", "/لول"]:
                from app.models.score_model import ScoreModel
                score_data = ScoreModel.get_user_score(chat_id, username)
                level_info = ScoreModel.get_level_info(score_data["level"])
                
                send_message(
                    chat_id,
                    f"👑 **لول {score_data['level']}**\n\n"
                    f"⭐ امتیاز مورد نیاز برای لول بعد: {level_info['required_for_next']}\n"
                    f"📊 محدوده لول {score_data['level']}: {level_info['min_score']} تا {level_info['max_score']}\n\n"
                    f"💡 هر بازی برنده شوید امتیاز بگیرید و لول خود را بالا ببرید!"
                )
                return

            if text.startswith("/leaderboard") or text == "/top" or text == "/برترین‌ها":
                from app.models.score_model import ScoreModel
                
                parts = text.split()
                limit = 10
                if len(parts) > 1 and parts[1].isdigit():
                    limit = min(int(parts[1]), 20)
                
                leaderboard = ScoreModel.get_leaderboard(chat_id, limit)
                
                if not leaderboard:
                    send_message(chat_id, "📊 هنوز هیچ امتیازی ثبت نشده است!")
                    return
                
                lb_text = "🏆 **جدول برترین‌ها** 🏆\n\n"
                
                medals = {1: "🥇", 2: "🥈", 3: "🥉"}
                
                for player in leaderboard:
                    medal = medals.get(player["rank"], "📌")
                    lb_text += f"{medal} #{player['rank']} @{player['username']}\n"
                    lb_text += f"   ⭐ {player['total_score']} امتیاز | 👑 لول {player['level']}\n\n"
                
                send_message(chat_id, lb_text)
                return
            
            if admin_used:
                return

            # دستورات عمومی
            Commands.handle(
                chat_id,
                text
            )

        except Exception as e:
            import traceback
            log(f"CONTROLLER ERROR: {e}")
            log(traceback.format_exc())

    @staticmethod
    def contains_link(text):

        link_pattern = r"(https?://|www\.|\.ir|\.com|\.org|\.net|\.ai|@)"

        return re.search(
            link_pattern,
            text.lower()
        )