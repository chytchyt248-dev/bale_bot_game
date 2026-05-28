import time
from app.handlers.game_handler import games, GameHandler




class Scheduler:
    """این کلاس هر چند ثانیه وضعیت بازی‌ها و گردونه‌ها را بررسی می‌کند"""

    last_check = 0
    interval = 10  # هر 10 ثانیه چک کن

    @staticmethod
    def tick():
        now = time.time()
        # فقط هر 10 ثانیه بررسی انجام شود
        if now - Scheduler.last_check < Scheduler.interval:
            return

        Scheduler.last_check = now

        # بررسی بازی‌های عدد
        for chat_id, game in list(games.items()):
            if now - game["start_time"] >= game["duration"]:
                GameHandler.finish_game(chat_id)


