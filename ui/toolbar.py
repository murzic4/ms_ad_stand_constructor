import tkinter as tk
from tkinter import ttk
from typing import Callable


class Toolbar:
    def __init__(self, parent: tk.Tk):
        self.frame = ttk.Frame(parent)
        self.frame.pack(fill=tk.X, padx=5, pady=2)

        self._callbacks: dict[str, Callable] = {}

        # Undo/Redo
        self._undo_btn = ttk.Button(self.frame, text="Отменить", state="disabled",
                                   command=lambda: self._fire("undo"))
        self._undo_btn.pack(side=tk.LEFT, padx=2)

        self._redo_btn = ttk.Button(self.frame, text="Повторить", state="disabled",
                                   command=lambda: self._fire("redo"))
        self._redo_btn.pack(side=tk.LEFT, padx=2)

        ttk.Separator(self.frame, orient=tk.VERTICAL).pack(side=tk.LEFT, fill=tk.Y, padx=5)

        # Layer filters
        ttk.Label(self.frame, text="Слои:").pack(side=tk.LEFT, padx=(5, 2))

        self._layers: dict[str, tk.BooleanVar] = {}

        for name, label in [
            ("forests", "Леса/Домены"),
            ("dcs", "Контроллеры"),
            ("computers", "Компьютеры"),
            ("subnets", "Подсети"),
            ("trusts", "Доверия"),
        ]:
            var = tk.BooleanVar(value=True)
            self._layers[name] = var
            cb = ttk.Checkbutton(self.frame, text=label, variable=var,
                                command=lambda n=name: self._fire(f"toggle_{n}"))
            cb.pack(side=tk.LEFT, padx=3)

        ttk.Separator(self.frame, orient=tk.VERTICAL).pack(side=tk.LEFT, fill=tk.Y, padx=5)

        # File operations
        self._add_btn = ttk.Button(self.frame, text="Добавить...",
                                  command=lambda: self._fire("show_add_menu"))
        self._add_btn.pack(side=tk.LEFT, padx=2)

    def set_on_change(self, callbacks: dict[str, Callable]):
        self._callbacks = callbacks

    def update_undo_redo(self, can_undo: bool, can_redo: bool,
                        undo_desc: str = "", redo_desc: str = ""):
        self._undo_btn.config(state="normal" if can_undo else "disabled")
        self._redo_btn.config(state="normal" if can_redo else "disabled")
        if undo_desc:
            self._undo_btn.config(text=f"Отменить: {undo_desc}")
        else:
            self._undo_btn.config(text="Отменить")
        if redo_desc:
            self._redo_btn.config(text=f"Повторить: {redo_desc}")
        else:
            self._redo_btn.config(text="Повторить")

    def get_layers(self) -> dict[str, bool]:
        return {name: var.get() for name, var in self._layers.items()}

    def _fire(self, action: str):
        if action in self._callbacks:
            self._callbacks[action]()
