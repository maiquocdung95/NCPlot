"""G-code editor widget with syntax highlighting and line numbers."""

import re
import tkinter as tk
from tkinter import ttk, simpledialog

from src.ui.syntax_highlighter import setup_tags, highlight_line, highlight_all


class GCodeEditor(ttk.Frame):
    """A G-code text editor with line numbers and syntax highlighting."""

    def __init__(self, parent, **kwargs):
        super().__init__(parent, **kwargs)
        self._build()
        self._highlight_job_id: str | None = None
        self._search_term: str = ''
        self._search_pos: str = '1.0'
        self._current_highlight_line: int = -1
        # Callback for when user clicks a line
        self.on_line_clicked = None  # callable(line_number: int)

    def _build(self):
        """Build the editor UI."""
        # Container for line numbers + text
        editor_frame = ttk.Frame(self)
        editor_frame.pack(fill=tk.BOTH, expand=True)

        # Line number gutter
        self._line_numbers = tk.Text(
            editor_frame, width=5, padx=4, pady=0,
            bg='#252526', fg='#858585',
            bd=0, highlightthickness=0,
            state='disabled', cursor='arrow',
            font=('Consolas', 11),
        )
        self._line_numbers.pack(side=tk.LEFT, fill=tk.Y)

        # Scrollbar
        scrollbar = ttk.Scrollbar(editor_frame, orient=tk.VERTICAL)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # Main text editor
        self._text = tk.Text(
            editor_frame,
            bg='#1e1e1e', fg='#D4D4D4',
            insertbackground='#ffffff',
            selectbackground='#264f78',
            bd=0, highlightthickness=0,
            undo=True, autoseparators=True, maxundo=-1,
            font=('Consolas', 11),
            tabs=('0.5c',),
            yscrollcommand=self._on_scroll,
        )
        self._text.pack(fill=tk.BOTH, expand=True)

        scrollbar.config(command=self._on_text_scroll)

        # Setup syntax highlighting tags
        setup_tags(self._text)

        # Bind events
        self._text.bind('<KeyRelease>', self._on_key_release)
        self._text.bind('<Control-f>', self._on_find)
        self._text.bind('<F3>', self._on_find_next)
        self._text.bind('<Control-h>', self._on_replace)
        self._text.bind('<Control-a>', self._on_select_all)
        self._text.bind('<MouseWheel>', self._on_text_scroll_event)

        # Initial line numbers
        self._update_line_numbers()

    # ─── Public API ──────────────────────────────────────────────

    def get_text(self) -> str:
        """Get the full text content."""
        return self._text.get('1.0', 'end-1c')

    def set_text(self, content: str):
        """Replace all text content."""
        self._text.delete('1.0', 'end')
        self._text.insert('1.0', content)
        self._update_line_numbers()
        highlight_all(self._text)

    def set_file_path(self, path: str):
        """Associate with a file (for display purposes)."""
        self._file_path = path

    @property
    def text_widget(self) -> tk.Text:
        """Access the underlying tk.Text widget."""
        return self._text

    # ─── Line Numbers ────────────────────────────────────────────

    def _update_line_numbers(self):
        """Refresh the line number gutter."""
        lines = self._text.get('1.0', 'end-1c').split('\n')
        line_count = max(1, len(lines))
        content = '\n'.join(str(i) for i in range(1, line_count + 1))

        self._line_numbers.config(state='normal')
        self._line_numbers.delete('1.0', 'end')
        self._line_numbers.insert('1.0', content)
        self._line_numbers.config(state='disabled')

    def _on_scroll(self, *args):
        """Sync line numbers scroll with text widget."""
        self._line_numbers.yview_moveto(args[0])

    def _on_text_scroll(self, *args):
        """Handle scrollbar movement."""
        self._text.yview(*args)

    def _on_text_scroll_event(self, event):
        """Sync line numbers on mouse wheel."""
        self._update_line_numbers()

    # ─── Syntax Highlighting ─────────────────────────────────────

    def _on_key_release(self, event):
        """Re-highlight on key press (debounced)."""
        # Update line numbers
        self._update_line_numbers()

        # Debounce highlighting
        if self._highlight_job_id:
            self.after_cancel(self._highlight_job_id)

        # Only highlight the changed line for performance
        if event.keysym in ('Return', 'BackSpace', 'Delete'):
            self._highlight_job_id = self.after(50, self._full_rehighlight)
        else:
            cursor_line = int(self._text.index('insert').split('.')[0])
            line_text = self._text.get(f'{cursor_line}.0', f'{cursor_line}.end')
            highlight_line(line_text, self._text, cursor_line)

    def _full_rehighlight(self):
        """Re-highlight all text."""
        highlight_all(self._text)

    # ─── Search & Replace ────────────────────────────────────────

    def _on_find(self, event=None):
        """Open find dialog."""
        term = simpledialog.askstring('Find', 'Search for:', parent=self)
        if term:
            self._search_term = term
            self._search_pos = '1.0'
            self._find_next()

    def _on_find_next(self, event=None):
        """Find next occurrence."""
        if not self._search_term:
            self._on_find()
            return
        self._find_next()

    def _find_next(self):
        """Search forward from current position."""
        pos = self._text.search(
            self._search_term, self._search_pos, stopindex='end',
            nocase=True)
        if pos:
            line, col = pos.split('.')
            end_pos = f'{line}.{int(col) + len(self._search_term)}'
            self._text.tag_remove('sel', '1.0', 'end')
            self._text.tag_add('sel', pos, end_pos)
            self._text.mark_set('insert', end_pos)
            self._text.see(pos)
            self._search_pos = end_pos
        else:
            # Wrap around
            self._search_pos = '1.0'
            self._find_next()

    def _on_replace(self, event=None):
        """Find and replace."""
        find_term = simpledialog.askstring('Replace', 'Find what:', parent=self)
        if not find_term:
            return
        replace_term = simpledialog.askstring('Replace', 'Replace with:', parent=self)
        if replace_term is None:
            return

        content = self._text.get('1.0', 'end-1c')
        new_content = content.replace(find_term, replace_term)
        self.set_text(new_content)

    def _on_select_all(self, event=None):
        """Select all text."""
        self._text.tag_add('sel', '1.0', 'end')
        self._text.mark_set('insert', 'end')
        return 'break'

    # ─── Line Jump (for Editor ↔ Simulation sync) ────────────────

    def jump_to_line(self, line_number: int):
        """Move cursor to a specific line and highlight it.

        Args:
            line_number: 1-based line number to jump to.
        """
        # Clear previous highlight
        if self._current_highlight_line > 0:
            self._text.tag_remove('sim_active', f'{self._current_highlight_line}.0',
                                  f'{self._current_highlight_line}.end')

        # Setup highlight tag if not exists
        try:
            self._text.tag_configure('sim_active', background='#3a3a00')
        except tk.TclError:
            pass  # Tag already exists

        # Ensure line exists
        total_lines = int(self._text.index('end-1c').split('.')[0])
        line_number = max(1, min(line_number, total_lines))

        # Highlight the line
        self._text.tag_add('sim_active', f'{line_number}.0', f'{line_number}.end')
        self._current_highlight_line = line_number

        # Move cursor and scroll to the line
        self._text.mark_set('insert', f'{line_number}.0')
        self._text.see(f'{line_number}.0')

    def _on_text_click(self, event):
        """Handle mouse click in text widget → notify line number."""
        line_number = int(self._text.index(f'@{event.x},{event.y}').split('.')[0])
        if self.on_line_clicked:
            self.on_line_clicked(line_number)
