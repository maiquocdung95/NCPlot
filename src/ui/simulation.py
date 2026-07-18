"""Simulation engine: play, pause, step through toolpath segments."""

import time
from typing import List, Optional, Callable

from src.parser.types import Point, PathSegment


class SimulationEngine:
    """Controls simulation playback of G-code toolpath.

    Moves a virtual tool through segments one by one, with speed control.
    """

    def __init__(self):
        self._segments: List[PathSegment] = []
        self._current_index: int = 0
        self._is_playing: bool = False
        self._speed: float = 1.0  # 0.1x to 10x

        # Timing
        self._last_step_time: float = 0.0
        self._step_interval: float = 0.05  # 50ms base interval at speed 1.0

        # Callbacks
        self.on_segment_changed: Optional[Callable[[PathSegment], None]] = None
        self.on_position_changed: Optional[Callable[[Point], None]] = None
        self.on_finished: Optional[Callable[[], None]] = None
        self.on_index_changed: Optional[Callable[[int, int], None]] = None  # current, total

    def set_segments(self, segments: List[PathSegment]):
        """Load segments for simulation."""
        self._segments = segments
        self._current_index = 0
        self._is_playing = False

    @property
    def current_segment(self) -> Optional[PathSegment]:
        """Get the current segment."""
        if 0 <= self._current_index < len(self._segments):
            return self._segments[self._current_index]
        return None

    @property
    def current_position(self) -> Point:
        """Get the tool's current world position."""
        seg = self.current_segment
        if seg:
            return seg.start.copy()
        return Point(x=0.0, z=0.0)

    @property
    def current_tool_position(self) -> Point:
        """Get the tool position at the current segment's end point."""
        seg = self.current_segment
        if seg:
            return seg.end.copy()
        return Point(x=0.0, z=0.0)

    @property
    def current_index(self) -> int:
        return self._current_index

    @property
    def total_segments(self) -> int:
        return len(self._segments)

    @property
    def is_playing(self) -> bool:
        return self._is_playing

    @property
    def speed(self) -> float:
        return self._speed

    @speed.setter
    def speed(self, value: float):
        """Set simulation speed (0.1 to 10.0)."""
        self._speed = max(0.1, min(10.0, value))

    def play(self):
        """Start continuous playback."""
        self._is_playing = True
        self._last_step_time = time.time()

    def pause(self):
        """Pause playback."""
        self._is_playing = False

    def stop(self):
        """Stop playback and reset to beginning."""
        self._is_playing = False
        self._current_index = 0
        if self.on_index_changed:
            self.on_index_changed(self._current_index, len(self._segments))

    def step_forward(self):
        """Advance one segment forward."""
        if self._current_index < len(self._segments) - 1:
            self._current_index += 1
            self._notify_changed()

    def step_backward(self):
        """Move one segment backward."""
        if self._current_index > 0:
            self._current_index -= 1
            self._notify_changed()

    def go_to(self, index: int):
        """Jump to a specific segment index."""
        if 0 <= index < len(self._segments):
            self._current_index = index
            self._notify_changed()

    def go_to_start(self):
        """Jump to the first segment."""
        self.go_to(0)

    def go_to_end(self):
        """Jump to the last segment."""
        self.go_to(len(self._segments) - 1)

    def update(self, current_time: Optional[float] = None):
        """Update simulation state - call periodically (e.g., from tkinter.after).

        Advances automatically if playing.
        """
        if not self._is_playing:
            return

        if current_time is None:
            current_time = time.time()

        # Calculate steps to advance based on elapsed time and speed
        elapsed = current_time - self._last_step_time
        effective_interval = self._step_interval / self._speed

        while elapsed >= effective_interval and self._is_playing:
            elapsed -= effective_interval

            if self._current_index < len(self._segments) - 1:
                self._current_index += 1
                self._notify_changed()
                self._last_step_time = current_time - elapsed
            else:
                # Reached the end
                self._is_playing = False
                if self.on_finished:
                    self.on_finished()
                break

    def _notify_changed(self):
        """Notify all callbacks about state changes."""
        seg = self.current_segment
        if seg:
            if self.on_segment_changed:
                self.on_segment_changed(seg)
            if self.on_position_changed:
                self.on_position_changed(seg.end)

        if self.on_index_changed:
            self.on_index_changed(self._current_index, len(self._segments))