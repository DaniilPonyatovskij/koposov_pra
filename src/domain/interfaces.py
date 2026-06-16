from abc import ABC, abstractmethod
from typing import List
from .entities import Habit

class IHabitRepository(ABC):
    @abstractmethod
    def get_all_habits(self) -> List[Habit]:
        """Returns all habits from the store."""
        pass

    @abstractmethod
    def add_habit(self, name: str) -> None:
        """Persists a new habit."""
        pass

    @abstractmethod
    def delete_habit(self, habit_id: int) -> None:
        """Removes habit and all its completions."""
        pass

    @abstractmethod
    def add_completion(self, habit_id: int, date_iso: str) -> None:
        """Marks a habit as completed for a specific date."""
        pass

    @abstractmethod
    def remove_completion(self, habit_id: int, date_iso: str) -> None:
        """Unmarks a habit completion."""
        pass

    @abstractmethod
    def get_completions(self, habit_id: int) -> List[str]:
        """Returns list of ISO dates when habit was completed."""
        pass