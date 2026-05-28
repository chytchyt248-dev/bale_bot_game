import sys
import os

# اضافه کردن مسیر پروژه به PATH
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import time
from app.services.bale_api import get_updates
from app.controllers.message_controller import MessageController
from app.services.scheduler import Scheduler

offset = 0

print("Bot Started ✅")

while True:
    try:
        data = get_updates(offset)

        if data.get("ok"):
            for update in data.get("result", []):
                offset = update["update_id"] + 1
                MessageController.handle(update)
        else:
            time.sleep(2)

        Scheduler.tick()
        time.sleep(0.2)

    except Exception as e:
        print("MAIN LOOP ERROR:", e)
        time.sleep(5)