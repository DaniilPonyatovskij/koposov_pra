import sqlite3
from typing import List
from src.domain.entities import Habit

class SQLiteHabitRepository:
    def __init__(self, db_path: str = "habits.db"):
        self.db_path = db_path
        self._init_db()

    def _init_db(self):
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("CREATE TABLE IF NOT EXISTS habits (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT, category TEXT DEFAULT 'Anytime')")
            conn.execute("CREATE TABLE IF NOT EXISTS completions (habit_id INTEGER, date TEXT, PRIMARY KEY(habit_id, date))")
            conn.execute("CREATE TABLE IF NOT EXISTS notes (date TEXT PRIMARY KEY, content TEXT)")
            conn.execute("CREATE TABLE IF NOT EXISTS settings (key TEXT PRIMARY KEY, value TEXT)")
            conn.commit()

    def get_all_habits(self) -> List[Habit]:
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute("SELECT id, name, category FROM habits")
            return [Habit(id=row[0], name=row[1], category=row[2]) for row in cursor.fetchall()]

    def add_habit(self, name: str, category: str):
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("INSERT INTO habits (name, category) VALUES (?, ?)", (name, category))
            conn.commit() # КРИТИЧЕСКИ ВАЖНО

    def update_habit(self, habit_id: int, name: str):
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("UPDATE habits SET name = ? WHERE id = ?", (name, habit_id))
            conn.commit()

    def delete_habit(self, habit_id: int):
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("DELETE FROM completions WHERE habit_id = ?", (habit_id,))
            conn.execute("DELETE FROM habits WHERE id = ?", (habit_id,))
            conn.commit()

    def toggle_completion(self, habit_id: int, date_iso: str):
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute("SELECT 1 FROM completions WHERE habit_id = ? AND date = ?", (habit_id, date_iso))
            if cursor.fetchone():
                conn.execute("DELETE FROM completions WHERE habit_id = ? AND date = ?", (habit_id, date_iso))
            else:
                conn.execute("INSERT INTO completions (habit_id, date) VALUES (?, ?)", (habit_id, date_iso))
            conn.commit()

    def get_completions(self, habit_id: int) -> List[str]:
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute("SELECT date FROM completions WHERE habit_id = ? ORDER BY date DESC", (habit_id,))
            return [row[0] for row in cursor.fetchall()]

    def get_note(self, date_iso: str) -> str:
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute("SELECT content FROM notes WHERE date = ?", (date_iso,))
            row = cursor.fetchone()
            return row[0] if row else ""

    def save_note(self, date_iso: str, content: str):
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("INSERT OR REPLACE INTO notes (date, content) VALUES (?, ?)", (date_iso, content))
            conn.commit()

    def get_setting(self, key: str, default: str) -> str:
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute("SELECT value FROM settings WHERE key = ?", (key,))
            row = cursor.fetchone()
            return row[0] if row else default

    def set_setting(self, key: str, value: str):
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("INSERT OR REPLACE INTO settings (key, value) VALUES (?, ?)", (key, value))
            conn.commit()

    def clear_all_data(self):
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("DELETE FROM habits")
            conn.execute("DELETE FROM completions")
            conn.execute("DELETE FROM notes")
            conn.commit()