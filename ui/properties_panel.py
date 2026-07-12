from __future__ import annotations
import tkinter as tk
from tkinter import ttk
from typing import Callable
from models.config import StandConfig


class PropertiesPanel:
    def __init__(self, parent: tk.Frame, config: StandConfig):
        self.parent = parent
        self.config = config
        self._on_change: Callable[[str, str, str], None] | None = None

        self.frame = ttk.LabelFrame(parent, text="Свойства", padding=10)
        self.frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        self._current_obj_id: str | None = None
        self._widgets: dict[str, tuple[ttk.Label, ttk.Widget]] = {}

        # Empty state
        self._empty_label = ttk.Label(
            self.frame, text="Выберите объект\nдля просмотра свойств",
            foreground="gray", justify=tk.CENTER,
        )
        self._empty_label.pack(expand=True)

    def set_on_change(self, callback: Callable[[str, str, str], None]):
        self._on_change = callback

    def show_object(self, obj_id: str, obj_type: str):
        self._clear()
        self._current_obj_id = obj_id

        if not obj_id:
            self._empty_label = ttk.Label(
                self.frame, text="Выберите объект\nдля просмотра свойств",
                foreground="gray", justify=tk.CENTER,
            )
            self._empty_label.pack(expand=True)
            return

        # Title
        display_id = obj_id
        if obj_type == "dc":
            parts = obj_id.replace("dc_", "").split("|", 1)
            display_id = parts[1] if len(parts) > 1 else parts[0]
        elif obj_type == "comp":
            parts = obj_id.replace("comp_", "").split("|", 1)
            display_id = parts[1] if len(parts) > 1 else parts[0]
        elif obj_type in ("forest", "domain"):
            display_id = obj_id.replace(f"{obj_type}_", "")
        title = ttk.Label(self.frame, text=f"{obj_type.upper()}: {display_id}",
                         font=("Arial", 11, "bold"))
        title.pack(anchor=tk.W, pady=(0, 10))

        # Find the object in config and show properties
        if obj_type == "dc":
            parts = obj_id.replace("dc_", "").split("|", 1)
            domain_name = parts[0] if len(parts) > 0 else ""
            dc_name = parts[1] if len(parts) > 1 else parts[0]
            self._show_dc_properties(dc_name, domain_name)
        elif obj_type == "comp":
            parts = obj_id.replace("comp_", "").split("|", 1)
            domain_name = parts[0] if len(parts) > 0 else ""
            comp_name = parts[1] if len(parts) > 1 else parts[0]
            self._show_computer_properties(comp_name, domain_name)
        elif obj_type == "domain":
            self._show_domain_properties(obj_id.replace("domain_", ""))
        elif obj_type == "forest":
            self._show_forest_properties(obj_id.replace("forest_", ""))
        elif obj_type == "trust":
            trust_idx = int(obj_id.replace("trust_", ""))
            self._show_trust_properties(trust_idx)

    def _show_dc_properties(self, dc_name: str, domain_name: str = ""):
        dc = self._find_dc(dc_name, domain_name)
        if not dc:
            return

        self._add_field("Имя:", dc.name, "name")
        self._add_field("ОС:", dc.os, "os")
        self._add_field("IP:", dc.ip or "", "ip")
        self._add_field("Сайт:", dc.site, "site")
        self._add_field("Подсеть:", dc.subnet_id, "subnet_id")
        self._add_combo("Тип:", ["primary", "additional"],
                       "primary" if dc.primary else "additional", "primary")

        # Flags
        self._add_check("DNS-сервер", dc.dns_server, "dns_server")

        dns_ips = self.config.get_dns_ips()
        if dc.dns_server:
            self._add_field("DNS IP:", dc.dns or (dc.ip.split("/")[0] if dc.ip else ""), "dns")
        else:
            self._add_combo("DNS IP:", dns_ips, dc.dns or (dns_ips[0] if dns_ips else ""), "dns")

        self._add_check("Глобальный каталог", dc.global_catalog, "global_catalog")

        if dc.gateway:
            self._add_field("Шлюз:", dc.gateway, "gateway")

    def _show_computer_properties(self, comp_name: str, domain_name: str = ""):
        comp = self._find_computer(comp_name, domain_name)
        if not comp:
            return

        self._add_field("Имя:", comp.name, "name")
        self._add_field("ОС:", comp.os, "os")
        self._add_field("IP:", comp.ip or "", "ip")
        self._add_field("Сайт:", comp.site, "site")
        self._add_field("Подсеть:", comp.subnet_id, "subnet_id")
        dns_ips = self.config.get_dns_ips()
        self._add_combo("DNS IP:", dns_ips, comp.dns or (dns_ips[0] if dns_ips else ""), "dns")

        if comp.gateway:
            self._add_field("Шлюз:", comp.gateway, "gateway")

    def _show_domain_properties(self, domain_name: str):
        for forest in self.config.forests:
            for domain in forest.domains:
                if domain.name == domain_name:
                    self._add_field("Имя:", domain.name, "name")
                    self._add_field("Тип:", domain.type, "type")
                    if domain.type == "child":
                        self._add_field("Родитель:", domain.parent, "parent")
                    self._add_field("Лес:", forest.name, "forest")
                    self._add_field("DC:", str(len(domain.domain_controllers)), "dc_count")
                    self._add_field("Компьютеров:", str(len(domain.computers)), "comp_count")
                    return

    def _show_forest_properties(self, forest_name: str):
        forest = self.config.find_forest(forest_name)
        if not forest:
            return

        self._add_field("Имя:", forest.name, "name")
        self._add_field("Функциональный уровень:", forest.functional_level, "fl")
        self._add_field("Доменов:", str(len(forest.domains)), "domain_count")
        self._add_field("Сайтов:", str(len(forest.sites)), "site_count")

    def _show_trust_properties(self, trust_idx: int):
        if trust_idx >= len(self.config.trusts):
            return
        trust = self.config.trusts[trust_idx]
        self._add_field("Домен A:", trust.domain_a, "domain_a")
        self._add_field("Домен B:", trust.domain_b, "domain_b")
        self._add_field("Тип:", trust.type.value, "type")
        self._add_field("Направление:", trust.direction.value, "direction")
        self._add_field("Транзитивное:", "Да" if trust.transitive else "Нет", "transitive")

    def _add_field(self, label_text: str, value: str, field_name: str):
        frame = ttk.Frame(self.frame)
        frame.pack(fill=tk.X, pady=2)

        label = ttk.Label(frame, text=label_text, width=18, anchor=tk.W)
        label.pack(side=tk.LEFT)

        entry = ttk.Entry(frame)
        entry.insert(0, value)
        entry.config(state="readonly")
        entry.pack(side=tk.LEFT, fill=tk.X, expand=True)

        self._widgets[field_name] = (label, entry)

    def _add_combo(self, label_text: str, values: list[str], current: str, field_name: str):
        frame = ttk.Frame(self.frame)
        frame.pack(fill=tk.X, pady=2)

        label = ttk.Label(frame, text=label_text, width=18, anchor=tk.W)
        label.pack(side=tk.LEFT)

        combo = ttk.Combobox(frame, values=values, state="readonly")
        combo.set(current)
        combo.pack(side=tk.LEFT, fill=tk.X, expand=True)

        self._widgets[field_name] = (label, combo)

    def _add_check(self, label_text: str, checked: bool, field_name: str):
        var = tk.BooleanVar(value=checked)
        check = tk.Checkbutton(self.frame, text=label_text, variable=var,
                              onvalue=True, offvalue=False)
        if checked:
            check.select()
        else:
            check.deselect()
        check.pack(anchor=tk.W, pady=2)
        self._widgets[field_name] = (var, check)

    def _clear(self):
        for widget in self.frame.winfo_children():
            widget.destroy()
        self._widgets.clear()

    def _find_dc(self, name: str, domain_name: str = ""):
        for forest in self.config.forests:
            for domain in forest.domains:
                if domain_name and domain.name != domain_name:
                    continue
                for dc in domain.domain_controllers:
                    if dc.name == name:
                        return dc
        return None

    def _find_computer(self, name: str, domain_name: str = ""):
        for forest in self.config.forests:
            for domain in forest.domains:
                if domain_name and domain.name != domain_name:
                    continue
                for comp in domain.computers:
                    if comp.name == name:
                        return comp
        return None
