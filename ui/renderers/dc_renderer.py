from __future__ import annotations
import tkinter as tk
from .base import BaseRenderer


class DcRenderer(BaseRenderer):
    def draw_dc(self, dc_id: str, x: int, y: int, name: str, domain_name: str,
                os_name: str = "", ip: str = "", is_primary: bool = True,
                is_gc: bool = True, is_dns: bool = True,
                dns_ip: str = "") -> list[int]:
        self.clear(dc_id)
        items = []

        w, h = 160, 80
        if is_primary:
            bg = "#cce5ff"
            outline = "#004085"
        else:
            bg = "#e2e3e5"
            outline = "#383d41"

        rect = self.canvas.create_rectangle(
            x, y, x + w, y + h,
            fill=bg, outline=outline, width=2,
        )
        items.append(rect)

        # Icon
        icon = self.canvas.create_text(
            x + 10, y + 8, text="DC",
            anchor=tk.NW, font=("Arial", 10, "bold"),
            fill=outline,
        )
        items.append(icon)

        # Name
        name_text = self.canvas.create_text(
            x + 35, y + 6, text=name, anchor=tk.NW,
            font=("Arial", 9, "bold"), fill="#212529",
        )
        items.append(name_text)

        # DNS hostname
        dns_name = f"{name.lower()}.{domain_name}"
        dns_text = self.canvas.create_text(
            x + 35, y + 22, text=dns_name, anchor=tk.NW,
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
        dns_display = dns_ip or (ip.split("/")[0] if ip and is_dns else "")
        if dns_display:
            dns_text = self.canvas.create_text(
                x + 5, y + 52, text=f"DNS: {dns_display}", anchor=tk.NW,
                font=("Arial", 7), fill="#28a745",
            )
            items.append(dns_text)

        # Flags
        flags = []
        if is_gc:
            flags.append("GC")
        if is_dns:
            flags.append("DNS")
        if is_primary:
            flags.append("P")

        if flags:
            flag_text = self.canvas.create_text(
                x + w - 5, y + 5, text=" ".join(flags),
                anchor=tk.NE, font=("Arial", 8, "bold"),
                fill="#dc3545",
            )
            items.append(flag_text)

        self._items[dc_id] = items
        return items

    def get_hit_rect(self, dc_id: str) -> tuple[int, int, int, int] | None:
        if dc_id in self._items and self._items[dc_id]:
            coords = self.canvas.coords(self._items[dc_id][0])
            if len(coords) >= 4:
                return (int(coords[0]), int(coords[1]), int(coords[2]), int(coords[3]))
        return None
