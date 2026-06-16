from datetime import datetime, timedelta
from typing import List
from src.domain.entities import HabitDTO

class HabitService:
    def __init__(self, repository):
        self.repo = repository

    def create_habit(self, name: str, category: str = "Anytime"):
        self.repo.add_habit(name, category)

    def edit_habit(self, habit_id: int, name: str):
        self.repo.update_habit(habit_id, name)

    def remove_habit(self, habit_id: int):
        self.repo.delete_habit(habit_id)

    def toggle_habit(self, habit_id: int, date_iso: str):
        self.repo.toggle_completion(habit_id, date_iso)

    def get_dashboard_data(self, target_date_iso: str, filter_category: str = "ALL") -> List[HabitDTO]:
        habits = self.repo.get_all_habits()
        data = []
        for h in habits:
            # Логика фильтрации
            if filter_category != "ALL" and h.category.upper() != filter_category.upper():
                continue
            completions = self.repo.get_completions(h.id)
            data.append(HabitDTO(
                id=h.id, name=h.name, category=h.category,
                is_completed=target_date_iso in completions,
                current_streak=self._calculate_streak(completions)
            ))
        return data

    def _calculate_streak(self, completion_dates: List[str]) -> int:
        if not completion_dates: return 0
        dates = sorted({datetime.fromisoformat(d).date() for d in completion_dates}, reverse=True)
        today = datetime.now().date()
        if dates[0] < (today - timedelta(days=1)): return 0
        streak = 1
        for i in range(1, len(dates)):
            if (dates[i-1] - dates[i]).days == 1: streak += 1
            else: break
        return streak

    def get_activity_heatmap(self) -> List[str]:
        habits = self.repo.get_all_habits()
        dates = set()
        for h in habits: dates.update(self.repo.get_completions(h.id))
        return list(dates)

    def get_note(self, date_iso: str) -> str: return self.repo.get_note(date_iso)
    def save_note(self, date_iso: str, content: str): self.repo.save_note(date_iso, content)
    def reset_all_data(self): self.repo.clear_all_data()