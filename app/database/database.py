import sqlite3

db = sqlite3.connect(
    "bale_bot.db",
    check_same_thread=False
)

cursor = db.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    chat_id TEXT,
    username TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)
""")

db.commit()

# ایجاد جدول امتیازات - بعد از اطمینان از وجود db و cursor
try:
    from app.models.score_model import ScoreModel
    ScoreModel.init_table()
except Exception as e:
    print(f"Error creating score table: {e}")