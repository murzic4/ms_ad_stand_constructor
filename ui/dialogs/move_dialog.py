import tkinter as tk
from tkinter import ttk, messagebox
from models.config import StandConfig


class MoveDialog(tk.Toplevel):
    def __init__(self, parent: tk.Tk, config: StandConfig,
                 title: str, label: str, options: list[str],
                 callback=None):
        super().__init__(parent)
        self.title(title)
        self.geometry("350x180")
        self.resizable(False, False)
        self.config = config
        self.callback = callback
        self.result = None

        self.transient(parent)
        self.wait_visibility()
        self.grab_set()

        frame = ttk.Frame(self, padding=20)
        frame.pack(fill=tk.BOTH, expand=True)

        ttk.Label(frame, text=label).pack(anchor=tk.W, pady=(0, 5))
        self._var = tk.StringVar(value=options[0] if options else "")
        ttk.Combobox(frame, textvariable=self._var,
                    values=options, state="readonly",
                    width=30).pack(fill=tk.X, pady=(0, 10))

        btn_frame = ttk.Frame(frame)
        btn_frame.pack(fill=tk.X, pady=(10, 0))

        ttk.Button(btn_frame, text="Переместить",
                  command=self._on_move).pack(side=tk.RIGHT)
        ttk.Button(btn_frame, text="Отмена",
                  command=self.destroy).pack(side=tk.RIGHT, padx=5)

    def _on_move(self):
        value = self._var.get()
        if not value:
            messagebox.showerror("Ошибка", "Выберите значение")
            return
        self.result = value
        if self.callback:
            self.callback(self.result)
        self.destroy()
