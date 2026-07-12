import tkinter as tk
from .base import BaseRenderer


class ForestRenderer(BaseRenderer):
    def draw_forest(self, forest_id: str, x: int, y: int, width: int, height: int,
                    name: str, color: str = "#e8f4fd") -> list[int]:
        self.clear(forest_id)
        items = []

        # Dashed rectangle for forest
        rect = self.canvas.create_rectangle(
            x, y, x + width, y + height,
            fill=color, outline="#4a90d9", width=2,
            dash=(6, 4), stipple="gray25",
        )
        items.append(rect)

        # Label
        label = self.canvas.create_text(
            x + 10, y + 5, text=f"Forest: {name}",
            anchor=tk.NW, font=("Arial", 11, "bold"),
            fill="#2c5f8a",
        )
        items.append(label)

        self._items[forest_id] = items
        return items

    def update_forest(self, forest_id: str, width: int, height: int):
        if forest_id in self._items and self._items[forest_id]:
            rect_item = self._items[forest_id][0]
            coords = self.canvas.coords(rect_item)
            if len(coords) >= 4:
                self.canvas.coords(rect_item, coords[0], coords[1],
                                   coords[0] + width, coords[1] + height)
