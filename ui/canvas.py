from __future__ import annotations
import tkinter as tk
from tkinter import ttk
from typing import Callable
from models.config import StandConfig
from models.forest import Forest, Domain
from models.dc import DomainController
from models.computer import Computer
from .renderers.forest_renderer import ForestRenderer
from .renderers.domain_renderer import DomainRenderer
from .renderers.dc_renderer import DcRenderer
from .renderers.computer_renderer import ComputerRenderer
from .renderers.site_renderer import SiteRenderer
from .renderers.subnet_renderer import SubnetRenderer
from .renderers.trust_renderer import TrustRenderer


class StandCanvas:
    """Main canvas for rendering and interacting with the AD stand."""

    FOREST_COLORS = ["#e8f4fd", "#fce4ec", "#e8f5e9", "#fff8e1", "#f3e5f5"]
    DOMAIN_COLORS = ["#d4edda", "#d1ecf1", "#fff3cd", "#f8d7da", "#e2e3e5"]

    def __init__(self, parent: tk.Frame, config: StandConfig):
        self.parent = parent
        self.config = config

        # Canvas frame with scrollbars
        self.canvas_frame = ttk.Frame(parent)
        self.canvas_frame.pack(fill=tk.BOTH, expand=True)

        self.h_scroll = ttk.Scrollbar(self.canvas_frame, orient=tk.HORIZONTAL)
        self.v_scroll = ttk.Scrollbar(self.canvas_frame, orient=tk.VERTICAL)

        self.canvas = tk.Canvas(
            self.canvas_frame,
            bg="white",
            xscrollcommand=self.h_scroll.set,
            yscrollcommand=self.v_scroll.set,
            scrollregion=(0, 0, 3000, 2000),
        )

        self.h_scroll.config(command=self.canvas.xview)
        self.v_scroll.config(command=self.canvas.yview)

        self.h_scroll.pack(side=tk.BOTTOM, fill=tk.X)
        self.v_scroll.pack(side=tk.RIGHT, fill=tk.Y)
        self.canvas.pack(fill=tk.BOTH, expand=True)

        # Renderers
        self.forest_renderer = ForestRenderer(self.canvas)
        self.domain_renderer = DomainRenderer(self.canvas)
        self.dc_renderer = DcRenderer(self.canvas)
        self.computer_renderer = ComputerRenderer(self.canvas)
        self.site_renderer = SiteRenderer(self.canvas)
        self.subnet_renderer = SubnetRenderer(self.canvas)
        self.trust_renderer = TrustRenderer(self.canvas)

        # Object positions: obj_id -> (x, y)
        self._positions: dict[str, tuple[int, int]] = {}

        # Drag state
        self._drag_data: dict = {}
        self._dragging = False

        # Selection
        self._selected_id: str | None = None
        self._selection_rect: int | None = None

        # Layer visibility
        self._show_forests = True
        self._show_dcs = True
        self._show_computers = True
        self._show_subnets = True
        self._show_trusts = True

        # Callbacks
        self._on_object_selected: Callable[[str, str], None] | None = None
        self._on_object_moved: Callable[[str, int, int], None] | None = None
        self._on_context_menu: Callable[[tk.Event, str | None], None] | None = None
        self._on_action_button: Callable[[str], None] | None = None

        # Bind events
        self.canvas.bind("<Button-1>", self._on_click)
        self.canvas.bind("<B1-Motion>", self._on_drag)
        self.canvas.bind("<ButtonRelease-1>", self._on_drop)
        self.canvas.bind("<Button-3>", self._on_right_click)
        self.canvas.bind("<MouseWheel>", self._on_mousewheel)

    def set_on_object_selected(self, callback: Callable[[str, str], None]):
        self._on_object_selected = callback

    def set_on_object_moved(self, callback: Callable[[str, int, int], None]):
        self._on_object_moved = callback

    def set_on_context_menu(self, callback: Callable[[tk.Event, str | None], None]):
        self._on_context_menu = callback

    def set_on_action_button(self, callback: Callable[[str], None]):
        self._on_action_button = callback

    def set_layer_visibility(self, forests: bool = True, dcs: bool = True,
                             computers: bool = True, subnets: bool = True,
                             trusts: bool = True):
        self._show_forests = forests
        self._show_dcs = dcs
        self._show_computers = computers
        self._show_subnets = subnets
        self._show_trusts = trusts

    def refresh(self):
        """Redraw all objects on the canvas."""
        self.clear_all()
        self._positions.clear()

        if self._show_subnets:
            self._draw_subnets()

        if self._show_forests:
            self._draw_forests_and_domains()

        if self._show_dcs:
            self._draw_dcs()

        if self._show_computers:
            self._draw_computers()

        if self._show_trusts:
            self._draw_trusts()

    def clear_all(self):
        self.canvas.delete("all")
        self._selection_rect = None

    def _draw_subnets(self):
        x, y = 50, 1650
        for i, subnet in enumerate(self.config.subnets):
            sx = x + (i % 4) * 180
            sy = y + (i // 4) * 50
            self.subnet_renderer.draw_subnet(
                f"subnet_{subnet.id}", sx, sy, subnet.cidr
            )
            self._positions[f"subnet_{subnet.id}"] = (sx, sy)

    def _draw_forests_and_domains(self):
        x_offset = 30
        y_offset = 30

        for fi, forest in enumerate(self.config.forests):
            fx = x_offset + fi * 800
            fy = y_offset

            # Calculate forest size
            domain_count = len(forest.domains)
            forest_h = max(300, 130 + domain_count * 150)
            forest_w = 750

            # Draw forest background
            color = self.FOREST_COLORS[fi % len(self.FOREST_COLORS)]
            self.forest_renderer.draw_forest(
                f"forest_{forest.name}", fx, fy, forest_w, forest_h,
                forest.name, color
            )
            self._positions[f"forest_{forest.name}"] = (fx, fy)

            # Draw domains
            for di, domain in enumerate(forest.domains):
                dx = fx + 20
                dy = fy + 30 + di * 150
                dw = forest_w - 40
                dh = DomainRenderer.DOMAIN_HEIGHT

                d_color = self.DOMAIN_COLORS[di % len(self.DOMAIN_COLORS)]
                domain_id = f"domain_{forest.name}_{domain.name}"
                self.domain_renderer.draw_domain(
                    domain_id, dx, dy, dw, dh,
                    domain.name, domain.type, d_color,
                )
                self._positions[domain_id] = (dx, dy)

    def _draw_dcs(self):
        dc_y_base = 350
        for fi, forest in enumerate(self.config.forests):
            for di, domain in enumerate(forest.domains):
                fx = self._positions.get(f"forest_{forest.name}", (0, 0))[0]
                dx_base = fx + 30
                dy_base = 350 + di * 200

                for ci, dc in enumerate(domain.domain_controllers):
                    cx = dx_base + (ci % 3) * 180
                    cy = dy_base + (ci // 3) * 80

                    ip = dc.ip
                    if not ip and dc.network_ref:
                        addr = self.config.addresses.get(dc.network_ref)
                        if addr:
                            ip = addr.ip

                    dc_key = f"dc_{domain.name}|{dc.name}"
                    self.dc_renderer.draw_dc(
                        dc_key, cx, cy, dc.name, domain.name, dc.os,
                        ip, dc.primary, dc.global_catalog, dc.dns_server,
                        dc.dns,
                    )
                    self._positions[dc_key] = (cx, cy)

    def _draw_computers(self):
        for fi, forest in enumerate(self.config.forests):
            for di, domain in enumerate(forest.domains):
                fx = self._positions.get(f"forest_{forest.name}", (0, 0))[0]
                cx_base = fx + 30
                cy_base = 600 + di * 200

                for ci, comp in enumerate(domain.computers):
                    cx = cx_base + (ci % 4) * 170
                    cy = cy_base + (ci // 4) * 70

                    ip = comp.ip
                    if not ip and comp.network_ref:
                        addr = self.config.addresses.get(comp.network_ref)
                        if addr:
                            ip = addr.ip

                    comp_key = f"comp_{domain.name}|{comp.name}"
                    self.computer_renderer.draw_computer(
                        comp_key, cx, cy, comp.name, domain.name,
                        comp.os, ip, comp.dns,
                    )
                    self._positions[comp_key] = (cx, cy)

    def _draw_trusts(self):
        def _resolve_pos(qualified: str):
            # Format: domain.name(forest.name) or legacy forest:domain
            parts = qualified.rsplit("(", 1)
            if len(parts) == 2 and parts[1].endswith(")"):
                forest = parts[1][:-1]
                domain = parts[0]
                return self._positions.get(f"domain_{forest}_{domain}")
            parts = qualified.split(":", 1)
            if len(parts) == 2:
                return self._positions.get(f"domain_{parts[0]}_{parts[1]}")
            # Backward compat: old unqualified names
            for k, v in self._positions.items():
                if k.startswith("domain_") and k.endswith(f"_{qualified}"):
                    return v
            return None

        for ti, trust in enumerate(self.config.trusts):
            pos_a = _resolve_pos(trust.domain_a)
            pos_b = _resolve_pos(trust.domain_b)

            if pos_a and pos_b:
                x1 = pos_a[0] + 375
                y1 = pos_a[1] + 50
                x2 = pos_b[0] + 375
                y2 = pos_b[1] + 50

                self.trust_renderer.draw_trust(
                    f"trust_{ti}", x1, y1, x2, y2,
                    trust.type, trust.direction,
                    f"{trust.type} ({trust.direction})",
                )

    # --- Interaction handlers ---

    def _on_click(self, event: tk.Event):
        x = self.canvas.canvasx(event.x)
        y = self.canvas.canvasy(event.y)

        # Find clicked object
        obj_id = self._find_object_at(x, y)

        # Handle action buttons (don't select, fire action)
        if obj_id and obj_id.startswith("action_"):
            if self._on_action_button:
                self._on_action_button(obj_id)
            return

        self._select_object(obj_id)

        if obj_id:
            self._drag_data = {"obj_id": obj_id, "start_x": x, "start_y": y}
        else:
            self._drag_data = {}

    def _on_drag(self, event: tk.Event):
        if not self._drag_data or "obj_id" not in self._drag_data:
            return

        x = self.canvas.canvasx(event.x)
        y = self.canvas.canvasy(event.y)
        obj_id = self._drag_data["obj_id"]

        dx = x - self._drag_data["start_x"]
        dy = y - self._drag_data["start_y"]

        # Move all items of this object
        items = self.canvas.find_overlapping(
            self._drag_data["start_x"] - 5,
            self._drag_data["start_y"] - 5,
            self._drag_data["start_x"] + 200,
            self._drag_data["start_y"] + 100,
        )

        # Move the specific object items
        self._move_object(obj_id, dx, dy)

        self._drag_data["start_x"] = x
        self._drag_data["start_y"] = y
        self._dragging = True

    def _on_drop(self, event: tk.Event):
        if self._dragging and self._drag_data and "obj_id" in self._drag_data:
            obj_id = self._drag_data["obj_id"]
            pos = self._positions.get(obj_id)
            if pos and self._on_object_moved:
                self._on_object_moved(obj_id, pos[0], pos[1])

            # Redraw trust arrows when a domain is moved
            if obj_id.startswith("domain_") and self._show_trusts:
                self.trust_renderer.clear_all()
                self._draw_trusts()

        self._drag_data = {}
        self._dragging = False

    def _on_right_click(self, event: tk.Event):
        x = self.canvas.canvasx(event.x)
        y = self.canvas.canvasy(event.y)
        obj_id = self._find_object_at(x, y)
        if self._on_context_menu:
            self._on_context_menu(event, obj_id)

    def _on_mousewheel(self, event: tk.Event):
        if event.state & 0x4:  # Ctrl held
            delta = event.delta // 120
            scale = 1.1 if delta > 0 else 0.9
            self.canvas.scale("all", event.x, event.y, scale, scale)
            self.canvas.configure(scrollregion=self.canvas.bbox("all"))

    def _find_object_at(self, x: float, y: float) -> str | None:
        """Find the topmost object at coordinates."""
        # Check DCs first (they're on top)
        if self._show_dcs:
            for dc_id, pos in self._positions.items():
                if dc_id.startswith("dc_"):
                    rect = self.dc_renderer.get_hit_rect(dc_id)
                    if rect and rect[0] <= x <= rect[2] and rect[1] <= y <= rect[3]:
                        return dc_id

        # Check computers
        if self._show_computers:
            for comp_id, pos in self._positions.items():
                if comp_id.startswith("comp_"):
                    rect = self.computer_renderer.get_hit_rect(comp_id)
                    if rect and rect[0] <= x <= rect[2] and rect[1] <= y <= rect[3]:
                        return comp_id

        # Check domains (buttons first, then rectangle)
        if self._show_forests:
            for dom_id, pos in self._positions.items():
                if dom_id.startswith("domain_"):
                    dx, dy = pos
                    dh = DomainRenderer.DOMAIN_HEIGHT
                    if dx <= x <= dx + 670 and dy <= y <= dy + dh:
                        # Check if clicked on an action button
                        btn = self.domain_renderer.get_button_at(dom_id, x, y)
                        if btn == "child":
                            return f"action_child_{dom_id.replace('domain_', '')}"
                        elif btn == "treeroot":
                            return f"action_treeroot_{dom_id.replace('domain_', '')}"
                        return dom_id

            # Check forests
            for forest_id, pos in self._positions.items():
                if forest_id.startswith("forest_"):
                    fx, fy = pos
                    if fx <= x <= fx + 750 and fy <= y <= fy + 300:
                        return forest_id

        # Check trusts
        if self._show_trusts:
            for trust_id, items in self.trust_renderer._items.items():
                if trust_id.startswith("trust_"):
                    for item_id in items:
                        coords = self.canvas.bbox(item_id)
                        if coords and coords[0] <= x <= coords[2] and coords[1] <= y <= coords[3]:
                            return trust_id

        return None

    def _select_object(self, obj_id: str | None):
        # Deselect previous
        if self._selection_rect:
            self.canvas.delete(self._selection_rect)
            self._selection_rect = None

        self._selected_id = obj_id

        if obj_id and obj_id in self._positions:
            pos = self._positions[obj_id]
            # Determine size based on type
            w, h = 140, 60
            if obj_id.startswith("forest_"):
                w, h = 750, 300
            elif obj_id.startswith("domain_"):
                w, h = 670, DomainRenderer.DOMAIN_HEIGHT
            elif obj_id.startswith("dc_"):
                w, h = 160, 70
            elif obj_id.startswith("comp_"):
                w, h = 160, 60
            elif obj_id.startswith("trust_"):
                items = self.trust_renderer._items.get(obj_id, [])
                if items:
                    bbox = self.canvas.bbox(items[0])
                    if bbox:
                        w, h = bbox[2] - bbox[0], bbox[3] - bbox[1]

            self._selection_rect = self.canvas.create_rectangle(
                pos[0] - 3, pos[1] - 3, pos[0] + w + 3, pos[1] + h + 3,
                outline="#007bff", width=2, dash=(4, 2),
            )
            self.canvas.tag_raise(self._selection_rect)

        if self._on_object_selected:
            obj_type = obj_id.split("_")[0] if obj_id else ""
            self._on_object_selected(obj_id or "", obj_type)

    def _move_object(self, obj_id: str, dx: float, dy: float):
        """Move object by delta."""
        items = []
        if obj_id.startswith("dc_"):
            items = self.dc_renderer._items.get(obj_id, [])
        elif obj_id.startswith("comp_"):
            items = self.computer_renderer._items.get(obj_id, [])
        elif obj_id.startswith("domain_"):
            items = self.domain_renderer._items.get(obj_id, [])
        elif obj_id.startswith("forest_"):
            items = self.forest_renderer._items.get(obj_id, [])
        elif obj_id.startswith("subnet_"):
            items = self.subnet_renderer._items.get(obj_id, [])

        for item_id in items:
            self.canvas.move(item_id, dx, dy)

        # Update position
        old_pos = self._positions.get(obj_id, (0, 0))
        self._positions[obj_id] = (int(old_pos[0] + dx), int(old_pos[1] + dy))

        # Move selection rect
        if self._selection_rect and self._selected_id == obj_id:
            self.canvas.move(self._selection_rect, dx, dy)

    def get_position(self, obj_id: str) -> tuple[int, int] | None:
        return self._positions.get(obj_id)
