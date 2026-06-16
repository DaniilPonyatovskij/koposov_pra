import customtkinter as ctk

class BackgroundGradient(ctk.CTkCanvas):
    def __init__(self, master, color1="#0F172A", color2="#312E81", **kwargs):
        super().__init__(master, highlightthickness=0, **kwargs)
        self.color1, self.color2 = color1, color2
        self._after_id = None
        self.bind("<Configure>", self._on_configure)

    def _on_configure(self, event):
        if self._after_id: self.after_cancel(self._after_id)
        self._after_id = self.after(50, lambda: self._draw_gradient(event.width, event.height))

    def _draw_gradient(self, w, h):
        self.delete("gradient")
        if w <= 1 or h <= 1: return
        r1, g1, b1 = self._hex_to_rgb(self.color1)
        r2, g2, b2 = self._hex_to_rgb(self.color2)
        steps = 25 
        for i in range(steps):
            ratio = i / steps
            r = int(r1 + (r2 - r1) * ratio)
            g = int(g1 + (g2 - g1) * ratio)
            b = int(b1 + (b2 - b1) * ratio)
            color = f"#{r:02x}{g:02x}{b:02x}"
            self.create_rectangle(0, i*(h/steps), w, (i+1)*(h/steps), fill=color, outline=color, tags="gradient")
        self.tag_lower("gradient")

    def _hex_to_rgb(self, h):
        h = h.lstrip('#')
        return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))

class ModernHabitCard(ctk.CTkFrame):
    def __init__(self, master, habit_dto, toggle_cb, options_cb, save_cb, s_service):
        self.s_service = s_service
        self.is_done = habit_dto.is_completed
        main_text = s_service.get_color("text_main")
        bg = "#4338CA" if self.is_done else s_service.get_color("card_bg")
        
        super().__init__(master, fg_color=bg, corner_radius=20, border_width=1, border_color=s_service.get_color("border"))
        self.habit_dto = habit_dto
        self.save_cb = save_cb
        
        cnt = ctk.CTkFrame(self, fg_color="transparent")
        cnt.pack(fill="both", expand=True, padx=20, pady=15)

        header = ctk.CTkFrame(cnt, fg_color="transparent")
        header.pack(fill="x")
        
        ctk.CTkLabel(header, text="✦", text_color="#10B981" if self.is_done else "#6366F1", font=("Inter", 20)).pack(side="left")
        self.name_lbl = ctk.CTkLabel(header, text=habit_dto.name, font=("Inter", 16, "bold"), text_color="white" if self.is_done else main_text)
        self.name_lbl.pack(side="left", padx=10)

        ctk.CTkButton(header, text="•••", width=30, fg_color="transparent", text_color="white" if self.is_done else s_service.get_color("text_sub"), 
                      command=lambda: options_cb(self.habit_dto, self)).pack(side="right")

        footer = ctk.CTkFrame(cnt, fg_color="transparent")
        footer.pack(fill="x", pady=(10, 0))
        
        st_txt = f"{s_service.translate('streak')}: {habit_dto.current_streak}"
        ctk.CTkLabel(footer, text=st_txt, font=("Inter", 10, "bold"), text_color="#A5B4FC" if self.is_done else s_service.get_color("text_sub")).pack(side="left")
        
        btn_txt = s_service.translate("done" if self.is_done else "complete")
        ctk.CTkButton(footer, text=btn_txt, fg_color="#10B981" if self.is_done else "#6366F1", text_color="white", width=80, height=32, corner_radius=10, 
                      command=lambda: toggle_cb(self.habit_dto.id)).pack(side="right")

        self.edit_entry = ctk.CTkEntry(header, fg_color=s_service.get_color("input_bg"), text_color=main_text)

    def enter_edit_mode(self):
        self.name_lbl.pack_forget()
        self.edit_entry.pack(side="left", padx=10, fill="x", expand=True)
        self.edit_entry.insert(0, self.habit_dto.name)
        self.edit_entry.focus_set()
        self.edit_entry.bind("<Return>", lambda e: self._submit())
        self.edit_entry.bind("<FocusOut>", lambda e: self.exit_edit_mode())

    def exit_edit_mode(self):
        self.edit_entry.pack_forget()
        self.name_lbl.pack(side="left", padx=10)

    def _submit(self):
        val = self.edit_entry.get()
        if val: self.save_cb(self.habit_dto.id, val)

class GridDay(ctk.CTkFrame):
    def __init__(self, master, date_num, full_iso, is_active, is_completed, click_cb, s_service):
        super().__init__(master, corner_radius=12, width=38, height=38)
        self.pack_propagate(False)
        self.click_cb = click_cb
        self.full_iso = full_iso
        self.s_service = s_service
        
        self.lbl = ctk.CTkLabel(self, text=str(date_num), font=("Inter", 12, "bold"))
        self.lbl.place(relx=0.5, rely=0.5, anchor="center")
        
        self.update_style(is_active, is_completed)
        
        h = lambda *args: self.click_cb(self.full_iso)
        self.bind("<Button-1>", h); self.lbl.bind("<Button-1>", h)

    def update_style(self, is_active, is_completed):
        if is_active: bg, txt, bw = "#6366F1", "white", 0
        elif is_completed: bg, txt, bw = "#10B981", "white", 0
        else: bg, txt, bw = self.s_service.get_color("card_bg"), self.s_service.get_color("text_sub"), 1
        
        self.configure(fg_color=bg, border_width=bw, border_color=self.s_service.get_color("border"))
        self.lbl.configure(text_color=txt)

class NoteArea(ctk.CTkFrame):
    def __init__(self, master, note, s_service):
        super().__init__(master, fg_color=s_service.get_color("card_bg"), corner_radius=24, border_width=1, border_color=s_service.get_color("border"))
        ctk.CTkLabel(self, text=s_service.translate("journal"), font=("Inter", 11, "bold"), text_color="#6366F1").pack(anchor="w", padx=25, pady=(20, 5))
        self.txt = ctk.CTkTextbox(self, fg_color="transparent", text_color=s_service.get_color("text_main"), font=("Inter", 14), height=150)
        self.txt.pack(fill="both", expand=True, padx=15, pady=(0, 15))
        self.txt.insert("1.0", note)

    def get_content(self):
        if self.txt.winfo_exists(): return self.txt.get("1.0", "end-1c")
        return ""

class ModernContextMenu(ctk.CTkToplevel):
    def __init__(self, master, habit_dto, card_instance, delete_cb, s_service):
        super().__init__(master)
        self.overrideredirect(True)
        self.configure(fg_color=s_service.get_color("card_bg"), border_color=s_service.get_color("border"), border_width=1)
        self.attributes("-topmost", True)
        self.geometry(f"160x80+{self.winfo_pointerx()}+{self.winfo_pointery()}")
        st = {"fg_color": "transparent", "hover_color": s_service.get_color("input_bg"), "anchor": "w", "height": 34, "font": ("Inter", 12)}
        ctk.CTkButton(self, text=s_service.translate("rename"), text_color=s_service.get_color("text_main"), command=lambda: [self.destroy(), card_instance.enter_edit_mode()], **st).pack(fill="x", padx=4, pady=2)
        ctk.CTkButton(self, text=s_service.translate("delete"), text_color="#EF4444", command=lambda: [self.destroy(), delete_cb(habit_dto.id)], **st).pack(fill="x", padx=4, pady=2)
        self.bind("<FocusOut>", lambda e: self.destroy()); self.after(10, self.focus_set)