import tkinter as tk
from tkinter import ttk, messagebox
from models.config import StandConfig


class SiteDialog(tk.Toplevel):
    def __init__(self, parent: tk.Tk, config: StandConfig,
                 forest_name: str = "", callback=None):
        super().__init__(parent)
        self.title("Создать сайт")
        self.geometry("350x200")
        self.resizable(False, False)
        self.config = config
        self.forest_name = forest_name
        self.callback = callback
        self.result = None

        self.transient(parent)
        self.wait_visibility()
        self.grab_set()

        self._create_widgets()

    def _create_widgets(self):
        frame = ttk.Frame(self, padding=20)
        frame.pack(fill=tk.BOTH, expand=True)

        # Forest
        ttk.Label(frame, text="Лес:").pack(anchor=tk.W, pady=(0, 5))
        forest_names = [f.name for f in self.config.forests]
        self._forest_var = tk.StringVar(value=self.forest_name or (forest_names[0] if forest_names else ""))
        ttk.Combobox(frame, textvariable=self._forest_var,
                    values=forest_names, state="readonly",
                    width=30).pack(fill=tk.X, pady=(0, 10))

        # Site name
        ttk.Label(frame, text="Имя сайта:").pack(anchor=tk.W, pady=(0, 5))
        existing_sites = self.config.get_all_site_names()
        auto_name = self.config.auto_name("Site", existing_sites)
        self._name_entry = ttk.Entry(frame, width=30)
        self._name_entry.pack(fill=tk.X, pady=(0, 10))
        self._name_entry.insert(0, auto_name)

        # Buttons
        btn_frame = ttk.Frame(frame)
        btn_frame.pack(fill=tk.X, pady=(10, 0))

        ttk.Button(btn_frame, text="Создать",
                  command=self._on_create).pack(side=tk.RIGHT)
        ttk.Button(btn_frame, text="Отмена",
                  command=self.destroy).pack(side=tk.RIGHT, padx=5)

    def _on_create(self):
        name = self._name_entry.get().strip()
        if not name:
            messagebox.showerror("Ошибка", "Введите имя сайта")
            return

        self.result = {
            "forest_name": self._forest_var.get(),
            "site_name": name,
        }

        if self.callback:
            self.callback(self.result)
        self.destroy()
