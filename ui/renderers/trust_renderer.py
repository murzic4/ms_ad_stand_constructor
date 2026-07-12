import tkinter as tk
import math
from .base import BaseRenderer


class TrustRenderer(BaseRenderer):
    def draw_trust(self, trust_id: str, x1: int, y1: int, x2: int, y2: int,
                   trust_type: str, direction: str, label: str = "") -> list[int]:
        self.clear(trust_id)
        items = []

        # Hit area (wide invisible line for easy clicking)
        hit_line = self.canvas.create_line(
            x1, y1, x2, y2,
            fill="", width=12,
        )
        items.append(hit_line)

        # Visible line
        line = self.canvas.create_line(
            x1, y1, x2, y2,
            fill="#6f42c1", width=2,
        )
        items.append(line)

        # Arrowheads
        angle = math.atan2(y2 - y1, x2 - x1)
        arrow_len = 12
        arrow_angle = 0.4

        if direction in ("two-way", "inbound"):
            # Arrow at end (pointing to x2, y2)
            ax1 = x2 - arrow_len * math.cos(angle - arrow_angle)
            ay1 = y2 - arrow_len * math.sin(angle - arrow_angle)
            ax2 = x2 - arrow_len * math.cos(angle + arrow_angle)
            ay2 = y2 - arrow_len * math.sin(angle + arrow_angle)
            arrow1 = self.canvas.create_polygon(
                x2, y2, ax1, ay1, ax2, ay2,
                fill="#6f42c1", outline="#6f42c1",
            )
            items.append(arrow1)

        if direction in ("two-way", "outbound"):
            # Arrow at start (pointing to x1, y1)
            bx1 = x1 + arrow_len * math.cos(angle - arrow_angle)
            by1 = y1 + arrow_len * math.sin(angle - arrow_angle)
            bx2 = x1 + arrow_len * math.cos(angle + arrow_angle)
            by2 = y1 + arrow_len * math.sin(angle + arrow_angle)
            arrow2 = self.canvas.create_polygon(
                x1, y1, bx1, by1, bx2, by2,
                fill="#6f42c1", outline="#6f42c1",
            )
            items.append(arrow2)

        # Label
        mid_x = (x1 + x2) // 2
        mid_y = (y1 + y2) // 2
        display_label = label or trust_type
        lbl = self.canvas.create_text(
            mid_x, mid_y - 10, text=display_label,
            anchor=tk.CENTER, font=("Arial", 8),
            fill="#6f42c1",
        )
        items.append(lbl)

        self._items[trust_id] = items
        return items

    def get_hit_rect(self, trust_id: str) -> tuple[int, int, int, int] | None:
        items = self._items.get(trust_id)
        if items:
            return self.canvas.bbox(items[0])
        return None
