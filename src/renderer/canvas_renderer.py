"""Canvas renderer: draws PathSegment list onto a Tkinter Canvas."""

import math
import tkinter as tk
from typing import List, Optional, Set

from src.parser.types import Point, PathSegment
from src.renderer.coordinate_system import CoordinateSystem


_DASH_MAP = {
    'solid': None,
    'dashed': (8, 4),
    'dotted': (2, 4),
    'dash-dot': (8, 4, 2, 4),
}


class CanvasRenderer:
    """Renders G-code segments on a Tkinter Canvas."""

    def __init__(self, coords: CoordinateSystem):
        self.coords = coords
        self.canvas: Optional[tk.Canvas] = None
        self._segment_items: dict[str, list[int]] = {}
        self._tool_items: list[int] = []
        self._grid_items: list[int] = []

        self.show_grid: bool = True
        self.show_rapid: bool = True
        self.show_points: bool = False
        self.hide_after_position: bool = False
        self.sim_index: int = -1

        # Appearance
        self.rapid_width: int = 1
        self.cutting_width: int = 2
        self.arc_width: int = 2
        self.highlight_width: int = 3
        self.rapid_dash: str = 'dashed'
        self.cutting_dash: str = 'solid'
        self.arc_dash: str = 'solid'
        self.point_size: int = 3
        self.rapid_color: str = '#00FF00'
        self.cutting_color: str = '#FFFFFF'
        self.arc_color: str = '#FFFF00'
        self.dwell_color: str = '#FF8800'
        self.point_color: str = '#888888'
        self.grid_color: str = '#333333'
        self.axis_color: str = '#666666'
        self.bg_color: str = '#1e1e1e'
        self.tool_color: str = '#FF0000'
        self.highlight_color: str = '#00BFFF'
        self.tool_radius: int = 6
        self.dwell_radius: int = 4

    def set_canvas(self, canvas: tk.Canvas):
        self.canvas = canvas

    def clear(self):
        if self.canvas is None:
            return
        self.canvas.delete('all')
        self._segment_items.clear()
        self._tool_items.clear()
        self._grid_items.clear()

    def redraw(self, segments: List[PathSegment],
               selected_ids: Optional[Set[str]] = None,
               tool_pos: Optional[Point] = None):
        if self.canvas is None:
            return
        self.clear()
        self.draw_grid()
        self.draw_segments(segments, selected_ids)
        if tool_pos is not None:
            self.draw_tool_position(tool_pos)

    def draw_grid(self):
        if self.canvas is None or not self.show_grid:
            return
        w, h = self.canvas.winfo_width(), self.canvas.winfo_height()
        cx = self.coords.canvas_center_x + self.coords.transform.offset_x
        cy = self.coords.canvas_center_y + self.coords.transform.offset_y
        self._grid_items.append(
            self.canvas.create_line(0, cy, w, cy, fill=self.axis_color, width=1))
        self._grid_items.append(
            self.canvas.create_line(cx, 0, cx, h, fill=self.axis_color, width=1))

    def draw_segments(self, segments: List[PathSegment],
                      selected_ids: Optional[Set[str]] = None):
        if self.canvas is None:
            return
        selected_ids = selected_ids or set()
        for i, seg in enumerate(segments):
            if seg.type == 'rapid' and not self.show_rapid:
                continue
            if self.hide_after_position and self.sim_index >= 0 and i > self.sim_index:
                continue
            hl = seg.id in selected_ids
            ids = []
            if seg.type == 'dwell':
                ids.extend(self._draw_dwell(seg, hl))
            elif seg.type in ('arc-cw', 'arc-ccw'):
                ids.extend(self._draw_arc(seg, hl))
            else:
                ids.extend(self._draw_line(seg, hl))
            if self.show_points and seg.type != 'dwell':
                ids.extend(self._draw_segment_points(seg))
            self._segment_items[seg.id] = ids

    def _draw_line(self, seg: PathSegment, highlighted: bool) -> list[int]:
        if self.canvas is None:
            return []
        x1, y1 = self.coords.world_to_canvas(seg.start)
        x2, y2 = self.coords.world_to_canvas(seg.end)
        if highlighted:
            c, w, d = self.highlight_color, self.highlight_width, None
        elif seg.type == 'rapid':
            c, w, d = self.rapid_color, self.rapid_width, _DASH_MAP.get(self.rapid_dash)
        else:
            c, w, d = self.cutting_color, self.cutting_width, _DASH_MAP.get(self.cutting_dash)
        kw = dict(fill=c, width=w, capstyle=tk.ROUND)
        if d is not None:
            kw['dash'] = d
        return [self.canvas.create_line(x1, y1, x2, y2, **kw)]

    def _draw_arc(self, seg: PathSegment, highlighted: bool) -> list[int]:
        if self.canvas is None:
            return []
        if seg.center is None:
            return self._draw_line(seg, highlighted)
        start, end, center = seg.start, seg.end, seg.center
        radius = seg.radius if seg.radius else 0.0
        if radius < 0.0001:
            return []

        sa = math.atan2((start.x - center.x) / 2.0, start.z - center.z)
        ea = math.atan2((end.x - center.x) / 2.0, end.z - center.z)
        if seg.type == 'arc-cw':
            if ea > sa: ea -= 2.0 * math.pi
        else:
            if ea < sa: ea += 2.0 * math.pi

        span = abs(ea - sa)
        if span < 0.0001:
            return []
        steps = max(32, int(span / (math.pi / 180.0)))
        steps = min(steps, 720)

        pts: list[float] = []
        for i in range(steps + 1):
            a = sa + (ea - sa) * i / steps
            rx, rz = radius * math.sin(a), radius * math.cos(a)
            cx, cy = self.coords.world_to_canvas(
                Point(x=center.x + 2.0 * rx, z=center.z + rz))
            pts.extend([cx, cy])

        if len(pts) < 4:
            return []

        if highlighted:
            c, w = self.highlight_color, self.highlight_width
        else:
            c, w = self.arc_color, self.arc_width
        kw = dict(fill=c, width=w, capstyle=tk.ROUND, joinstyle=tk.ROUND)
        d = _DASH_MAP.get(self.arc_dash)
        if d is not None:
            kw['dash'] = d
        return [self.canvas.create_line(*pts, **kw)]

    def _draw_segment_points(self, seg: PathSegment) -> list[int]:
        if self.canvas is None:
            return []
        r = self.point_size / 2.0
        items = []
        for pt in (seg.start, seg.end):
            cx, cy = self.coords.world_to_canvas(pt)
            items.append(self.canvas.create_oval(
                cx - r, cy - r, cx + r, cy + r,
                fill=self.point_color, outline=self.point_color))
        return items

    def _draw_dwell(self, seg: PathSegment, highlighted: bool) -> list[int]:
        if self.canvas is None:
            return []
        cx, cy = self.coords.world_to_canvas(seg.start)
        r = self.dwell_radius
        c = self.highlight_color if highlighted else self.dwell_color
        return [self.canvas.create_oval(cx - r, cy - r, cx + r, cy + r, fill=c, outline=c)]

    def draw_tool_position(self, position: Point):
        if self.canvas is None:
            return
        self._clear_tool()
        cx, cy = self.coords.world_to_canvas(position)
        r = self.tool_radius
        self._tool_items = [
            self.canvas.create_oval(cx - r, cy - r, cx + r, cy + r,
                                     outline=self.tool_color, width=2),
            self.canvas.create_line(cx - r - 4, cy, cx + r + 4, cy,
                                     fill=self.tool_color, width=1),
            self.canvas.create_line(cx, cy - r - 4, cx, cy + r + 4,
                                     fill=self.tool_color, width=1),
        ]

    def _clear_tool(self):
        if self.canvas is None:
            return
        for iid in self._tool_items:
            self.canvas.delete(iid)
        self._tool_items.clear()

    def get_segment_items(self, segment_id: str) -> list[int]:
        return self._segment_items.get(segment_id, [])