import customtkinter as ctk
from datetime import datetime, timedelta
from src.infrastructure.sqlite_repository import SQLiteHabitRepository
from src.application.habit_service import HabitService
from src.application.settings_service import SettingsService
from src.presentation.components import ModernHabitCard, GridDay, ModernContextMenu, NoteArea, BackgroundGradient

class HabitApp(ctk.CTk):
    def __init__(self, habit_service, settings_service):
        super().__init__()
        self.h_service, self.s_service = habit_service, settings_service
        self.selected_date = datetime.now().date().isoformat()
        self.current_filter = "ALL"
        self.active_tab = None
        self.current_note_widget = None

        self.title("Habit Architect")
        self.geometry("480x920")
        
        self.canvas_bg = BackgroundGradient(self)
        self.canvas_bg.place(relx=0, rely=0, relwidth=1, relheight=1)

        self._setup_main_layout()
        self._update_bg()
        self._show_tab("habits")

    def _setup_main_layout(self):
        self.content_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.content_frame.pack(fill="both", expand=True)

        self.nav_bar = ctk.CTkFrame(self, height=80, fg_color="#0F172A", corner_radius=0)
        self.nav_bar.pack(fill="x", side="bottom")
        self.nav_bar.pack_propagate(False)

        args = {"fg_color": "transparent", "text_color": "white", "hover_color": "#334155"}
        self.btn_h = ctk.CTkButton(self.nav_bar, text="Habits", command=lambda: self._show_tab("habits"), **args)
        self.btn_h.pack(side="left", expand=True, fill="both")
        self.btn_s = ctk.CTkButton(self.nav_bar, text="Settings", command=lambda: self._show_tab("settings"), **args)
        self.btn_s.pack(side="left", expand=True, fill="both")

    def _show_tab(self, tab_name, force=False):
        # Если вкладка та же и не форсируем обновление — просто обновляем данные списка
        if self.active_tab == tab_name and not force:
            self._refresh_habits_view()
            return
            
        self._force_save_note()
        self.active_tab = tab_name
        
        # Полная очистка контейнера для применения новых цветов темы
        for w in self.content_frame.winfo_children(): 
            w.destroy()
        
        # Обновляем текст кнопок навигации (на случай смены языка)
        self.btn_h.configure(text=self.s_service.translate("habits"))
        self.btn_s.configure(text=self.s_service.translate("settings"))

        if tab_name == "habits": 
            self._init_habits_skeleton()
        else: 
            self._init_settings_layout()
        
        self._refresh_habits_view()

    def _init_habits_skeleton(self):
        self.head_frame = ctk.CTkFrame(self.content_frame, fg_color="transparent")
        self.head_frame.pack(fill="x", padx=30, pady=(50, 10))
        self.date_title = ctk.CTkLabel(self.head_frame, text="", font=("Inter", 28, "bold"))
        self.date_title.pack(side="left")
        self.reset_btn = ctk.CTkButton(self.head_frame, text="↺", width=40, fg_color="#6366F1", command=self._reset_today)

        cal_bg = self.s_service.get_color("card_bg")
        self.cal_outer = ctk.CTkFrame(self.content_frame, fg_color=cal_bg, corner_radius=24, border_width=1, border_color=self.s_service.get_color("border"))
        self.cal_outer.pack(fill="x", padx=25, pady=10)
        self.cal_grid = ctk.CTkFrame(self.cal_outer, fg_color="transparent")
        self.cal_grid.pack(padx=20, pady=20)
        self.cal_grid.grid_columnconfigure(tuple(range(7)), weight=1)

        self.filter_strip = ctk.CTkFrame(self.content_frame, fg_color="transparent")
        self.filter_strip.pack(fill="x", padx=25, pady=5)

        self.add_ui = ctk.CTkFrame(self.content_frame, fg_color=cal_bg, corner_radius=16, border_width=1, border_color=self.s_service.get_color("border"))
        self.add_ui.pack(fill="x", padx=25, pady=15)
        self.entry = ctk.CTkEntry(self.add_ui, placeholder_text=self.s_service.translate("new_goal"), fg_color="transparent", border_width=0)
        self.entry.pack(fill="x", padx=20, pady=(10, 5))
        self.entry.bind("<Return>", lambda e: self._add())
        
        cats = [self.s_service.translate("anytime"), self.s_service.translate("morning"), self.s_service.translate("afternoon"), self.s_service.translate("evening")]
        self.cat_selector = ctk.CTkSegmentedButton(self.add_ui, values=cats, selected_color="#6366F1", text_color=("#000000", "#FFFFFF"))
        self.cat_selector.set(cats[0]); self.cat_selector.pack(fill="x", padx=10, pady=(0, 10))

        self.scroll = ctk.CTkScrollableFrame(self.content_frame, fg_color="transparent")
        self.scroll.pack(fill="both", expand=True, padx=15)
        self.habit_container = ctk.CTkFrame(self.scroll, fg_color="transparent")
        self.habit_container.pack(fill="x", padx=10)
        self.note_container = ctk.CTkFrame(self.scroll, fg_color="transparent")
        self.note_container.pack(fill="x", padx=10, pady=20)

    def _refresh_habits_view(self):
        if self.active_tab != "habits": return
        sel_d = datetime.fromisoformat(self.selected_date).date()
        self.date_title.configure(text=self.s_service.translate("today") if sel_d == datetime.now().date() else sel_d.strftime("%a, %d %b").upper(), text_color=self.s_service.get_color("text_main"))
        if sel_d != datetime.now().date(): self.reset_btn.pack(side="right", padx=10)
        else: self.reset_btn.pack_forget()

        heatmap = self.h_service.get_activity_heatmap()
        start = sel_d - timedelta(days=sel_d.weekday())
        
        if not self.cal_grid.winfo_children():
            for i in range(14):
                d = start + timedelta(days=i)
                GridDay(self.cal_grid, d.day, d.isoformat(), d.isoformat()==self.selected_date, d.isoformat() in heatmap, self._change_date, self.s_service).grid(row=i//7, column=i%7, padx=5, pady=5)
        else:
            for w in self.cal_grid.winfo_children():
                if isinstance(w, GridDay): w.update_style(w.full_iso == self.selected_date, w.full_iso in heatmap)

        if not self.filter_strip.winfo_children():
            for cat in ["ALL", "MORNING", "AFTERNOON", "EVENING"]:
                is_act = (self.current_filter == cat)
                b_bg = "#6366F1" if is_act else self.s_service.get_color("card_bg")
                ctk.CTkButton(self.filter_strip, text=self.s_service.translate(cat.lower()), width=80, height=30, corner_radius=15, fg_color=b_bg, text_color=("#000000", "#FFFFFF"), font=ctk.CTkFont(weight="bold"), command=lambda c=cat: self._set_filter(c)).pack(side="left", padx=4)
        else:
            for i, w in enumerate(self.filter_strip.winfo_children()):
                cat = ["ALL", "MORNING", "AFTERNOON", "EVENING"][i]
                w.configure(fg_color="#6366F1" if self.current_filter == cat else self.s_service.get_color("card_bg"))

        for w in self.habit_container.winfo_children(): w.destroy()
        for h in self.h_service.get_dashboard_data(self.selected_date, self.current_filter):
            ModernHabitCard(self.habit_container, h, self._toggle, self._opt, self._save_h, self.s_service).pack(fill="x", pady=8)
        
        for w in self.note_container.winfo_children(): w.destroy()
        self.current_note_widget = NoteArea(self.note_container, self.h_service.get_note(self.selected_date), self.s_service)
        self.current_note_widget.pack(fill="x")

    def _init_settings_layout(self):
        box = ctk.CTkFrame(self.content_frame, fg_color="transparent")
        box.pack(fill="both", expand=True, padx=40, pady=60)
        m_t, s_t = self.s_service.get_color("text_main"), self.s_service.get_color("text_sub")
        ctk.CTkLabel(box, text=self.s_service.translate("settings"), font=("Inter", 32, "bold"), text_color=m_t).pack(anchor="w", pady=(0, 40))
        t_vals = [self.s_service.translate("dark_theme"), self.s_service.translate("light_theme")]
        ctk.CTkSegmentedButton(box, values=t_vals, selected_color="#6366F1", text_color=("#000000", "#FFFFFF"), command=lambda v: [self.s_service.toggle_theme("dark" if v == t_vals[0] else "light"), self._update_bg(), self._show_tab("settings")]).pack(fill="x", pady=(10, 30))
        ctk.CTkSegmentedButton(box, values=["EN", "RU"], selected_color="#6366F1", text_color=("#000000", "#FFFFFF"), command=lambda v: [self.s_service.set_language(v), self._show_tab("settings")]).pack(fill="x", pady=(10, 30))
        ctk.CTkButton(box, text=self.s_service.translate("reset_data"), fg_color="transparent", border_width=1, border_color="#EF4444", text_color="#EF4444", height=45, command=self._confirm_reset_dialog).pack(fill="x", pady=50)

    def _force_save_note(self):
        if self.current_note_widget and self.current_note_widget.winfo_exists():
            try: self.h_service.save_note(self.selected_date, self.current_note_widget.get_content())
            except: pass
        self.current_note_widget = None

    def _set_filter(self, c): self.current_filter = c; self._refresh_habits_view()
    def _reset_today(self): self.selected_date = datetime.now().date().isoformat(); self._refresh_habits_view()
    def _change_date(self, iso): self._force_save_note(); self.selected_date = iso; self._refresh_habits_view()
    def _update_bg(self):
        if self.s_service.theme == "light": self.canvas_bg.color1, self.canvas_bg.color2 = "#F8FAFC", "#E2E8F0"
        else: self.canvas_bg.color1, self.canvas_bg.color2 = "#0F172A", "#1E1B4B"
        self.canvas_bg._draw_gradient(self.winfo_width(), self.winfo_height())

    def _add(self):
        v = self.entry.get()
        if v:
            ui_cat = self.cat_selector.get()
            internal_cat = "Anytime"
            for k, val in {"morning": "Morning", "afternoon": "Afternoon", "evening": "Evening"}.items():
                if ui_cat == self.s_service.translate(k): internal_cat = val
            self.h_service.create_habit(v, internal_cat); self.entry.delete(0, 'end'); self._refresh_habits_view()

    def _opt(self, dto, card): ModernContextMenu(self, dto, card, self._del, self.s_service)
    def _save_h(self, i, n): self.h_service.edit_habit(i, n); self._refresh_habits_view()
    def _toggle(self, i): self.h_service.toggle_habit(i, self.selected_date); self._refresh_habits_view()
    def _del(self, i): self.h_service.remove_habit(i); self._refresh_habits_view()
    def _confirm_reset_dialog(self):
        d = ctk.CTkToplevel(self); d.overrideredirect(True); d.attributes("-topmost", True)
        d.geometry(f"300x180+{self.winfo_rootx()+90}+{self.winfo_rooty()+300}")
        d.configure(fg_color=self.s_service.get_color("card_bg"), border_width=1, border_color="#EF4444")
        ctk.CTkLabel(d, text=self.s_service.translate("confirm_reset"), text_color=self.s_service.get_color("text_main"), font=("Inter", 13, "bold")).pack(pady=30)
        btns = ctk.CTkFrame(d, fg_color="transparent"); btns.pack(fill="x", padx=20)
        ctk.CTkButton(btns, text="✕", width=100, fg_color="#334155", command=d.destroy).pack(side="left", expand=True, padx=5)
        ctk.CTkButton(btns, text="DELETE", width=100, fg_color="#EF4444", command=lambda: [self.h_service.reset_all_data(), d.destroy(), self._show_tab("habits")]).pack(side="right", expand=True, padx=5)

if __name__ == "__main__":
    repo = SQLiteHabitRepository()
    app = HabitApp(HabitService(repo), SettingsService(repo))
    app.mainloop()