"""Shared types and data classes for NCPlot."""

from dataclasses import dataclass, field
from typing import Optional
from uuid import uuid4


@dataclass
class Point:
    """A point in XZ space (CNC lathe)."""
    x: float = 0.0
    z: float = 0.0

    def copy(self) -> 'Point':
        return Point(x=self.x, z=self.z)


@dataclass
class PathSegment:
    """Represents one G-code motion/action segment."""
    id: str = field(default_factory=lambda: str(uuid4()))
    type: str = 'cutting'  # 'rapid' | 'cutting' | 'arc-cw' | 'arc-ccw' | 'dwell'
    start: Point = field(default_factory=Point)
    end: Point = field(default_factory=Point)
    center: Optional[Point] = None  # arc center (I, K)
    radius: Optional[float] = None
    dwell_time: Optional[float] = None  # G04 dwell in seconds
    feed_rate: Optional[float] = None
    raw_line: str = ''
    line_number: int = 0

    def copy(self) -> 'PathSegment':
        return PathSegment(
            id=self.id,
            type=self.type,
            start=self.start.copy(),
            end=self.end.copy(),
            center=self.center.copy() if self.center else None,
            radius=self.radius,
            dwell_time=self.dwell_time,
            feed_rate=self.feed_rate,
            raw_line=self.raw_line,
            line_number=self.line_number,
        )


@dataclass
class CoordTransform:
    """Coordinate transformation state for the canvas."""
    offset_x: float = 0.0   # pan offset horizontal (pixels)
    offset_y: float = 0.0   # pan offset vertical (pixels)
    scale: float = 1.0       # zoom scale (pixels per mm)
    flip_x: bool = False     # negate X when True
    flip_z: bool = False     # negate Z when True
    diameter_mode: bool = False  # True = X values are diameters (×2 on display)


@dataclass
class HistoryState:
    """Snapshot of segments for undo/redo."""
    segments: list  # list of PathSegment copies
    description: str = ''