from __future__ import annotations
import tkinter as tk
from typing import Any


class BaseRenderer:
    """Base class for rendering objects on the canvas."""

    def __init__(self, canvas: tk.Canvas):
        self.canvas = canvas
        self._items: dict[str, list[int]] = {}  # obj_id -> canvas item ids

    def clear(self, obj_id: str):
        if obj_id in self._items:
            for item_id in self._items[obj_id]:
                self.canvas.delete(item_id)
            del self._items[obj_id]

    def clear_all(self):
        for obj_id in list(self._items.keys()):
            self.clear(obj_id)

    def ids(self) -> list[str]:
        return list(self._items.keys())

    def get_position(self, obj_id: str) -> tuple[int, int] | None:
        if obj_id in self._items and self._items[obj_id]:
            item_id = self._items[obj_id][0]
            coords = self.canvas.coords(item_id)
            if len(coords) >= 2:
                return (int(coords[0]), int(coords[1]))
        return None

    def set_position(self, obj_id: str, x: int, y: int):
        if obj_id in self._items and self._items[obj_id]:
            item_id = self._items[obj_id][0]
            coords = self.canvas.coords(item_id)
            if len(coords) >= 2:
                dx = x - coords[0]
                dy = y - coords[1]
                for iid in self._items[obj_id]:
                    self.canvas.move(iid, dx, dy)
