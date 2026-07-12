from __future__ import annotations
import tkinter as tk
from typing import Callable
from models.config import StandConfig


class ContextMenu:
    def __init__(self, root: tk.Tk, config: StandConfig):
        self.root = root
        self.config = config
        self._callbacks: dict[str, Callable] = {}

    def register(self, action: str, callback: Callable):
        self._callbacks[action] = callback

    def build_empty_menu(self) -> tk.Menu:
        """Build menu for empty canvas space (shared by toolbar button and right-click)."""
        menu = tk.Menu(self.root, tearoff=0)
        if not self.config.forests:
            menu.add_command(label="Создать лес", command=lambda: self._fire("create_forest"))
        else:
            menu.add_command(label="Добавить лес", command=lambda: self._fire("create_forest"))
        menu.add_separator()
        menu.add_command(label="Создать подсеть", command=lambda: self._fire("create_subnet"))
        menu.add_separator()
        menu.add_command(label="Импорт из YAML", command=lambda: self._fire("import_yaml"))
        menu.add_command(label="Экспорт в YAML", command=lambda: self._fire("export_yaml"))
        return menu

    def show(self, event: tk.Event, obj_id: str | None):
        if obj_id is None:
            menu = self.build_empty_menu()
        elif obj_id.startswith("forest_"):
            menu = tk.Menu(self.root, tearoff=0)
            forest_name = obj_id.replace("forest_", "")
            menu.add_command(label="Добавить дочерний домен",
                           command=lambda: self._fire("add_child_domain", forest_name))
            menu.add_command(label="Добавить TreeRoot домен",
                           command=lambda: self._fire("add_treeroot_domain", forest_name))
            menu.add_command(label="Создать сайт",
                           command=lambda: self._fire("create_site", forest_name))
            menu.add_separator()
            menu.add_command(label="Удалить лес",
                           command=lambda: self._fire("delete_forest", forest_name))
        elif obj_id.startswith("domain_"):
            menu = tk.Menu(self.root, tearoff=0)
            # Format: domain_{forest.name}_{domain.name}
            remainder = obj_id[len("domain_"):]
            underscore_idx = remainder.find("_")
            forest_name = remainder[:underscore_idx] if underscore_idx != -1 else ""
            domain_name = remainder[underscore_idx + 1:] if underscore_idx != -1 else remainder
            qualified = f"{domain_name}({forest_name})"
            # Check domain type to decide available actions
            _, dom = self.config.find_domain(domain_name) if domain_name else (None, None)
            is_root = dom and dom.type == "root"
            menu.add_command(label="Добавить дочерний домен",
                           command=lambda: self._fire("add_child_domain_for", domain_name))
            if is_root:
                menu.add_command(label="Добавить TreeRoot домен",
                               command=lambda: self._fire("add_treeroot_domain_for", domain_name))
            menu.add_separator()
            menu.add_command(label="Добавить контроллер",
                           command=lambda: self._fire("add_dc", domain_name))
            menu.add_command(label="Добавить компьютер",
                           command=lambda: self._fire("add_computer", domain_name))
            menu.add_command(label="Создать доверие",
                           command=lambda: self._fire("create_trust", qualified))
            menu.add_separator()
            menu.add_command(label="Удалить домен",
                           command=lambda: self._fire("delete_domain", domain_name))
        elif obj_id.startswith("dc_"):
            menu = tk.Menu(self.root, tearoff=0)
            # Format: dc_domain_name|dc_name
            parts = obj_id.replace("dc_", "").split("|", 1)
            dc_name = parts[1] if len(parts) > 1 else parts[0]
            menu.add_command(label="Свойства",
                           command=lambda: self._fire("dc_properties", dc_name))
            menu.add_command(label="Переместить в сайт...",
                           command=lambda: self._fire("move_dc_to_site", dc_name))
            menu.add_command(label="Переместить в подсеть...",
                           command=lambda: self._fire("move_dc_to_subnet", dc_name))
            menu.add_separator()
            menu.add_command(label="Удалить",
                           command=lambda: self._fire("delete_dc", dc_name))
        elif obj_id.startswith("comp_"):
            menu = tk.Menu(self.root, tearoff=0)
            # Format: comp_domain_name|comp_name
            parts = obj_id.replace("comp_", "").split("|", 1)
            comp_name = parts[1] if len(parts) > 1 else parts[0]
            menu.add_command(label="Свойства",
                           command=lambda: self._fire("comp_properties", comp_name))
            menu.add_command(label="Переместить в сайт...",
                           command=lambda: self._fire("move_comp_to_site", comp_name))
            menu.add_command(label="Переместить в подсеть...",
                           command=lambda: self._fire("move_comp_to_subnet", comp_name))
            menu.add_separator()
            menu.add_command(label="Удалить",
                           command=lambda: self._fire("delete_computer", comp_name))
        elif obj_id.startswith("trust_"):
            menu = tk.Menu(self.root, tearoff=0)
            trust_idx = int(obj_id.replace("trust_", ""))
            menu.add_command(label="Удалить доверие",
                           command=lambda: self._fire("delete_trust", trust_idx))
        else:
            return

        try:
            menu.tk_popup(event.x_root, event.y_root)
        finally:
            menu.grab_release()

    def _fire(self, action: str, *args):
        if action in self._callbacks:
            self._callbacks[action](*args)
