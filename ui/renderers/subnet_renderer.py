import tkinter as tk
from .base import BaseRenderer


class SubnetRenderer(BaseRenderer):
    def draw_subnet(self, subnet_id: str, x: int, y: int, cidr: str,
                    color: str = "#d1ecf1") -> list[int]:
        self.clear(subnet_id)
        items = []

        w, h = 160, 35

        # Cloud-like shape (oval)
        oval = self.canvas.create_oval(
            x, y, x + w, y + h,
            fill=color, outline="#17a2b8", width=1,
        )
        items.append(oval)

        # CIDR label
        label = self.canvas.create_text(
            x + w // 2, y + h // 2, text=cidr,
            anchor=tk.CENTER, font=("Arial", 9),
            fill="#0c5460",
        )
        items.append(label)

        self._items[subnet_id] = items
        return items
