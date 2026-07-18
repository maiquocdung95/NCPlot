"""Path editor: edit operations on PathSegments (delete, split, extend, convert)."""

from typing import List, Optional

from src.parser.types import Point, PathSegment


class PathEditor:
    """Provides edit operations on a list of PathSegments."""

    def __init__(self):
        pass

    @staticmethod
    def delete_segments(segments: List[PathSegment],
                        ids_to_delete: List[str]) -> List[PathSegment]:
        """Remove segments by their IDs.

        Returns a new list without the deleted segments.
        """
        delete_set = set(ids_to_delete)
        return [seg for seg in segments if seg.id not in delete_set]

    @staticmethod
    def split_segment(segments: List[PathSegment],
                      segment_id: str,
                      split_point: Point) -> Optional[List[PathSegment]]:
        """Split a segment at the given world point into two segments.

        Only works on linear segments (rapid/cutting).

        Returns a new list with the split applied, or None if not possible.
        """
        idx = _find_index(segments, segment_id)
        if idx is None:
            return None

        seg = segments[idx]
        if seg.type not in ('rapid', 'cutting'):
            return None  # Can only split linear segments

        # Create first segment: start → split point
        seg1 = PathSegment(
            type=seg.type,
            start=seg.start.copy(),
            end=split_point.copy(),
            feed_rate=seg.feed_rate,
            raw_line=seg.raw_line,
            line_number=seg.line_number,
        )

        # Create second segment: split point → end
        seg2 = PathSegment(
            type=seg.type,
            start=split_point.copy(),
            end=seg.end.copy(),
            feed_rate=seg.feed_rate,
            raw_line=seg.raw_line,
            line_number=seg.line_number,
        )

        new_segments = list(segments)
        new_segments[idx:idx + 1] = [seg1, seg2]
        return new_segments

    @staticmethod
    def extend_segment(segments: List[PathSegment],
                       segment_id: str,
                       new_end: Point) -> Optional[List[PathSegment]]:
        """Extend a segment's endpoint to a new position.

        Only works on linear segments (rapid/cutting).

        Returns a new list with the modified segment.
        """
        idx = _find_index(segments, segment_id)
        if idx is None:
            return None

        seg = segments[idx]
        if seg.type not in ('rapid', 'cutting'):
            return None

        new_seg = seg.copy()
        new_seg.end = new_end.copy()

        # Recalculate radius if arc
        if seg.type in ('arc-cw', 'arc-ccw') and seg.center:
            dx = new_end.x - seg.center.x
            dz = new_end.z - seg.center.z
            new_seg.radius = (dx * dx + dz * dz) ** 0.5

        new_segments = list(segments)
        new_segments[idx] = new_seg
        return new_segments

    @staticmethod
    def convert_type(segments: List[PathSegment],
                     segment_ids: List[str]) -> Optional[List[PathSegment]]:
        """Convert segment type: G00 (rapid) ↔ G01 (cutting).

        Returns a new list with converted segments.
        """
        new_segments = list(segments)
        changed = False

        for seg_id in segment_ids:
            idx = _find_index(new_segments, seg_id)
            if idx is None:
                continue

            seg = new_segments[idx]
            if seg.type == 'rapid':
                new_segments[idx] = _copy_with_type(seg, 'cutting')
                changed = True
            elif seg.type == 'cutting':
                new_segments[idx] = _copy_with_type(seg, 'rapid')
                changed = True

        return new_segments if changed else None

    @staticmethod
    def modify_endpoint(segments: List[PathSegment],
                        segment_id: str,
                        new_end: Point) -> Optional[List[PathSegment]]:
        """Modify the endpoint coordinates of a segment.

        Works on all segment types. For dwell, does nothing.
        """
        idx = _find_index(segments, segment_id)
        if idx is None:
            return None

        seg = segments[idx]
        if seg.type == 'dwell':
            return None

        new_seg = seg.copy()
        new_seg.end = new_end.copy()

        new_segments = list(segments)
        new_segments[idx] = new_seg
        return new_segments


def _find_index(segments: List[PathSegment], segment_id: str) -> Optional[int]:
    """Find the index of a segment by ID."""
    for i, seg in enumerate(segments):
        if seg.id == segment_id:
            return i
    return None


def _copy_with_type(seg: PathSegment, new_type: str) -> PathSegment:
    """Create a copy of a segment with a different type."""
    new_seg = seg.copy()
    new_seg.type = new_type
    return new_seg