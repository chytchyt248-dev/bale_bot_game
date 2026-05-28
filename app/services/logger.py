from datetime import datetime

def log(text):

    now = datetime.now().strftime("%H:%M:%S")

    print(f"[{now}] {text}")
