import tkinter as tk
from .base import BaseRenderer


class DomainRenderer(BaseRenderer):
    DOMAIN_HEIGHT = 130

    def draw_domain(self, domain_id: str, x: int, y: int, width: int, height: int,
                    name: str, domain_type: str = "root",
                    color: str = "#d4edda") -> list[int]:
        self.clear(domain_id)
        items = []

        # Rectangle for domain
        outline_color = "#28a745" if domain_type == "root" else "#ffc107"
        rect = self.canvas.create_rectangle(
            x, y, x + width, y + height,
            fill=color, outline=outline_color, width=2,
        )
        items.append(rect)

        # Label
        if domain_type == "root":
            type_label = "(Root)"
        elif domain_type == "tree-root":
            type_label = "(TreeRoot)"
        else:
            type_label = "(Child)"
        label = self.canvas.create_text(
            x + 10, y + 5, text=f"Domain: {name} {type_label}",
            anchor=tk.NW, font=("Arial", 10, "bold"),
            fill="#155724",
        )
        items.append(label)

        # Action buttons at the bottom
        btn_y = y + height - 20
        btn_child = self.canvas.create_text(
            x + 10, btn_y, text="+ Дочерний домен",
            anchor=tk.NW, font=("Arial", 8),
            fill="#007bff", tags=("domain_btn",),
        )
        items.append(btn_child)

        if domain_type == "root":
            btn_treeroot = self.canvas.create_text(
                x + width // 2 + 10, btn_y, text="+ TreeRoot домен",
                anchor=tk.NW, font=("Arial", 8),
                fill="#007bff", tags=("domain_btn",),
            )
            items.append(btn_treeroot)

        self._items[domain_id] = items
        return items

    def get_button_at(self, domain_id: str, x: float, y: float) -> str | None:
        """Check if click is on one of the action buttons. Returns 'child' or 'treeroot'."""
        items = self._items.get(domain_id, [])
        if len(items) < 3:
            return None

        # items[2] = "+ Дочерний домен", items[3] = "+ TreeRoot домен" (if present)
        for i, item_id in enumerate(items[2:], start=2):
            coords = self.canvas.bbox(item_id)
            if coords and coords[0] <= x <= coords[2] and coords[1] <= y <= coords[3]:
                return "treeroot" if i == 3 else "child"
        return None
