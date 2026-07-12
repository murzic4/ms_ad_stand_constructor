from __future__ import annotations
import tkinter as tk
from .base import BaseRenderer


class ComputerRenderer(BaseRenderer):
    def draw_computer(self, comp_id: str, x: int, y: int, name: str,
                      domain_name: str, os_name: str = "",
                      ip: str = "", dns_ip: str = "") -> list[int]:
        self.clear(comp_id)
        items = []

        w, h = 160, 70
        bg = "#fff3cd"
        outline = "#856404"

        rect = self.canvas.create_rectangle(
            x, y, x + w, y + h,
            fill=bg, outline=outline, width=1,
        )
        items.append(rect)

        # Icon
        icon = self.canvas.create_text(
            x + 8, y + 6, text="PC",
            anchor=tk.NW, font=("Arial", 9, "bold"),
            fill=outline,
        )
        items.append(icon)

        # Name
        name_text = self.canvas.create_text(
            x + 30, y + 5, text=name, anchor=tk.NW,
            font=("Arial", 9, "bold"), fill="#212529",
        )
        items.append(name_text)

        # DNS hostname
        dns_name = f"{name.lower()}.{domain_name}"
        dns_text = self.canvas.create_text(
            x + 30, y + 21, text=dns_name, anchor=tk.NW,
            font=("Arial", 7), fill="#495057",
        )
        items.append(dns_text)

        # IP
        if ip:
            ip_display = ip.split("/")[0] if "/" in ip else ip
            ip_text = self.canvas.create_text(
                x + 5, y + 38, text=ip_display, anchor=tk.NW,
                font=("Arial", 8), fill="#6c757d",
            )
            items.append(ip_text)

        # DNS IP
        if dns_ip:
            dns_text = self.canvas.create_text(
                x + 5, y + 52, text=f"DNS: {dns_ip}", anchor=tk.NW,
                font=("Arial", 7), fill="#28a745",
            )
            items.append(dns_text)

        self._items[comp_id] = items
        return items

    def get_hit_rect(self, comp_id: str) -> tuple[int, int, int, int] | None:
        if comp_id in self._items and self._items[comp_id]:
            coords = self.canvas.coords(self._items[comp_id][0])
            if len(coords) >= 4:
                return (int(coords[0]), int(coords[1]), int(coords[2]), int(coords[3]))
        return None
