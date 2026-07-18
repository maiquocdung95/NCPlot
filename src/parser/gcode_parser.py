"""G-code lexer and parser: converts G-code text into a list of PathSegment.

Supports: G00, G01, G02, G03, G04, G90, G91 (modal)
Coordinates: X, Z, I, K
Parameters: F (feed rate), P (dwell time in seconds)

Note: X values in G-code are DIAMETERS (CNC turning convention).
radius is stored as true geometric radius = distance in (X/2, Z) space.
Endpoint is projected onto the circle if G-code end doesn't lie exactly on it.
"""

import re
import math
from typing import List, Optional

from .types import Point, PathSegment


def parse_gcode(text: str) -> List[PathSegment]:
    """Parse G-code text and return a list of PathSegment objects."""
    segments: List[PathSegment] = []
    lines = text.strip().split('\n')

    current_mode = 'absolute'
    current_position = Point(x=0.0, z=0.0)
    current_feed: Optional[float] = None

    for line_num, raw_line in enumerate(lines):
        line = _strip_comments(raw_line).strip()
        if not line:
            continue

        if re.search(r'\bG90\b', line, re.IGNORECASE):
            current_mode = 'absolute'
        if re.search(r'\bG91\b', line, re.IGNORECASE):
            current_mode = 'incremental'

        segment = _parse_line(line, line_num + 1, current_mode,
                              current_position, current_feed)
        if segment:
            if segment.type != 'dwell':
                current_position = segment.end.copy()
            if segment.feed_rate is not None:
                current_feed = segment.feed_rate
            if segment.type == 'cutting' and segment.feed_rate is None:
                segment.feed_rate = current_feed
            segments.append(segment)

    return segments


def _strip_comments(line: str) -> str:
    line = re.sub(r'\([^)]*\)', '', line)
    line = line.split(';')[0]
    return line


def _parse_line(line: str, line_number: int, mode: str,
                current_pos: Point, current_feed: Optional[float]) -> Optional[PathSegment]:
    line_upper = line.upper()

    g_code = _extract_g_code(line_upper)
    x_val = _extract_value(line_upper, 'X')
    z_val = _extract_value(line_upper, 'Z')
    i_val = _extract_value(line_upper, 'I')
    k_val = _extract_value(line_upper, 'K')
    f_val = _extract_value(line_upper, 'F')
    p_val = _extract_value(line_upper, 'P')

    if g_code is None:
        if x_val is not None or z_val is not None:
            g_code = 1
        else:
            return None

    if g_code == 0:
        return _make_linear_segment('rapid', mode, current_pos, x_val, z_val,
                                    line, line_number, f_val=f_val)
    elif g_code == 1:
        return _make_linear_segment('cutting', mode, current_pos, x_val, z_val,
                                    line, line_number, f_val=f_val)
    elif g_code == 2:
        return _make_arc_segment('arc-cw', mode, current_pos, x_val, z_val,
                                 i_val, k_val, line, line_number, f_val=f_val)
    elif g_code == 3:
        return _make_arc_segment('arc-ccw', mode, current_pos, x_val, z_val,
                                 i_val, k_val, line, line_number, f_val=f_val)
    elif g_code == 4:
        dwell_time = p_val if p_val is not None else 0.0
        return PathSegment(
            type='dwell',
            start=current_pos.copy(),
            end=current_pos.copy(),
            dwell_time=dwell_time,
            raw_line=line,
            line_number=line_number,
        )
    return None


def _make_linear_segment(
    seg_type: str, mode: str, current_pos: Point,
    x_val: Optional[float], z_val: Optional[float],
    raw_line: str, line_number: int,
    f_val: Optional[float] = None,
) -> PathSegment:
    start = current_pos.copy()
    end = _compute_endpoint(mode, current_pos, x_val, z_val)
    return PathSegment(
        type=seg_type, start=start, end=end,
        feed_rate=f_val, raw_line=raw_line, line_number=line_number,
    )


def _make_arc_segment(
    seg_type: str, mode: str, current_pos: Point,
    x_val: Optional[float], z_val: Optional[float],
    i_val: Optional[float], k_val: Optional[float],
    raw_line: str, line_number: int,
    f_val: Optional[float] = None,
) -> PathSegment:
    start = current_pos.copy()
    end = _compute_endpoint(mode, current_pos, x_val, z_val)

    # Center = start + (I, K). I, K are incremental from start.
    # I is in RADIUS units for X (CNC Fanuc convention), K is in linear units for Z.
    # Convert I from radius to diameter: ×2 because X values in this program are diameters.
    center_x = start.x + 2.0 * (i_val if i_val is not None else 0.0)
    center_z = start.z + (k_val if k_val is not None else 0.0)
    center = Point(x=center_x, z=center_z)

    # True geometric radius = distance in (X/2, Z) space
    dx_s = (start.x - center.x) / 2.0
    dz_s = start.z - center.z
    radius = math.sqrt(dx_s * dx_s + dz_s * dz_s)

    if radius < 0.0001:
        radius = 0.0001

    # Project end point onto the circle (end may not lie exactly on circle)
    dx_e = (end.x - center.x) / 2.0
    dz_e = end.z - center.z
    dist_end = math.sqrt(dx_e * dx_e + dz_e * dz_e)
    if dist_end > 0.0001:
        scale = radius / dist_end
        end.x = center.x + 2.0 * dx_e * scale
        end.z = center.z + dz_e * scale

    return PathSegment(
        type=seg_type, start=start, end=end, center=center,
        radius=radius, feed_rate=f_val, raw_line=raw_line, line_number=line_number,
    )


def _compute_endpoint(
    mode: str, current_pos: Point,
    x_val: Optional[float], z_val: Optional[float],
) -> Point:
    if mode == 'incremental':
        return Point(
            x=current_pos.x + (x_val if x_val is not None else 0.0),
            z=current_pos.z + (z_val if z_val is not None else 0.0),
        )
    else:
        return Point(
            x=x_val if x_val is not None else current_pos.x,
            z=z_val if z_val is not None else current_pos.z,
        )


def _extract_g_code(line: str) -> Optional[int]:
    match = re.search(r'\bG(\d{1,2})(\.\d+)?\b', line, re.IGNORECASE)
    if match:
        return int(match.group(1))
    return None


def _extract_value(line: str, letter: str) -> Optional[float]:
    pattern = rf'\b{letter}\s*(-?[\d.]+)'
    match = re.search(pattern, line, re.IGNORECASE)
    if match:
        try:
            return float(match.group(1))
        except ValueError:
            return None
