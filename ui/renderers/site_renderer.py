import tkinter as tk
from .base import BaseRenderer


class SiteRenderer(BaseRenderer):
    def draw_site(self, site_id: str, x: int, y: int, width: int, height: int,
                  name: str, color: str = "#f8d7da") -> list[int]:
        self.clear(site_id)
        items = []

        # Rounded rectangle (simulated with oval + rectangle)
        rect = self.canvas.create_rectangle(
            x, y, x + width, y + height,
            fill=color, outline="#dc3545", width=2,
            dash=(3, 2),
        )
        items.append(rect)

        # Label
        label = self.canvas.create_text(
            x + 10, y + 5, text=f"Site: {name}",
            anchor=tk.NW, font=("Arial", 10, "bold"),
            fill="#721c24",
        )
        items.append(label)

        self._items[site_id] = items
        return items
