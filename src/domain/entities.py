from dataclasses import dataclass
from typing import List

@dataclass(frozen=True)
class Habit:
    id: int | None
    name: str
    category: str

@dataclass(frozen=True)
class HabitDTO:
    id: int
    name: str
    category: str
    is_completed: bool
    current_streak: int

TRANSLATIONS = {
    "EN": {
        "habits": "HABITS", "settings": "SETTINGS", "today": "TODAY",
        "new_goal": "New goal...", "journal": "JOURNAL", "theme": "App Theme",
        "language": "Language", "rename": "  ✎  RENAME", "delete": "  🗑  DELETE",
        "done": "DONE", "complete": "COMPLETE", "streak": "STREAK", "back": "TODAY",
        "reset_data": "Reset Progress", "confirm_reset": "Delete all data?",
        "all": "ALL", "morning": "MORNING", "afternoon": "AFTERNOON", "evening": "EVENING",
        "anytime": "ANYTIME", "dark_theme": "Dark", "light_theme": "Light"
    },
    "RU": {
        "habits": "ПРИВЫЧКИ", "settings": "НАСТРОЙКИ", "today": "СЕГОДНЯ",
        "new_goal": "Новая цель...", "journal": "ДНЕВНИК", "theme": "Тема приложения",
        "language": "Язык", "rename": "  ✎  ИЗМЕНИТЬ", "delete": "  🗑  УДАЛИТЬ",
        "done": "ГОТОВО", "complete": "ВЫПОЛНИТЬ", "streak": "СЕРИЯ", "back": "СЕГОДНЯ",
        "reset_data": "Стереть прогресс", "confirm_reset": "Удалить все данные?",
        "all": "ВСЕ", "morning": "УТРО", "afternoon": "ДЕНЬ", "evening": "ВЕЧЕР",
        "anytime": "ЛЮБОЕ", "dark_theme": "Темная", "light_theme": "Светлая"
    }
}