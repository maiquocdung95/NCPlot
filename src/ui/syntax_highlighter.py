"""Syntax highlighter for G-code text."""

import re
import tkinter as tk

# Color scheme (dark theme, similar to VS Code)
COLORS = {
    'g_code':    '#569CD6',  # blue
    'm_code':    '#DCDCAA',  # yellow
    'axis':      '#9CDCFE',  # light blue
    'feed':      '#B5CEA8',  # green
    'spindle':   '#B5CEA8',  # green
    'tool':      '#DCDCAA',  # yellow
    'dwell':     '#CE9178',  # orange
    'number':    '#B5CEA8',  # green
    'comment':   '#6A9955',  # gray-green
    'line_num':  '#858585',  # gray
    'default':   '#D4D4D4',  # light gray
}

# Token regex patterns (order matters: earlier = higher priority)
TOKENS = [
    # Comments - parenthesized
    (r'\(.*?\)', 'comment'),
    # Comments - semicolon to end of line
    (r';.*$', 'comment'),
    # Line numbers (N word)
    (r'\bN\d+\b', 'line_num'),
    # G-code (G00-G99 with optional decimal)
    (r'\bG\d+(\.\d+)?\b', 'g_code'),
    # M-code (M00-M99)
    (r'\bM\d+\b', 'm_code'),
    # Axis words: X, Z, Y, U, W
    (r'\b[XZUW]\s*-?[\d.]+', 'axis'),
    # Arc center: I, K
    (r'\b[IK]\s*-?[\d.]+', 'axis'),
    # Radius word: R
    (r'\bR\s*-?[\d.]+', 'axis'),
    # Feed rate: F
    (r'\bF\s*[\d.]+', 'feed'),
    # Spindle speed: S
    (r'\bS\s*[\d.]+', 'spindle'),
    # Tool number: T
    (r'\bT\s*\d+', 'tool'),
    # Dwell: P
    (r'\bP\s*[\d.]+', 'dwell'),
    # Standalone numbers (not after a letter)
    # (r'\b[\d.]+\b', 'number'),
]

# Compile regexes
_COMPILED = [(re.compile(p, re.IGNORECASE), tag) for p, tag in TOKENS]


def highlight_line(text: str, text_widget: tk.Text, line_num: int):
    """Apply syntax highlighting tags to one line of a tk.Text widget.

    Args:
        text: The line content to highlight.
        text_widget: The tk.Text widget.
        line_num: 1-based line number.
    """
    start = f'{line_num}.0'
    end = f'{line_num}.end'

    # Remove existing tags on this line
    for tag in COLORS:
        text_widget.tag_remove(tag, start, end)

    # Apply tokens
    for pattern, tag_name in _COMPILED:
        for match in pattern.finditer(text):
            col_start = match.start()
            col_end = match.end()
            text_widget.tag_add(tag_name, f'{line_num}.{col_start}', f'{line_num}.{col_end}')


def highlight_all(text_widget: tk.Text):
    """Re-highlight all lines in the text widget."""
    text = text_widget.get('1.0', 'end-1c')
    lines = text.split('\n')
    for i, line in enumerate(lines):
        highlight_line(line, text_widget, i + 1)


def setup_tags(text_widget: tk.Text):
    """Create and configure all syntax highlighting tags."""
    for tag_name, color in COLORS.items():
        text_widget.tag_configure(tag_name, foreground=color)

    # Default text color
    text_widget.configure(foreground=COLORS['default'])