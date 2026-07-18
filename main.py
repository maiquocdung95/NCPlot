"""NCPlot - G-code CNC Lathe Toolpath Plotter & Editor.

A Python desktop application for reading G-code CNC lathe programs,
plotting the toolpath in 2D, and editing toolpath segments.

Usage:
    python main.py
    python main.py path/to/file.nc
"""

import sys
import os
import tkinter as tk

# Ensure the src directory is importable
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.ui.main_window import NCPlotApp


def main():
    root = tk.Tk()
    app = NCPlotApp(root)

    # If a file path is provided as argument, open it
    if len(sys.argv) > 1 and os.path.isfile(sys.argv[1]):
        filepath = sys.argv[1]
        try:
            with open(filepath, 'r', encoding='utf-8', errors='replace') as f:
                text = f.read()
            from src.parser.gcode_parser import parse_gcode
            app.segments = parse_gcode(text)
            app.current_file = filepath
            app.simulation.set_segments(app.segments)
            app._view_fit()
        except Exception as e:
            print(f'Error loading file: {e}')

    root.mainloop()


if __name__ == '__main__':
    main()