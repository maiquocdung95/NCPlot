"""Coordinate system: transforms XZ world coordinates to canvas pixel coordinates.

CNC Lathe convention (XZ plane):
  - Z (horizontal): Left → Negative (-), Right → Positive (+)
  - X (vertical):   Bottom → Negative (-), Top → Positive (+)

Canvas mapping:
  - Canvas origin (0,0) is at top-left.
  - World Z → Canvas X: Z * scale + offset_x + canvas_center_x
  - World X → Canvas Y: -(X * scale) + offset_y + canvas_center_y (inverted: +X goes up)
"""

import math
from typing import Optional

from src.parser.types import Point, CoordTransform


class CoordinateSystem:
    """Handles coordinate transformations between world (XZ) and canvas space."""

    def __init__(self):
        self.transform = CoordTransform()
        self.canvas_center_x: float = 400.0
        self.canvas_center_y: float = 300.0

    def set_canvas_center(self, cx: float, cy: float):
        """Update the canvas center point."""
        self.canvas_center_x = cx
        self.canvas_center_y = cy

    def world_to_canvas(self, point: Point) -> tuple[float, float]:
        """Convert a world XZ point to canvas pixel coordinates.

        Returns (canvas_x, canvas_y).
        """
        t = self.transform
        h_val = point.z  # Z → horizontal axis
        # X in G-code is always diameter → divide by 2 to get radius for canvas
        v_val = point.x / 2.0

        if t.flip_z:
            h_val = -h_val
        if t.flip_x:
            v_val = -v_val

        canvas_x = self.canvas_center_x + (h_val * t.scale) + t.offset_x
        canvas_y = self.canvas_center_y - (v_val * t.scale) + t.offset_y

        return (canvas_x, canvas_y)

    def canvas_to_world(self, canvas_x: float, canvas_y: float) -> Point:
        """Convert canvas pixel coordinates back to world XZ coordinates."""
        t = self.transform

        h_val = (canvas_x - self.canvas_center_x - t.offset_x) / t.scale
        v_val = -(canvas_y - self.canvas_center_y - t.offset_y) / t.scale

        if t.flip_z:
            h_val = -h_val
        if t.flip_x:
            v_val = -v_val

        # Convert back: canvas v_val was X/2, so multiply by 2
        return Point(x=v_val * 2.0, z=h_val)

    def zoom(self, factor: float, center_canvas_x: float = 0, center_canvas_y: float = 0):
        """Zoom by factor around a canvas point."""
        old_scale = self.transform.scale
        new_scale = old_scale * factor
        new_scale = max(0.01, min(100.0, new_scale))

        wx = (center_canvas_x - self.canvas_center_x - self.transform.offset_x) / old_scale
        wy = -(center_canvas_y - self.canvas_center_y - self.transform.offset_y) / old_scale

        self.transform.scale = new_scale
        self.transform.offset_x = center_canvas_x - self.canvas_center_x - wx * new_scale
        self.transform.offset_y = center_canvas_y - self.canvas_center_y + wy * new_scale

    def pan(self, dx: float, dy: float):
        """Pan the view by pixel deltas."""
        self.transform.offset_x += dx
        self.transform.offset_y -= dy

    def set_flip_x(self, flip: bool):
        self.transform.flip_x = flip

    def set_flip_z(self, flip: bool):
        self.transform.flip_z = flip

    def fit_view(self, segments: list, canvas_width: float, canvas_height: float,
                 padding: float = 50.0):
        """Auto-fit the view to show all segments."""
        if not segments:
            return

        min_z = float('inf')
        max_z = float('-inf')
        min_x = float('inf')
        max_x = float('-inf')

        for seg in segments:
            for pt in (seg.start, seg.end):
                min_z = min(min_z, pt.z)
                max_z = max(max_z, pt.z)
                # X is diameter, fit using radius
                min_x = min(min_x, pt.x / 2.0)
                max_x = max(max_x, pt.x / 2.0)

        if min_z == float('inf'):
            return

        world_w = max_z - min_z
        world_h = max_x - min_x

        if world_w < 0.01:
            world_w = 1.0
        if world_h < 0.01:
            world_h = 1.0

        available_w = canvas_width - 2 * padding
        available_h = canvas_height - 2 * padding

        scale_h = available_w / world_w
        scale_v = available_h / world_h
        self.transform.scale = min(scale_h, scale_v)

        center_z = (min_z + max_z) / 2.0
        center_x = (min_x + max_x) / 2.0

        self.canvas_center_x = canvas_width / 2.0
        self.canvas_center_y = canvas_height / 2.0

        self.transform.offset_x = 0.0
        self.transform.offset_y = 0.0