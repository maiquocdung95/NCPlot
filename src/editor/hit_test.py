"""Hit test: detect which segment is under a mouse click on the canvas."""

import math
from typing import List, Optional, Tuple

from src.parser.types import Point, PathSegment


def find_segment_at_canvas_point(
    segments: List[PathSegment],
    canvas_x: float,
    canvas_y: float,
    world_to_canvas_func,
    hit_threshold: float = 10.0,
) -> Optional[str]:
    """Find the segment ID closest to a canvas point.

    Args:
        segments: List of path segments.
        canvas_x, canvas_y: Click position in canvas coordinates.
        world_to_canvas_func: Function to convert world Point → (canvas_x, canvas_y).
        hit_threshold: Max pixel distance to consider a hit.

    Returns:
        The segment ID if found, None otherwise.
    """
    best_id: Optional[str] = None
    best_dist = hit_threshold + 1.0

    for seg in segments:
        dist = _distance_to_segment(seg, canvas_x, canvas_y, world_to_canvas_func)
        if dist < best_dist:
            best_dist = dist
            best_id = seg.id

    return best_id if best_dist <= hit_threshold else None


def _distance_to_segment(
    seg: PathSegment,
    px: float,
    py: float,
    world_to_canvas_func,
) -> float:
    """Calculate the minimum distance from a canvas point to a segment."""
    if seg.type == 'dwell':
        # Point distance
        cx, cy = world_to_canvas_func(seg.start)
        return math.hypot(px - cx, py - cy)

    elif seg.type in ('arc-cw', 'arc-ccw'):
        return _distance_to_arc(seg, px, py, world_to_canvas_func)

    else:
        # Linear segment
        x1, y1 = world_to_canvas_func(seg.start)
        x2, y2 = world_to_canvas_func(seg.end)
        return _point_to_line_dist(px, py, x1, y1, x2, y2)


def _point_to_line_dist(
    px: float, py: float,
    x1: float, y1: float,
    x2: float, y2: float,
) -> float:
    """Calculate distance from point (px, py) to line segment (x1,y1)-(x2,y2)."""
    dx = x2 - x1
    dy = y2 - y1

    if dx == 0 and dy == 0:
        return math.hypot(px - x1, py - y1)

    # Project point onto line, clamp to segment
    t = max(0.0, min(1.0, ((px - x1) * dx + (py - y1) * dy) / (dx * dx + dy * dy)))
    proj_x = x1 + t * dx
    proj_y = y1 + t * dy

    return math.hypot(px - proj_x, py - proj_y)


def _distance_to_arc(
    seg: PathSegment,
    px: float,
    py: float,
    world_to_canvas_func,
) -> float:
    """Calculate distance from a canvas point to an arc segment.

    Approximates by checking distance to the arc at multiple sample points.
    """
    if seg.center is None:
        x1, y1 = world_to_canvas_func(seg.start)
        x2, y2 = world_to_canvas_func(seg.end)
        return _point_to_line_dist(px, py, x1, y1, x2, y2)

    cx, cy = world_to_canvas_func(seg.center)
    sx, sy = world_to_canvas_func(seg.start)
    ex, ey = world_to_canvas_func(seg.end)

    # Radius in canvas space
    r = math.hypot(sx - cx, sy - cy)
    if r < 0.5:
        return math.hypot(px - sx, py - sy)

    # Angles
    start_angle = math.atan2(-(sy - cy), sx - cx)
    end_angle = math.atan2(-(ey - cy), ex - cx)

    # Distance from point to circle center
    dist_to_center = math.hypot(px - cx, py - cy)

    # Approximate: sample points along the arc
    num_samples = 20
    min_dist = float('inf')

    for i in range(num_samples + 1):
        t = i / num_samples
        if seg.type == 'arc-ccw':
            angle = _lerp_angle(start_angle, end_angle, t, ccw=True)
        else:
            angle = _lerp_angle(start_angle, end_angle, t, ccw=False)

        ax = cx + r * math.cos(angle)
        ay = cy - r * math.sin(angle)
        d = math.hypot(px - ax, py - ay)
        min_dist = min(min_dist, d)

    return min_dist


def _lerp_angle(a: float, b: float, t: float, ccw: bool) -> float:
    """Linearly interpolate between two angles (radians)."""
    if ccw:
        if b < a:
            b += 2 * math.pi
    else:
        if b > a:
            b -= 2 * math.pi
    return a + (b - a) * t