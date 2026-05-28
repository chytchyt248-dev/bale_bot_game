from app.database.database import cursor, db

class UserModel:

    @staticmethod
    def add_user(chat_id, username):
        """افزودن کاربر جدید (یا آپدیت اگر وجود داشته باشد)"""
        # بررسی وجود کاربر
        cursor.execute(
            "SELECT id FROM users WHERE chat_id = ? AND username = ?",
            (str(chat_id), username)
        )
        existing = cursor.fetchone()
        
        if not existing:
            cursor.execute("""
                INSERT INTO users (chat_id, username) 
                VALUES (?, ?)
            """, (str(chat_id), username))
            db.commit()
        
        return True

    @staticmethod
    def count_users():
        """تعداد کل کاربران"""
        cursor.execute("SELECT COUNT(*) as total FROM users")
        result = cursor.fetchone()
        return result[0] if result else 0

    @staticmethod
    def get_users(limit=100):
        """دریافت لیست کاربران"""
        cursor.execute(
            "SELECT chat_id, username, created_at FROM users ORDER BY id DESC LIMIT ?",
            (limit,)
        )
        results = cursor.fetchall()
        return [{"chat_id": r[0], "username": r[1], "created_at": r[2]} for r in results] or []

    @staticmethod
    def get_user_by_username(username):
        """دریافت کاربر با نام کاربری"""
        cursor.execute(
            "SELECT * FROM users WHERE username = ?",
            (username,)
        )
        result = cursor.fetchone()
        if result:
            return {"id": result[0], "chat_id": result[1], "username": result[2], "created_at": result[3]}
        return None
    
    @staticmethod
    def delete_user(chat_id, username):
        """حذف کاربر"""
        cursor.execute(
            "DELETE FROM users WHERE chat_id = ? AND username = ?",
            (str(chat_id), username)
        )
        db.commit()
        return True