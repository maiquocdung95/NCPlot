"""G-code generator: converts a list of PathSegment back to G-code text.

Only outputs XZ plane coordinates (CNC lathe convention).
"""

from typing import List

from .types import PathSegment


def generate_gcode(segments: List[PathSegment]) -> str:
    """Convert a list of PathSegment objects into G-code text."""
    lines: List[str] = []
    last_feed: float | None = None

    for seg in segments:
        g_word = _segment_to_g_word(seg.type)
        coords = _format_coordinates(seg)
        feed_word = ''
        dwell_word = ''

        if seg.type in ('cutting', 'arc-cw', 'arc-ccw'):
            if seg.feed_rate is not None and seg.feed_rate != last_feed:
                feed_word = f' F{_fmt_num(seg.feed_rate)}'
                last_feed = seg.feed_rate

        if seg.type == 'dwell':
            dwell_time = seg.dwell_time if seg.dwell_time else 0.0
            dwell_word = f' P{_fmt_num(dwell_time)}'

        if seg.type in ('arc-cw', 'arc-ccw') and seg.center:
            i_val = seg.center.x - seg.start.x
            k_val = seg.center.z - seg.start.z
            coords = f'{coords} I{_fmt_num(i_val)} K{_fmt_num(k_val)}'

        line = f'{g_word}{coords}{dwell_word}{feed_word}'
        lines.append(line)

    return '\n'.join(lines) + '\n'


def _segment_to_g_word(seg_type: str) -> str:
    mapping = {
        'rapid': 'G00',
        'cutting': 'G01',
        'arc-cw': 'G02',
        'arc-ccw': 'G03',
        'dwell': 'G04',
    }
    return mapping.get(seg_type, 'G01')


def _format_coordinates(seg: PathSegment) -> str:
    if seg.type == 'dwell':
        return ''
    return f' X{_fmt_num(seg.end.x)} Z{_fmt_num(seg.end.z)}'


def _fmt_num(value: float) -> str:
    if value == 0.0:
        return '0.0'
    formatted = f'{value:.4f}'.rstrip('0')
    if formatted.endswith('.'):
        formatted += '0'
    return formatted