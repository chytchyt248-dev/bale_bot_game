import sqlite3
from app.database.database import db, cursor

class ScoreModel:
    
    @staticmethod
    def init_table():
        """ایجاد جدول امتیازات و لول"""
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS user_scores (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                chat_id TEXT,
                username TEXT,
                score INTEGER DEFAULT 0,
                level INTEGER DEFAULT 1,
                total_score INTEGER DEFAULT 0,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(chat_id, username)
            )
        """)
        db.commit()
    
    @staticmethod
    def get_user_score(chat_id, username):
        """دریافت امتیاز و لول کاربر"""
        cursor.execute(
            "SELECT score, level, total_score FROM user_scores WHERE chat_id = ? AND username = ?",
            (str(chat_id), username)
        )
        result = cursor.fetchone()
        
        if result:
            return {
                "score": result[0],
                "level": result[1],
                "total_score": result[2]
            }
        return {"score": 0, "level": 1, "total_score": 0}
    
    @staticmethod
    def get_next_level_required(level):
        """محاسبه امتیاز مورد نیاز برای لول بعدی"""
        if level == 1:
            return 100
        return 100 * (2 ** (level - 2))
    
    @staticmethod
    def calculate_level(score):
        """محاسبه لول بر اساس امتیاز کل"""
        if score < 100:
            return 1
        elif score < 200:
            return 2
        elif score < 400:
            return 3
        elif score < 800:
            return 4
        elif score < 1600:
            return 5
        elif score < 3200:
            return 6
        elif score < 6400:
            return 7
        elif score < 12800:
            return 8
        elif score < 25600:
            return 9
        elif score < 51200:
            return 10
        else:
            level = 10
            required = 51200
            while score >= required:
                level += 1
                required *= 2
            return level
    
    @staticmethod
    def add_score(chat_id, username, points):
        """اضافه کردن امتیاز به کاربر و بررسی ارتقای لول"""
        old_data = ScoreModel.get_user_score(chat_id, username)
        
        old_level = old_data["level"]
        old_total = old_data["total_score"]
        
        new_total = old_total + points
        
        # بررسی وجود رکورد
        cursor.execute(
            "SELECT id FROM user_scores WHERE chat_id = ? AND username = ?",
            (str(chat_id), username)
        )
        exists = cursor.fetchone()
        
        if exists:
            # آپدیت
            cursor.execute("""
                UPDATE user_scores 
                SET score = score + ?,
                    total_score = total_score + ?,
                    level = ?,
                    updated_at = CURRENT_TIMESTAMP
                WHERE chat_id = ? AND username = ?
            """, (points, points, ScoreModel.calculate_level(new_total), str(chat_id), username))
        else:
            # درج جدید
            cursor.execute("""
                INSERT INTO user_scores (chat_id, username, score, level, total_score)
                VALUES (?, ?, ?, ?, ?)
            """, (str(chat_id), username, points, ScoreModel.calculate_level(new_total), new_total))
        
        db.commit()
        
        # دریافت اطلاعات جدید
        new_data = ScoreModel.get_user_score(chat_id, username)
        new_level = new_data["level"]
        
        # بررسی ارتقای لول
        level_up_info = None
        if new_level > old_level:
            level_up_info = {
                "old_level": old_level,
                "new_level": new_level,
                "total_score": new_total
            }
        
        return {
            "success": True,
            "added": points,
            "new_level": new_level,
            "level_up": level_up_info,
            "total_score": new_total
        }
    
    @staticmethod
    def get_leaderboard(chat_id, limit=10):
        """دریافت رتبه‌بندی کاربران بر اساس امتیاز کل"""
        cursor.execute("""
            SELECT username, total_score, level 
            FROM user_scores 
            WHERE chat_id = ?
            ORDER BY total_score DESC 
            LIMIT ?
        """, (str(chat_id), limit))
        
        results = cursor.fetchall()
        leaderboard = []
        
        for idx, row in enumerate(results, 1):
            leaderboard.append({
                "rank": idx,
                "username": row[0],
                "total_score": row[1],
                "level": row[2]
            })
        
        return leaderboard
    

    
    @staticmethod
    def get_level_info(level):
        """دریافت اطلاعات یک لول"""
        if level == 1:
            return {"min_score": 0, "max_score": 99, "required_for_next": 100}
        
        if level == 2:
            min_score = 100
            max_score = 199
        elif level == 3:
            min_score = 200
            max_score = 399
        elif level == 4:
            min_score = 400
            max_score = 799
        elif level == 5:
            min_score = 800
            max_score = 1599
        elif level == 6:
            min_score = 1600
            max_score = 3199
        elif level == 7:
            min_score = 3200
            max_score = 6399
        elif level == 8:
            min_score = 6400
            max_score = 12799
        elif level == 9:
            min_score = 12800
            max_score = 25599
        elif level == 10:
            min_score = 25600
            max_score = 51199
        else:
            min_score = 100 * (2 ** (level - 2))
            max_score = (100 * (2 ** (level - 1))) - 1
        
        return {
            "min_score": min_score,
            "max_score": max_score,
            "required_for_next": ScoreModel.get_next_level_required(level)
        }
    
    @staticmethod
    def reset_user_score(chat_id, username):
        """ریست کردن امتیاز کاربر"""
        cursor.execute(
            "DELETE FROM user_scores WHERE chat_id = ? AND username = ?",
            (str(chat_id), username)
        )
        db.commit()
        return True

@staticmethod
def get_user_rank(chat_id, username):
    """دریافت رتبه کاربر"""
    cursor.execute("""
        SELECT COUNT(*) + 1 
        FROM user_scores 
        WHERE chat_id = ? AND total_score > (
            SELECT COALESCE(MAX(total_score), 0) 
            FROM user_scores 
            WHERE chat_id = ? AND username = ?
        )
    """, (str(chat_id), str(chat_id), username))
    
    result = cursor.fetchone()
    return result[0] if result and result[0] else 1