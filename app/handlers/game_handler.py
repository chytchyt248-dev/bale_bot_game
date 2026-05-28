import random
import time

from app.services.bale_api import send_message
from app.handlers.admin_handler import AdminHandler

games = {}


class GameHandler:
    MAX_GUESSES = 5
    GAME_DURATION = 60 * 60 * 1
    NUMBER_GAME_POINTS = 10
    MAX_NUMBER = 1000

    @staticmethod
    def show_admin_panel(chat_id):
        send_message(
            chat_id,
            "🎮 پنل مدیریت بازی\n\nیک گزینه را انتخاب کنید:",
            reply_markup={
                "inline_keyboard": [
                    [
                        {"text": "🎯 بازی حدس عدد", "callback_data": "panel_number"},
                        {"text": "⚽ بازی پنالتی", "callback_data": "panel_penalty"}
                    ],
                    [
                        {"text": "🏆 تغییر امتیاز عدد", "callback_data": "set_number_points_panel"},
                        {"text": "🏆 تغییر امتیاز پنالتی", "callback_data": "set_penalty_points_panel"}
                    ],
                    [
                        {"text": "⏱ تغییر زمان بازی", "callback_data": "set_number_time_panel"},
                        {"text": "🎯 تغییر تعداد حدس", "callback_data": "set_guess_limit_panel"}
                    ]
                ]
            }
        )

    @staticmethod
    def get_main_keyboard():
        return {
            "inline_keyboard": [
                [
                    {"text": "🎮 شروع بازی", "callback_data": "gamenumber_start"},
                    {"text": "🛑 لغو بازی", "callback_data": "gamenumber_cancel"},
                ]
            ]
        }

    @staticmethod
    def get_number_keyboard(current_input=""):
        return {
            "inline_keyboard": [
                [
                    {"text": "1", "callback_data": "guess_1"},
                    {"text": "2", "callback_data": "guess_2"},
                    {"text": "3", "callback_data": "guess_3"},
                ],
                [
                    {"text": "4", "callback_data": "guess_4"},
                    {"text": "5", "callback_data": "guess_5"},
                    {"text": "6", "callback_data": "guess_6"},
                ],
                [
                    {"text": "7", "callback_data": "guess_7"},
                    {"text": "8", "callback_data": "guess_8"},
                    {"text": "9", "callback_data": "guess_9"},
                ],
                [
                    {"text": "0", "callback_data": "guess_0"},
                    {"text": "🧹 پاک", "callback_data": "guess_clear"},
                    {"text": "✅ ثبت حدس", "callback_data": "guess_submit"},
                ],
            ]
        }

    @staticmethod
    def finish_game(chat_id):
        game = games.get(chat_id)

        if not game:
            return

        target = game["number"]
        closest_user = game["closest_user"]
        closest_number = game.get("closest_number")

        if closest_user is None:
            send_message(
                chat_id,
                f"⌛ زمان بازی تمام شد!\n\n"
                f"هیچ‌کس شرکت نکرد.\n"
                f"✅ عدد صحیح: {target}"
            )
        else:
            # امتیاز به نزدیک‌ترین کاربر (اختیاری)
            from app.models.score_model import ScoreModel
            points = max(1, GameHandler.NUMBER_GAME_POINTS // 2)  # نصف امتیاز به نزدیک‌ترین
            
            result = ScoreModel.add_score(chat_id, closest_user, points)
            
            level_up_text = ""
            if result.get("level_up"):
                level_up = result["level_up"]
                level_up_text = f"\n✨ لول {level_up['old_level']} → لول {level_up['new_level']}!"
            
            send_message(
                chat_id,
                f"⌛ زمان بازی تمام شد!\n\n"
                f"🏆 نزدیک‌ترین کاربر:\n"
                f"@{closest_user}\n\n"
                f"🔢 عدد او: {closest_number}\n"
                f"✅ عدد صحیح: {target}\n\n"
                f"🎁 جایزه: +{points} امتیاز{level_up_text}"
            )

        del games[chat_id]
    @staticmethod
    def start_game(chat_id, username):
        if chat_id in games:
            send_message(chat_id, "🎮 بازی از قبل فعال است")
            return

        number = random.randint(1, GameHandler.MAX_NUMBER)

        games[chat_id] = {
            "number": number,
            "owner": username,
            "start_time": time.time(),
            "duration": GameHandler.GAME_DURATION,
            "guesses": {},
            "inputs": {},
            "closest_user": None,
            "closest_number": None,
            "closest_diff": 999999
        }

        # نمایش زمان به فرمت مناسب
        duration_minutes = GameHandler.GAME_DURATION // 60
        if duration_minutes >= 60:
            duration_hours = duration_minutes // 60
            duration_text = f"{duration_hours} ساعت"
        else:
            duration_text = f"{duration_minutes} دقیقه"

        send_message(
            chat_id,
            f"🎮 بازی توسط @{username} شروع شد!\n\n"
            f"🔢 یک عدد بین 1 تا {GameHandler.MAX_NUMBER} حدس بزنید.\n\n"
            f"⏳ زمان بازی: {duration_text}\n"
            f"🎯 هر نفر فقط {GameHandler.MAX_GUESSES} حدس دارد.\n"
            f"🏆 امتیاز برنده: {GameHandler.NUMBER_GAME_POINTS}\n\n"
            f"✏️ عدد مورد نظر را مستقیم در چت ارسال کنید."
        )

    @staticmethod
    def submit_guess(chat_id, username, display_name):
        game = games.get(chat_id)
        if not game:
            return

        now = time.time()
        passed = now - game["start_time"]

        if passed >= game["duration"]:
            GameHandler.finish_game(chat_id)
            return

        current_input = game["inputs"].get(username, "")

        if current_input == "":
            send_message(chat_id, f"❌ @{username} هنوز عددی وارد نکرده است.")
            return

        if not current_input.isdigit():
            send_message(chat_id, f"❌ ورودی @{username} نامعتبر است.")
            game["inputs"][username] = ""
            return

        guess = int(current_input)

        if guess < 1 or guess > GameHandler.MAX_NUMBER:
            send_message(chat_id, f"❌ @{username} عدد باید بین 1 تا {GameHandler.MAX_NUMBER} باشد.")
            game["inputs"][username] = ""
            return

        target = game["number"]

        if username not in game["guesses"]:
            game["guesses"][username] = 0

        if game["guesses"][username] >= GameHandler.MAX_GUESSES:
            send_message(
                chat_id,
                f"🔥 {display_name} سوخت!\n"
                f"شما فقط {GameHandler.MAX_GUESSES} بار می‌توانید حدس بزنید."
            )
            game["inputs"][username] = ""
            return

        game["guesses"][username] += 1
        remain = GameHandler.MAX_GUESSES - game["guesses"][username]

        if guess == target:
            # اضافه کردن امتیاز به برنده
            from app.models.score_model import ScoreModel
            
            points = GameHandler.NUMBER_GAME_POINTS
            result = ScoreModel.add_score(chat_id, username, points)
            
            level_up_text = ""
            if result.get("level_up"):
                level_up = result["level_up"]
                level_up_text = f"\n\n✨ **لول آپ!** ✨\nلول {level_up['old_level']} → لول {level_up['new_level']}"
            
            send_message(
                chat_id,
                f"🎉 @{username} برنده شد!\n\n"
                f"✅ عدد صحیح: {target}\n"
                f"🏆 +{GameHandler.NUMBER_GAME_POINTS} امتیاز\n"
                f"📊 امتیاز کل: {result['total_score']}\n"
                f"👑 لول: {result['new_level']}{level_up_text}"
            )
            del games[chat_id]
            return

        diff = abs(target - guess)

        if diff < game["closest_diff"]:
            game["closest_diff"] = diff
            game["closest_user"] = username
            game["closest_number"] = guess

        if guess < target:
            send_message(
                chat_id,
                f"❯ {display_name}: عدد بزرگ‌تر است 👆\n"
                f"🔢 حدس شما: {guess}\n"
                f"🎯 حدس باقی‌مانده: {remain}"
            )
        else:
            send_message(
                chat_id,
                f"❯ {display_name}: عدد کوچک‌تر است ⬇️\n"
                f"🔢 حدس شما: {guess}\n"
                f"🎯 حدس باقی‌مانده: {remain}"
            )

        game["inputs"][username] = ""
    @staticmethod
    def handle_callback(callback):
        data = callback.get("data", "")
        msg = callback.get("message", {})
        chat_id = msg.get("chat", {}).get("id")
        user = callback.get("from", {})

        if not chat_id:
            return

        username = user.get("username", "unknown")

        if data == "panel_number":
            send_message(chat_id, "/gamenumber")
            return

        if data == "panel_penalty":
            send_message(chat_id, "/penalty")
            return

        if data == "gamenumber_start":
            if not AdminHandler.is_admin(username):
                send_message(chat_id, f"⛔ @{username} فقط ادمین‌ها می‌توانند بازی را شروع کنند")
                return

            GameHandler.start_game(chat_id, username)
            return

        if data == "gamenumber_cancel":
            if not AdminHandler.is_admin(username):
                send_message(chat_id, f"⛔ @{username} فقط ادمین‌ها می‌توانند بازی را لغو کنند")
                return

            if chat_id not in games:
                send_message(chat_id, "❌ بازی فعالی وجود ندارد")
                return

            del games[chat_id]
            send_message(chat_id, f"🛑 بازی توسط @{username} لغو شد")
            return

    @staticmethod
    def cancel_game(chat_id, username):
        if chat_id not in games:
            send_message(chat_id, "❌ بازی فعالی وجود ندارد")
            return

        del games[chat_id]
        send_message(chat_id, f"🛑 بازی توسط @{username} لغو شد")

    @staticmethod
    def handle(chat_id, user, text):
        username = user.get("username", "unknown")

        # ========== دستور لغو بازی ==========
        if text == "/cancel" or text == "/لغو":
            if chat_id not in games:
                send_message(chat_id, "❌ هیچ بازی فعالی وجود ندارد.")
                return True
            
            # فقط ادمین یا شروع‌کننده بازی می‌تواند لغو کند
            game = games[chat_id]
            if not AdminHandler.is_admin(username) and game.get("owner") != username:
                send_message(chat_id, f"⛔ @{username} فقط ادمین یا شروع‌کننده بازی می‌تواند آن را لغو کند.")
                return True
            
            del games[chat_id]
            send_message(chat_id, f"🛑 بازی توسط @{username} لغو شد.")
            return True

        if text.startswith("/set_number_max"):
            if not AdminHandler.is_admin(username):
                send_message(chat_id, f"⛔ @{username} فقط ادمین می‌تواند این دستور را اجرا کند")
                return True

            parts = text.split()

            if len(parts) < 2:
                send_message(chat_id, "استفاده:\n/set_number_max 500")
                return True

            value = int(parts[1])

            if value < 10:
                send_message(chat_id, "❌ سقف عدد باید حداقل 10 باشد.")
                return True

            GameHandler.MAX_NUMBER = value

            send_message(chat_id, f"🎲 سقف عدد بازی شد 1 تا {GameHandler.MAX_NUMBER}")
            return True

        if text.startswith("/set_number_points"):
            if not AdminHandler.is_admin(username):
                send_message(chat_id, f"⛔ @{username} فقط ادمین می‌تواند امتیاز را تغییر دهد")
                return True

            parts = text.split()

            if len(parts) < 2:
                send_message(chat_id, "استفاده:\n/set_number_points 20")
                return True

            GameHandler.NUMBER_GAME_POINTS = int(parts[1])

            send_message(chat_id, f"🏆 امتیاز بازی عددی شد {GameHandler.NUMBER_GAME_POINTS}")
            return True

        if text == "/games":
            if not AdminHandler.is_admin(username):
                send_message(chat_id, f"⛔ @{username} فقط ادمین می‌تواند پنل را باز کند")
                return True

            GameHandler.show_admin_panel(chat_id)
            return True

        if text.startswith("/gamenumber"):
            if not AdminHandler.is_admin(username):
                send_message(chat_id, f"⛔ @{username} فقط ادمین‌ها می‌توانند بازی اجرا کنند")
                return True

            send_message(
                chat_id,
                "🎮 پنل بازی عدد\n\nبرای شروع یا لغو، از دکمه‌ها استفاده کنید.",
                reply_markup=GameHandler.get_main_keyboard()
            )
            return True

        if chat_id in games and text.isdigit():

            game = games[chat_id]

            display_name = user.get("first_name", "کاربر")

            guess = int(text)

            if guess < 1 or guess > GameHandler.MAX_NUMBER:
                send_message(chat_id, f"❌ عدد باید بین 1 تا {GameHandler.MAX_NUMBER} باشد.")
                return True

            # بررسی اینکه کاربر قبلاً حدس زده یا نه
            if username in game["guesses"] and game["guesses"][username] >= GameHandler.MAX_GUESSES:
                send_message(chat_id, f"🔥 {display_name} شما قبلاً {GameHandler.MAX_GUESSES} بار حدس زده‌اید و سوختید!")
                return True

            game["inputs"][username] = str(guess)
            GameHandler.submit_guess(chat_id, username, display_name)
            return True

        return False
