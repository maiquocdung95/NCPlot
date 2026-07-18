"""History manager: Undo/Redo stack for segment edits."""

from typing import List, Optional

from src.parser.types import PathSegment, HistoryState


class HistoryManager:
    """Manages undo/redo history for PathSegment edits."""

    MAX_HISTORY = 100

    def __init__(self):
        self._undo_stack: List[HistoryState] = []
        self._redo_stack: List[HistoryState] = []

    def push(self, segments: List[PathSegment], description: str = ''):
        """Save current state to undo stack before making changes."""
        # Deep copy segments
        snapshot = [seg.copy() for seg in segments]
        self._undo_stack.append(HistoryState(
            segments=snapshot,
            description=description,
        ))

        # Limit stack size
        if len(self._undo_stack) > self.MAX_HISTORY:
            self._undo_stack.pop(0)

        # Clear redo stack when a new action is taken
        self._redo_stack.clear()

    def undo(self, current_segments: List[PathSegment]) -> Optional[List[PathSegment]]:
        """Undo the last operation.

        Returns the previous state, or None if nothing to undo.
        """
        if not self._undo_stack:
            return None

        # Save current state to redo stack
        snapshot = [seg.copy() for seg in current_segments]
        self._redo_stack.append(HistoryState(
            segments=snapshot,
            description='',
        ))

        # Pop and return previous state
        state = self._undo_stack.pop()
        return [seg.copy() for seg in state.segments]

    def redo(self, current_segments: List[PathSegment]) -> Optional[List[PathSegment]]:
        """Redo the last undone operation.

        Returns the redone state, or None if nothing to redo.
        """
        if not self._redo_stack:
            return None

        # Save current state to undo stack
        snapshot = [seg.copy() for seg in current_segments]
        self._undo_stack.append(HistoryState(
            segments=snapshot,
            description='',
        ))

        # Pop and return redo state
        state = self._redo_stack.pop()
        return [seg.copy() for seg in state.segments]

    @property
    def can_undo(self) -> bool:
        """Check if undo is available."""
        return len(self._undo_stack) > 0

    @property
    def can_redo(self) -> bool:
        """Check if redo is available."""
        return len(self._redo_stack) > 0

    @property
    def undo_description(self) -> str:
        """Get description of the last undo action."""
        if self._undo_stack:
            return self._undo_stack[-1].description
        return ''

    def clear(self):
        """Clear all history."""
        self._undo_stack.clear()
        self._redo_stack.clear()