import tkinter as tk
from tkinter import ttk, messagebox
from models.config import StandConfig
from models.enums import TrustType, TrustDirection


class TrustDialog(tk.Toplevel):
    def __init__(self, parent: tk.Tk, config: StandConfig,
                 domain_name: str = "", callback=None):
        super().__init__(parent)
        self.title("Создать доверие")
        self.geometry("400x350")
        self.resizable(False, False)
        self.config = config
        self.domain_name = domain_name
        self.callback = callback
        self.result = None

        self.transient(parent)
        self.wait_visibility()
        self.grab_set()

        self._create_widgets()

    def _create_widgets(self):
        frame = ttk.Frame(self, padding=20)
        frame.pack(fill=tk.BOTH, expand=True)

        # Domain A
        ttk.Label(frame, text="Домен A (источник) [лес:домен]:").pack(anchor=tk.W, pady=(0, 5))
        domain_names = self.config.get_all_domain_names()
        default_a = self.domain_name if self.domain_name and self.domain_name in domain_names else (domain_names[0] if domain_names else "")
        self._domain_a_var = tk.StringVar(value=default_a)
        ttk.Combobox(frame, textvariable=self._domain_a_var,
                    values=domain_names, state="readonly",
                    width=35).pack(fill=tk.X, pady=(0, 10))

        # Domain B
        ttk.Label(frame, text="Домен B (цель) [лес:домен]:").pack(anchor=tk.W, pady=(0, 5))
        self._domain_b_var = tk.StringVar(value=domain_names[1] if len(domain_names) > 1 else "")
        ttk.Combobox(frame, textvariable=self._domain_b_var,
                    values=domain_names, state="readonly",
                    width=35).pack(fill=tk.X, pady=(0, 10))

        # Type
        ttk.Label(frame, text="Тип доверия:").pack(anchor=tk.W, pady=(0, 5))
        self._type_var = tk.StringVar(value="forest")
        ttk.Combobox(frame, textvariable=self._type_var,
                    values=[t.value for t in TrustType if t != TrustType.PARENT_CHILD],
                    state="readonly", width=35).pack(fill=tk.X, pady=(0, 10))

        # Direction
        ttk.Label(frame, text="Направление:").pack(anchor=tk.W, pady=(0, 5))
        self._dir_var = tk.StringVar(value="two-way")
        ttk.Combobox(frame, textvariable=self._dir_var,
                    values=[d.value for d in TrustDirection],
                    state="readonly", width=35).pack(fill=tk.X, pady=(0, 10))

        # Transitive
        self._transitive_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(frame, text="Транзитивное",
                       variable=self._transitive_var).pack(anchor=tk.W, pady=(0, 10))

        # Buttons
        btn_frame = ttk.Frame(frame)
        btn_frame.pack(fill=tk.X, pady=(10, 0))

        ttk.Button(btn_frame, text="Создать",
                  command=self._on_create).pack(side=tk.RIGHT)
        ttk.Button(btn_frame, text="Отмена",
                  command=self.destroy).pack(side=tk.RIGHT, padx=5)

    def _on_create(self):
        domain_a = self._domain_a_var.get()
        domain_b = self._domain_b_var.get()

        if not domain_a or not domain_b:
            messagebox.showerror("Ошибка", "Выберите оба домена")
            return

        if domain_a == domain_b:
            messagebox.showerror("Ошибка", "Домены должны быть разными")
            return

        self.result = {
            "domain_a": domain_a,
            "domain_b": domain_b,
            "type": self._type_var.get(),
            "direction": self._dir_var.get(),
            "transitive": self._transitive_var.get(),
        }

        if self.callback:
            self.callback(self.result)
        self.destroy()
