import random
import time
from app.services.bale_api import send_message, delete_message
from app.handlers.admin_handler import AdminHandler

penalty_games = {}
last_penalty_msg_id = {}


class PenaltyHandler:

    # ---------- تنظیمات ثابت ----------
    MAX_ROUNDS = 5           # تعداد راندهای هر مسابقه (هر تیم ۵ بار شوت می‌زند)
    PENALTY_WIN_POINTS = 15  # امتیاز برنده
    MAX_TEAM_SIZE = 2        # حداکثر بازیکن در هر تیم

    DIRECTIONS = ["چپ", "وسط", "راست"]

    # ---------- ۵ تیم ایرانی برای تورنمنت ----------
    IRAN_TEAMS = [
        "استقلال",
        "پرسپولیس",
        "سپاهان",
        "تراکتور",
        "ذوب‌آهن"
    ]

    # ============================================================
    # شروع بازی (دستور /penalty)
    # ============================================================
    @staticmethod
    def handle(chat_id, message_id, user, text):
        """
        شروع تورنمنت پنالتی توسط ادمین.
        - فقط ادمین می‌تواند /penalty بزند.
        - اگر یک تورنمنت در حال اجراست، شروع مجدد ممکن نیست.
        """
        username = user.get("username", "unknown")

        if text == "/penalty":

            if not AdminHandler.is_admin(username):
                send_message(
                    chat_id,
                    f"⛔ @{username} فقط مدیران اجازه شروع بازی پنالتی را دارند."
                )
                return True


            if chat_id in penalty_games:
                send_message(chat_id, "⚠️ یک تورنمنت در حال انجام است.")
                return True

            # ---------- ساختار داده تورنمنت ----------
            penalty_games[chat_id] = {
                "phase": "team_select",          # team_select | playing | finished
                "admin": username,                # ادمین تورنمنت
                "teams": {t: [] for t in PenaltyHandler.IRAN_TEAMS},  # تیم‌ها و بازیکنان
                "alive": PenaltyHandler.IRAN_TEAMS.copy(),            # تیم‌های باقی‌مانده
                "current_match": None,            # [تیم_میزبان, تیم_میهمان]
                "score_a": 0,                     # امتیاز تیم میزبان
                "score_b": 0,                     # امتیاز تیم میهمان
                "round": 0,                       # راند فعلی مسابقه
                "shooter": None,                  # یوزرنیم شوت‌زن فعلی
                "keeper": None,                   # یوزرنیم دروازه‌بان فعلی
                "shot_dir": None,                 # جهت انتخاب‌شده توسط شوت‌زن
                "keep_dir": None,                 # جهت انتخاب‌شده توسط دروازه‌بان
                "match_history": [],              # تاریخچه مسابقات
                "bracket": []                     # براکت تورنمنت
            }

            # نمایش پنل انتخاب تیم
            PenaltyHandler._show_teams_for_join(chat_id, username)
            return True

        return False

    # ============================================================
    # ارسال هوشمند پیام (حذف یا ارسال جدید برای جلوگیری از اسپم)
    # ============================================================
    @staticmethod
    def _send_or_edit(chat_id, text, reply_markup=None):
        """
        اگر پیام قبلی موجود باشد، آن را حذف می‌کند و پیام جدید می‌فرستد.
        این کار از شلوغ شدن چت جلوگیری می‌کند.
        """
        old_msg_id = last_penalty_msg_id.get(chat_id)

        if old_msg_id is not None:
            try:
                delete_message(chat_id, old_msg_id)
            except Exception:
                pass  # اگر پیام قبلاً حذف شده باشد، نادیده می‌گیریم

        result = send_message(chat_id, text, reply_markup=reply_markup)

        # ذخیره message_id پیام جدید
        if isinstance(result, dict):
            msg_id = result.get("message_id")
            if msg_id:
                last_penalty_msg_id[chat_id] = msg_id

    # ============================================================
    # نمایش پنل انتخاب تیم
    # ============================================================
    @staticmethod
    def _show_teams_for_join(chat_id, current_username=None):
        """
        نمایش ۵ تیم ایرانی با دکمه‌های عضویت.
        - دکمه‌های شروع/لغو تورنمنت فقط برای ادمین نمایش داده می‌شود.
        - تعداد بازیکنان هر تیم روی دکمه نمایش داده می‌شود.
        """
        game = penalty_games.get(chat_id)
        if not game:
            return

        admin = game["admin"]
        keyboard_rows = []

        # ---------- دکمه‌های تیم‌ها (برای همه قابل مشاهده است) ----------
        for team_name in PenaltyHandler.IRAN_TEAMS:
            members = game["teams"].get(team_name, [])
            count = len(members)

            if count < PenaltyHandler.MAX_TEAM_SIZE:
                btn_text = f"{team_name} ({count}/{PenaltyHandler.MAX_TEAM_SIZE})"
                callback_data = f"join_{team_name}"
            else:
                btn_text = f"❌ {team_name} (پر)"
                callback_data = "full_team"

            keyboard_rows.append([{"text": btn_text, "callback_data": callback_data}])

        # ---------- دکمه‌های کنترلی (فقط برای ادمین) ----------
        if current_username == admin:
            keyboard_rows.append([
                {"text": "🚀 شروع تورنمنت", "callback_data": "begin_tournament"},
                {"text": "❌ لغو تورنمنت", "callback_data": "cancel_tournament"}
            ])

        # ---------- ساخت متن وضعیت تیم‌ها ----------
        team_lines = []
        for team_name in PenaltyHandler.IRAN_TEAMS:
            members = game["teams"].get(team_name, [])
            if members:
                members_text = "، ".join([f"@{m}" for m in members])
                team_lines.append(f"✅ **{team_name}**: {members_text}")
            else:
                team_lines.append(f"⬜ **{team_name}**: خالی")

        teams_status = "\n".join(team_lines)

        text = (
            "🇮🇷 **تورنمنت پنالتی**\n\n"
            "⬇️ یک تیم را انتخاب کنید (حداکثر ۲ بازیکن در هر تیم):\n\n"
            f"{teams_status}\n\n"
            "⏳ منتظر شروع توسط ادمین..."
        )

        PenaltyHandler._send_or_edit(
            chat_id,
            text,
            reply_markup={"inline_keyboard": keyboard_rows}
        )

    # ============================================================
    # مدیریت callbackها
    # ============================================================
    @staticmethod
    def handle_callback(callback):
        data = callback.get("data")
        msg = callback.get("message", {})
        chat_id = msg.get("chat", {}).get("id")
        user = callback.get("from", {})
        username = user.get("username", "unknown")

        if not chat_id:
            return False

        game = penalty_games.get(chat_id)
        if not game:
            return False

        # ----------------------------------------------------------
        # 1️⃣ لغو تورنمنت (فقط ادمین)
        # ----------------------------------------------------------
        if data == "cancel_tournament":

            if username != game["admin"]:
                send_message(
                    chat_id,
                    f"⛔ @{username} فقط مدیر تورنمنت (@{game['admin']}) می‌تواند آن را لغو کند."
                )
                return True

            # پاک کردن کامل تورنمنت
            del penalty_games[chat_id]

            if chat_id in last_penalty_msg_id:
                del last_penalty_msg_id[chat_id]

            send_message(chat_id, "🛑 **تورنمنت پنالتی لغو شد.**")

            return True


        # ----------------------------------------------------------
        # 2️⃣ عضویت در تیم‌ها
        # ----------------------------------------------------------
        if data.startswith("join_"):

            # اگر فاز انتخاب تیم تمام شده، اجازه نده
            if game["phase"] != "team_select":
                send_message(chat_id, "⛔ زمان انتخاب تیم به پایان رسیده است.")
                return True

            team = data.replace("join_", "")

            # بررسی وجود تیم
            if team not in game["teams"]:
                send_message(chat_id, "❌ تیم نامعتبر است.")
                return True

            # بررسی ظرفیت تیم
            if len(game["teams"][team]) >= PenaltyHandler.MAX_TEAM_SIZE:
                send_message(chat_id, f"❌ تیم **{team}** پر شده است.")
                # رفرش پنل
                PenaltyHandler._show_teams_for_join(chat_id, username)
                return True

            # بررسی اینکه کاربر قبلاً در تیمی عضو نشده باشد
            for t_name, t_members in game["teams"].items():
                if username in t_members:
                    send_message(chat_id, f"⚠️ @{username} قبلاً در تیم **{t_name}** عضو است.")
                    return True

            # ثبت عضویت
            game["teams"][team].append(username)
            send_message(chat_id, f"✅ @{username} به تیم **{team}** پیوست.")

            # رفرش پنل
            PenaltyHandler._show_teams_for_join(chat_id, username)
            return True

        # ----------------------------------------------------------
        # 3️⃣ شروع تورنمنت (فقط ادمین)
        # ----------------------------------------------------------
        if data == "begin_tournament":

            if username != game["admin"]:
                send_message(
                    chat_id,
                    f"⛔ @{username} فقط مدیر تورنمنت (@{game['admin']}) می‌تواند تورنمنت را شروع کند."
                )
                return True

            # فیلتر تیم‌های دارای بازیکن
            alive_teams = [
                t for t in game["alive"]
                if len(game["teams"].get(t, [])) > 0
            ]

            if len(alive_teams) < 2:
                send_message(chat_id, "⚠️ حداقل دو تیم باید بازیکن داشته باشند.")
                return True

            game["alive"] = alive_teams
            game["phase"] = "playing"

            game["bracket"] = alive_teams.copy()

            send_message(
                chat_id,
                "🏁 **تورنمنت پنالتی آغاز شد!**\n\n"
                f"تعداد تیم‌های شرکت‌کننده: {len(alive_teams)}\n"
                f"تیم‌ها: {', '.join(alive_teams)}\n\n"
                "⚔️ **نحوه برگزاری:** مسابقات حذفی مستقیم"
            )

            PenaltyHandler._start_next_match(chat_id)

            return True

        # ----------------------------------------------------------
        # 4️⃣ انتخاب جهت شوت / سیو
        # ----------------------------------------------------------
        if data in PenaltyHandler.DIRECTIONS:

            shooter = game.get("shooter")
            keeper = game.get("keeper")

            # اگر کاربر شوت‌زن یا دروازه‌بان نیست → هیچ کاری نکن
            if username != shooter and username != keeper:
                return True

            PenaltyHandler._select_direction(chat_id, username, data)
            return True


        return False

    # ============================================================
    # شروع مسابقه جدید (حذفی)
    # ============================================================
    @staticmethod
    def _start_next_match(chat_id):
        """
        دو تیم را به صورت تصادفی از لیست تیم‌های زنده انتخاب می‌کند.
        اگر فقط یک تیم باقی مانده باشد، آن تیم قهرمان می‌شود.
        """
        game = penalty_games.get(chat_id)
        if not game:
            return

        alive = game["alive"]

        # اگر فقط یک تیم باقی مانده → قهرمان
        if len(alive) == 1:
            champion = alive[0]
            champion_members = game["teams"].get(champion, [])

            members_text = "، ".join([f"@{m}" for m in champion_members]) if champion_members else "بدون بازیکن"

            send_message(
                chat_id,
                "🏆 **🏆🏆🏆 قهرمان تورنمنت 🏆🏆🏆**\n\n"
                f"🥇 **{champion}**\n"
                f"👥 بازیکنان: {members_text}\n\n"
                f"🎉 تبریک به تیم {champion}!"
            )

            # پاک کردن تورنمنت
            del penalty_games[chat_id]
            if chat_id in last_penalty_msg_id:
                del last_penalty_msg_id[chat_id]
            return

        # انتخاب دو تیم تصادفی
        t1, t2 = random.sample(alive, 2)

        game["current_match"] = [t1, t2]
        game["score_a"] = 0
        game["score_b"] = 0
        game["round"] = 0
        game["shooter"] = None
        game["keeper"] = None
        game["shot_dir"] = None
        game["keep_dir"] = None

        # بازیکنان دو تیم
        t1_members = game["teams"].get(t1, [])
        t2_members = game["teams"].get(t2, [])

        send_message(
            chat_id,
            "⚔️ **مسابقه جدید**\n\n"
            f"🔵 **{t1}** (بازیکنان: {', '.join([f'@{m}' for m in t1_members]) if t1_members else 'خالی'})\n"
            f"  VS\n"
            f"🔴 **{t2}** (بازیکنان: {', '.join([f'@{m}' for m in t2_members]) if t2_members else 'خالی'})\n\n"
            f"⏳ اولین راند شروع می‌شود..."
        )

        # شروع راند اول
        PenaltyHandler._next_round(chat_id)

    # ============================================================
    # راند جدید مسابقه
    # ============================================================
    @staticmethod
    def _next_round(chat_id):
        """
        یک راند جدید از ضربات پنالتی را شروع می‌کند.
        - راندهای فرد: تیم A شوت می‌زند
        - راندهای زوج: تیم B شوت می‌زند
        - شوت‌زن و دروازه‌بان به صورت تصادفی از بازیکنان تیم انتخاب می‌شوند
        """
        game = penalty_games.get(chat_id)
        if not game:
            return

        game["round"] += 1

        # اگر به حداکثر راندها رسیدیم، مسابقه تمام است
        if game["round"] > PenaltyHandler.MAX_ROUNDS * 2:
            PenaltyHandler._finish_match(chat_id)
            return

        team_a, team_b = game["current_match"]

        # راندهای فرد: تیم A شوت‌زن، تیم B دروازه‌بان
        # راندهای زوج: تیم B شوت‌زن، تیم A دروازه‌بان
        if game["round"] % 2 == 1:
            shooters = game["teams"].get(team_a, [])
            keepers = game["teams"].get(team_b, [])
            shooter_team = team_a
            keeper_team = team_b
        else:
            shooters = game["teams"].get(team_b, [])
            keepers = game["teams"].get(team_a, [])
            shooter_team = team_b
            keeper_team = team_a

        if not shooters or not keepers:
            send_message(chat_id, "⚠️ یکی از تیم‌ها بازیکن کافی ندارد. مسابقه لغو شد.")
            # حذف تورنمنت
            del penalty_games[chat_id]
            if chat_id in last_penalty_msg_id:
                del last_penalty_msg_id[chat_id]
            return

        # انتخاب تصادفی شوت‌زن و دروازه‌بان
        game["shooter"] = random.choice(shooters)
        game["keeper"] = random.choice(keepers)
        game["shot_dir"] = None
        game["keep_dir"] = None

        # دکمه‌های انتخاب جهت
        keyboard = {
            "inline_keyboard": [
                [
                    {"text": "⬅ چپ", "callback_data": "چپ"},
                    {"text": "⬆ وسط", "callback_data": "وسط"},
                    {"text": "➡ راست", "callback_data": "راست"}
                ]
            ]
        }

        # نمایش پیام راند
        round_text = (
            f"🎯 **راند {game['round']} از {PenaltyHandler.MAX_ROUNDS * 2}**\n\n"
            f"⚽ **شوت‌زن:** @{game['shooter']} ({shooter_team})\n"
            f"🧤 **دروازه‌بان:** @{game['keeper']} ({keeper_team})\n\n"
            f"⬇️ هر دو نفر جهت خود را انتخاب کنید:"
        )

        PenaltyHandler._send_or_edit(chat_id, round_text, reply_markup=keyboard)

    # ============================================================
    # انتخاب جهت توسط بازیکن
    # ============================================================

    @staticmethod
    def _select_direction(chat_id, username, direction):
        """
        ثبت جهت انتخاب‌شده توسط شوت‌زن یا دروازه‌بان.
        اگر کاربر نقشی نداشته باشد، هیچ پیامی ارسال نمی‌شود (بی‌صدا).
        """
        game = penalty_games.get(chat_id)
        if not game:
            return

        if game["phase"] != "playing":
            return

        # بررسی اینکه کاربر در این راند نقشی دارد یا خیر
        # اگر نقش ندارد، بدون ارسال پیام فقط از تابع خارج می‌شویم
        if username != game["shooter"] and username != game["keeper"]:
            return


        # ثبت جهت شوت‌زن
        if username == game["shooter"] and game["shot_dir"] is None:
            game["shot_dir"] = direction
            send_message(chat_id, f"⚽ @{username} **شوت خود را انتخاب کرد.** ✅")

        # ثبت جهت دروازه‌بان
        elif username == game["keeper"] and game["keep_dir"] is None:
            game["keep_dir"] = direction
            send_message(chat_id, f"🧤 @{username} **جهت سیو را انتخاب کرد.** ✅")

        else:
            # اینجا هم می‌توانید این پیام را بردارید تا کلاً کاربر بی‌صدا شود
            # send_message(chat_id, "ℹ️ شما قبلاً جهت خود را انتخاب کرده‌اید.")
            return

        # اگر هر دو نفر انتخاب کردند، راند را پردازش کن
        if game["shot_dir"] is not None and game["keep_dir"] is not None:
            PenaltyHandler._process_round(chat_id)


    # ============================================================
    # پردازش نتیجه راند
    # ============================================================
    @staticmethod
    def _process_round(chat_id):
        """
        نتیجه راند را مشخص می‌کند:
        - اگر جهت شوت‌زن با دروازه‌بان یکی باشد → مهار شد
        - اگر متفاوت باشد → گل
        امتیاز به تیم مربوطه اضافه می‌شود.
        """
        game = penalty_games.get(chat_id)
        if not game:
            return

        shot_dir = game["shot_dir"]
        keep_dir = game["keep_dir"]

        if shot_dir is None or keep_dir is None:
            return  # هنوز هر دو نفر انتخاب نکرده‌اند

        # تشخیص گل یا مهار
        goal = (shot_dir != keep_dir)

        # نام تیم‌ها
        team_a_name, team_b_name = game["current_match"]

        # انیمیشن متنی
        animation_frames = [
            "⚽_______🥅",
            "__⚽_____🥅",
            "____⚽___🥅",
            "______⚽_🥅",
            "________⚽🥅"
        ]

        for frame in animation_frames:
            send_message(chat_id, f"`{frame}`")
            time.sleep(0.4)

        # ثبت امتیاز
        if game["round"] % 2 == 1:
            # تیم A شوت زده
            if goal:
                game["score_a"] += 1
                result_msg = "🔥 **گلللللل!** ⚽"
            else:
                result_msg = "🧤 **مهار شد!** 👏"
        else:
            # تیم B شوت زده
            if goal:
                game["score_b"] += 1
                result_msg = "🔥 **گلللللل!** ⚽"
            else:
                result_msg = "🧤 **مهار شد!** 👏"

        # نمایش نتیجه
        scoreboard = (
            "┌─────────────────────┐\n"
            f"│ 🔵 {team_a_name}: {game['score_a']}\n"
            f"│ 🔴 {team_b_name}: {game['score_b']}\n"
            "└─────────────────────┘"
        )

        send_message(
            chat_id,
            f"{result_msg}\n\n"
            f"🎯 شوت: {shot_dir}  |  سیو: {keep_dir}\n\n"
            f"{scoreboard}\n\n"
            f"📊 **راند {game['round']} از {PenaltyHandler.MAX_ROUNDS * 2}**"
        )

        # ریست جهت‌ها برای راند بعد
        game["shot_dir"] = None
        game["keep_dir"] = None

        # راند بعدی
        PenaltyHandler._next_round(chat_id)

    # ============================================================
    # پایان مسابقه
    # ============================================================
    @staticmethod
    def _finish_match(chat_id):
        """
        پایان مسابقه بین دو تیم:
        - تیمی که گل‌های بیشتری زده برنده است
        - در صورت تساوی، برنده به صورت تصادفی انتخاب می‌شود
        - تیم بازنده از تورنمنت حذف می‌شود
        - مسابقه بعدی شروع می‌شود
        """
        from app.models.score_model import ScoreModel  # اضافه کن
        
        game = penalty_games.get(chat_id)
        if not game:
            return

        team_a, team_b = game["current_match"]
        score_a, score_b = game["score_a"], game["score_b"]

        # تعیین برنده و بازنده
        if score_a > score_b:
            winner = team_a
            loser = team_b
        elif score_b > score_a:
            winner = team_b
            loser = team_a
        else:
            # تساوی → برنده تصادفی
            winner = random.choice([team_a, team_b])
            loser = team_a if winner == team_b else team_b
            send_message(chat_id, "⚖️ **تساوی!** برنده به صورت تصادفی انتخاب شد.")

        # ========== اضافه کردن امتیاز به همه بازیکنان تیم برنده ==========
        winner_members = game["teams"].get(winner, [])
        points_per_player = PenaltyHandler.PENALTY_WIN_POINTS
        
        level_up_messages = []
        
        for member in winner_members:
            result = ScoreModel.add_score(chat_id, member, points_per_player)
            if result.get("level_up"):
                level_up = result["level_up"]
                level_up_messages.append(
                    f"✨ @{member} به لول {level_up['new_level']} رسید!"
                )
        
        winner_members_text = "، ".join([f"@{m}" for m in winner_members]) if winner_members else "بدون بازیکن"

        # نمایش نتیجه مسابقه با اطلاعات لول
        level_up_text = "\n\n" + "\n".join(level_up_messages) if level_up_messages else ""

        match_result = (
            f"🏁 **پایان مسابقه**\n\n"
            f"🔵 **{team_a}**: {score_a}\n"
            f"🔴 **{team_b}**: {score_b}\n\n"
            f"🏆 **برنده: {winner}**\n"
            f"👥 بازیکنان: {winner_members_text}\n\n"
            f"🎯 هر بازیکن +{points_per_player} امتیاز گرفت!{level_up_text}"
        )

        send_message(chat_id, match_result)

        # حذف تیم بازنده از تورنمنت
        if loser in game["alive"]:
            game["alive"].remove(loser)

        # ذخیره تاریخچه
        game["match_history"].append({
            "teams": [team_a, team_b],
            "score": [score_a, score_b],
            "winner": winner,
            "loser": loser
        })

        # شروع مسابقه بعدی
        PenaltyHandler._start_next_match(chat_id)