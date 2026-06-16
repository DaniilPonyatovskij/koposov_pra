import customtkinter as ctk
from src.domain.entities import TRANSLATIONS

class SettingsService:
    def __init__(self, repository):
        self.repo = repository
        self.language = self.repo.get_setting("language", "EN")
        self.theme = self.repo.get_setting("theme", "dark")
        self._apply_theme()

    def _apply_theme(self):
        ctk.set_appearance_mode(self.theme)

    def toggle_theme(self, new_theme):
        self.theme = new_theme.lower()
        self.repo.set_setting("theme", self.theme)
        self._apply_theme()

    def set_language(self, lang_code):
        self.language = lang_code
        self.repo.set_setting("language", self.language)

    def translate(self, key):
        return TRANSLATIONS.get(self.language, TRANSLATIONS["EN"]).get(key, key)

    def get_color(self, element):
        palette = {
            "dark": {
                "text_main": "#F8FAFC",
                "text_sub": "#94A3B8",
                "card_bg": "#1E293B",
                "input_bg": "#0F172A",
                "border": "#334155",
                "nav_bg": "#0F172A"
            },
            "light": {
                "text_main": "#000000", # Абсолютно черный для текста
                "text_sub": "#1E293B", # Темно-синий для подписей
                "card_bg": "#FFFFFF", # Чистый белый
                "input_bg": "#F1F5F9", # Светло-серый фон полей
                "border": "#CBD5E1",
                "nav_bg": "#F8FAFC"
            }
        }
        return palette.get(self.theme, palette["dark"]).get(element)