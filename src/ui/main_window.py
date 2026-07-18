"""Main application window for NCPlot using Tkinter."""

import json
import os
import math
import tkinter as tk
from tkinter import ttk, filedialog, messagebox, Menu
from typing import List, Optional, Set

from src.parser.types import Point, PathSegment
from src.parser.gcode_parser import parse_gcode
from src.parser.gcode_generator import generate_gcode
from src.renderer.coordinate_system import CoordinateSystem
from src.renderer.canvas_renderer import CanvasRenderer
from src.editor.hit_test import find_segment_at_canvas_point
from src.editor.path_editor import PathEditor
from src.editor.history_manager import HistoryManager
from src.ui.simulation import SimulationEngine
from src.ui.gcode_editor import GCodeEditor

_CONFIG_PATH = os.path.normpath(
    os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'ncplot_config.json')
)


class NCPlotApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title('NCPlot - G-code CNC Lathe Toolpath Editor')
        self.root.configure(bg='#1e1e1e')
        self.segments: List[PathSegment] = []
        self.selected_ids: Set[str] = set()
        self.current_file: Optional[str] = None
        self.mode: str = 'view'
        self._pan_start: Optional[tuple] = None
        self._sync_job_id: str | None = None
        self.coords = CoordinateSystem()
        self.renderer = CanvasRenderer(self.coords)
        self.editor = PathEditor()
        self.history = HistoryManager()
        self.simulation = SimulationEngine()

        self._build_menu()
        self._build_toolbar()
        self._build_main_area()
        self._build_statusbar()
        self._build_context_menu()
        self._bind_events()
        self._setup_simulation()
        self._bind_keyboard()
        self._simulation_tick()

        self._load_config()
        self.root.state('zoomed')
        self.root.after(100, self._restore_sash)
        self.root.protocol('WM_DELETE_WINDOW', self._on_exit)

    # ─── Config ──────────────────────────────────────────────────

    def _get_config_dict(self) -> dict:
        cfg = {
            'geometry': self.root.geometry(),
            'diameter_mode': self._diameter_mode_var.get(),
            'flip_x': self._flip_x_var.get(),
            'flip_z': self._flip_z_var.get(),
            'show_grid': self._bp_grid_var.get(),
            'show_rapid': self._bp_rapid_var.get(),
            'show_points': self._bp_points_var.get(),
            'hide_after': self._bp_hide_after_var.get(),
            'rapid_color': self.renderer.rapid_color,
            'rapid_width': self.renderer.rapid_width,
            'rapid_dash': self.renderer.rapid_dash,
            'cutting_color': self.renderer.cutting_color,
            'cutting_width': self.renderer.cutting_width,
            'cutting_dash': self.renderer.cutting_dash,
            'arc_color': self.renderer.arc_color,
            'arc_width': self.renderer.arc_width,
            'arc_dash': self.renderer.arc_dash,
            'point_color': self.renderer.point_color,
            'point_size': self.renderer.point_size,
        }
        try:
            w = self._paned.winfo_width()
            if w > 10:
                cfg['sash_editor'] = self._paned.sash_coord(0)[0] / w
            w2 = self._canvas_paned.winfo_width()
            if w2 > 10:
                cfg['sash_sidebar'] = self._canvas_paned.sash_coord(0)[0] / w2
        except Exception:
            pass
        return cfg

    def _load_config(self):
        self._config = {}
        try:
            if os.path.exists(_CONFIG_PATH):
                with open(_CONFIG_PATH, 'r', encoding='utf-8') as f:
                    self._config = json.load(f)
        except Exception:
            self._config = {}

        cfg = self._config
        for p in ['rapid', 'cutting', 'arc', 'point']:
            for a in ['color', 'width', 'dash', 'size']:
                key = f'{p}_{"size" if p == "point" and a == "size" else a}'
                if key in cfg and hasattr(self.renderer, key):
                    setattr(self.renderer, key, cfg[key])
        for p in ['rapid', 'cutting', 'arc']:
            for attr, suffix in [('width', '_width'), ('dash', '_dash')]:
                var = getattr(self, f'_var_{p}{suffix}', None)
                if var is not None:
                    var.set(getattr(self.renderer, f'{p}{suffix}'))
        pv = getattr(self, '_var_point_size', None)
        if pv is not None:
            pv.set(self.renderer.point_size)
        for attr, var in [('show_grid', self._bp_grid_var),
                          ('show_rapid', self._bp_rapid_var),
                          ('show_points', self._bp_points_var),
                          ('hide_after', self._bp_hide_after_var)]:
            if attr in cfg:
                var.set(cfg[attr])
        if 'diameter_mode' in cfg:
            dm = cfg['diameter_mode']
            self._diameter_mode_var.set(dm)
            self._diarad_var.set('diameter' if dm else 'radius')
            self.coords.transform.diameter_mode = dm
        if 'flip_x' in cfg:
            self._flip_x_var.set(cfg['flip_x'])
            self.coords.transform.flip_x = cfg['flip_x']
        if 'flip_z' in cfg:
            self._flip_z_var.set(cfg['flip_z'])
            self.coords.transform.flip_z = cfg['flip_z']

    def _restore_sash(self):
        cfg = self._config
        try:
            if 'sash_editor' in cfg:
                w = self._paned.winfo_width()
                if w > 10:
                    self._paned.sash_place(0, int(cfg['sash_editor'] * w), 0)
            if 'sash_sidebar' in cfg:
                w2 = self._canvas_paned.winfo_width()
                if w2 > 10:
                    self._canvas_paned.sash_place(0, int(cfg['sash_sidebar'] * w2), 0)
        except Exception:
            pass

    def _save_config(self):
        try:
            with open(_CONFIG_PATH, 'w', encoding='utf-8') as f:
                json.dump(self._get_config_dict(), f, indent=2)
        except Exception:
            pass

    def _on_exit(self):
        self._save_config()
        self.root.destroy()

    # ─── UI Construction ─────────────────────────────────────────

    def _build_menu(self):
        menubar = Menu(self.root, bg='#2d2d2d', fg='#cccccc',
                       activebackground='#3e3e3e', activeforeground='#ffffff')
        self.root.config(menu=menubar)
        fm = Menu(menubar, tearoff=0, bg='#2d2d2d', fg='#cccccc')
        fm.add_command(label='Open...', command=self._file_open, accelerator='Ctrl+O')
        fm.add_command(label='Save', command=self._file_save, accelerator='Ctrl+S')
        fm.add_command(label='Save As...', command=self._file_save_as)
        fm.add_separator()
        fm.add_command(label='Exit', command=self._on_exit, accelerator='Alt+F4')
        menubar.add_cascade(label='File', menu=fm)
        em = Menu(menubar, tearoff=0, bg='#2d2d2d', fg='#cccccc')
        em.add_command(label='Undo', command=self._edit_undo, accelerator='Ctrl+Z')
        em.add_command(label='Redo', command=self._edit_redo, accelerator='Ctrl+Y')
        em.add_separator()
        em.add_command(label='Delete Selected', command=self._edit_delete, accelerator='Del')
        em.add_command(label='Select All', command=self._edit_select_all, accelerator='Ctrl+A')
        em.add_separator()
        em.add_command(label='Convert to Rapid (G00)', command=self._convert_to_rapid)
        em.add_command(label='Convert to Cutting (G01)', command=self._convert_to_cutting)
        menubar.add_cascade(label='Edit', menu=em)
        vm = Menu(menubar, tearoff=0, bg='#2d2d2d', fg='#cccccc')
        vm.add_command(label='Fit View', command=self._view_fit, accelerator='F')
        vm.add_separator()
        vm.add_command(label='Flip X', command=self._toggle_flip_x)
        vm.add_command(label='Flip Z', command=self._toggle_flip_z)
        menubar.add_cascade(label='View', menu=vm)
        mm = Menu(menubar, tearoff=0, bg='#2d2d2d', fg='#cccccc')
        self._diameter_mode_var = tk.BooleanVar(value=True)
        mm.add_checkbutton(label='Diameter Mode (X = diameter)', variable=self._diameter_mode_var,
                           command=self._toggle_diameter_mode)
        menubar.add_cascade(label='Machine', menu=mm)
        sm = Menu(menubar, tearoff=0, bg='#2d2d2d', fg='#cccccc')
        sm.add_command(label='Play / Pause', command=self._sim_play_pause, accelerator='Space')
        sm.add_command(label='Stop', command=self._sim_stop)
        sm.add_command(label='Step Forward', command=self._sim_step_forward, accelerator='Right')
        sm.add_command(label='Step Backward', command=self._sim_step_backward, accelerator='Left')
        menubar.add_cascade(label='Simulation', menu=sm)

    def _build_toolbar(self):
        tb = ttk.Frame(self.root, padding=5)
        tb.pack(side=tk.TOP, fill=tk.X)

        # Plot button (always green, just parse & draw)
        self._btn_plot = tk.Button(tb, text='Plot', bg='#00aa00', fg='#ffffff',
                                   font=('Segoe UI', 9, 'bold'), width=6, height=1,
                                   borderwidth=1, relief=tk.GROOVE,
                                   command=self._plot_now)
        self._btn_plot.pack(side=tk.LEFT, padx=(0, 5))
        ttk.Separator(tb, orient=tk.VERTICAL).pack(side=tk.LEFT, fill=tk.Y, padx=(0, 10))

        self._flip_x_var = tk.BooleanVar(value=False)
        self._flip_z_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(tb, text='Flip X', variable=self._flip_x_var,
                        command=self._update_flip).pack(side=tk.LEFT, padx=2)
        ttk.Checkbutton(tb, text='Flip Z', variable=self._flip_z_var,
                        command=self._update_flip).pack(side=tk.LEFT, padx=2)
        ttk.Separator(tb, orient=tk.VERTICAL).pack(side=tk.LEFT, fill=tk.Y, padx=10)
        self._diarad_var = tk.StringVar(value='diameter')
        ttk.Radiobutton(tb, text='Dia', variable=self._diarad_var, value='diameter',
                        command=self._toggle_diameter_mode).pack(side=tk.LEFT, padx=2)
        ttk.Radiobutton(tb, text='Rad', variable=self._diarad_var, value='radius',
                        command=self._toggle_diameter_mode).pack(side=tk.LEFT, padx=2)
        ttk.Separator(tb, orient=tk.VERTICAL).pack(side=tk.LEFT, fill=tk.Y, padx=10)
        self._mode_var = tk.StringVar(value='view')
        ttk.Radiobutton(tb, text='View', variable=self._mode_var, value='view',
                        command=self._update_mode).pack(side=tk.LEFT, padx=2)
        ttk.Radiobutton(tb, text='Select', variable=self._mode_var, value='select',
                        command=self._update_mode).pack(side=tk.LEFT, padx=2)
        ttk.Separator(tb, orient=tk.VERTICAL).pack(side=tk.LEFT, fill=tk.Y, padx=10)
        self._btn_play = ttk.Button(tb, text='\u25B6', width=3, command=self._sim_play_pause)
        self._btn_play.pack(side=tk.LEFT, padx=1)
        ttk.Button(tb, text='\u23EE', width=3, command=self._sim_step_backward).pack(side=tk.LEFT, padx=1)
        ttk.Button(tb, text='\u23ED', width=3, command=self._sim_step_forward).pack(side=tk.LEFT, padx=1)
        ttk.Button(tb, text='\u23F9', width=3, command=self._sim_stop).pack(side=tk.LEFT, padx=1)
        ttk.Separator(tb, orient=tk.VERTICAL).pack(side=tk.LEFT, fill=tk.Y, padx=10)
        ttk.Label(tb, text='Speed:').pack(side=tk.LEFT, padx=2)
        self._speed_var = tk.DoubleVar(value=1.0)
        ttk.Scale(tb, variable=self._speed_var, from_=0.1, to=10.0, orient=tk.HORIZONTAL,
                  length=120, command=lambda v: self._update_speed(float(v))).pack(side=tk.LEFT, padx=2)
        self._speed_label = ttk.Label(tb, text='1.0x', width=5)
        self._speed_label.pack(side=tk.LEFT, padx=2)
        ttk.Separator(tb, orient=tk.VERTICAL).pack(side=tk.LEFT, fill=tk.Y, padx=10)
        ttk.Button(tb, text='Log', command=self._print_debug_log).pack(side=tk.LEFT, padx=5)
        ttk.Button(tb, text='Fit View', command=self._view_fit).pack(side=tk.LEFT, padx=5)

    def _plot_now(self):
        """Parse G-code from editor and draw toolpath (no toggle)."""
        text = self._gcode_editor.get_text()
        if not text.strip():
            return
        try:
            self.segments = parse_gcode(text)
            self.selected_ids.clear()
            self.simulation.set_segments(self.segments)
            self.renderer.sim_index = -1
            self._update_status()
            self._redraw()
            self._view_fit()
        except Exception as e:
            messagebox.showerror('Plot Error', f'Cannot parse G-code:\n{e}')

    def _build_main_area(self):
        self._paned = tk.PanedWindow(self.root, orient=tk.HORIZONTAL, bg='#3c3c3c',
                                     sashwidth=4, sashrelief=tk.RAISED)
        self._paned.pack(side=tk.TOP, fill=tk.BOTH, expand=True)
        ec = ttk.Frame(self._paned, padding=0)
        self._gcode_editor = GCodeEditor(ec)
        self._gcode_editor.pack(fill=tk.BOTH, expand=True)
        self._paned.add(ec, minsize=200, width=400)
        self._gcode_editor.text_widget.bind('<KeyRelease>', lambda e: self._on_editor_changed(e))
        self._gcode_editor.text_widget.bind('<ButtonRelease-1>', self._on_editor_line_clicked)
        self._gcode_editor.on_line_clicked = self._on_editor_line_clicked
        rf = ttk.Frame(self._paned, padding=0)
        self._paned.add(rf, minsize=300, width=800)
        self._build_dro(rf)
        self._canvas_paned = tk.PanedWindow(rf, orient=tk.HORIZONTAL, bg='#3c3c3c',
                                            sashwidth=3, sashrelief=tk.RAISED)
        self._canvas_paned.pack(fill=tk.BOTH, expand=True)
        cc = ttk.Frame(self._canvas_paned, padding=0)
        self.canvas = tk.Canvas(cc, bg='#1e1e1e', highlightthickness=0, cursor='crosshair')
        self.canvas.pack(fill=tk.BOTH, expand=True)
        self._canvas_paned.add(cc, minsize=400, width=700)
        self._build_backplotter(self._canvas_paned, self._canvas_paned)
        self.renderer.set_canvas(self.canvas)

    def _build_dro(self, parent: ttk.Frame):
        df = tk.Frame(parent, bg='#252526', height=30)
        df.pack(side=tk.TOP, fill=tk.X, padx=0, pady=(0, 2))
        f = ('Consolas', 11, 'bold')
        tk.Label(df, text='X:', bg='#252526', fg='#858585', font=f).pack(side=tk.LEFT, padx=(10, 2))
        self._dro_x_var = tk.StringVar(value='0.000')
        tk.Label(df, textvariable=self._dro_x_var, bg='#252526', fg='#9CDCFE', font=f, width=10, anchor='e').pack(side=tk.LEFT)
        tk.Label(df, text=' Z:', bg='#252526', fg='#858585', font=f).pack(side=tk.LEFT, padx=(10, 2))
        self._dro_z_var = tk.StringVar(value='0.000')
        tk.Label(df, textvariable=self._dro_z_var, bg='#252526', fg='#9CDCFE', font=f, width=10, anchor='e').pack(side=tk.LEFT)
        tk.Frame(df, bg='#3c3c3c', width=2).pack(side=tk.LEFT, fill=tk.Y, padx=10)
        self._dro_extra_label = tk.Label(df, text='A:', bg='#252526', fg='#858585', font=f)
        self._dro_extra_label.pack(side=tk.LEFT, padx=(0, 2))
        self._dro_extra_var = tk.StringVar(value='\u2014')
        tk.Label(df, textvariable=self._dro_extra_var, bg='#252526', fg='#DCDCAA', font=f, width=10, anchor='e').pack(side=tk.LEFT)
        self._dro_gcode_var = tk.StringVar(value='')
        tk.Label(df, textvariable=self._dro_gcode_var, bg='#252526', fg='#6A9955', font=('Consolas', 10)).pack(side=tk.RIGHT, padx=10)

    def _build_backplotter(self, parent, paned):
        sf = tk.Frame(parent, bg='#252526', highlightbackground='#3c3c3c', highlightthickness=1)
        paned.add(sf, minsize=220, width=260)
        tk.Label(sf, text='Backplotter', bg='#252526', fg='#ffffff',
                 font=('Segoe UI', 10, 'bold')).pack(pady=(10, 3), padx=10, anchor='w')
        tk.Frame(sf, bg='#3c3c3c', height=1).pack(fill=tk.X, padx=10)
        self._bp_grid_var = tk.BooleanVar(value=True)
        self._bp_rapid_var = tk.BooleanVar(value=True)
        self._bp_points_var = tk.BooleanVar(value=False)
        self._bp_hide_after_var = tk.BooleanVar(value=False)
        for txt, v in [('Show grid', self._bp_grid_var), ('Show rapid movement', self._bp_rapid_var),
                       ('Show toolpath points', self._bp_points_var),
                       ('Hide toolpath after position', self._bp_hide_after_var)]:
            ttk.Checkbutton(sf, text=txt, variable=v, command=self._apply_backplotter).pack(pady=2, padx=10, anchor='w')
        tk.Frame(sf, bg='#3c3c3c', height=1).pack(fill=tk.X, padx=10, pady=(8, 3))
        tk.Label(sf, text='Appearance -- Color / Style / Width', bg='#252526', fg='#aaaaaa',
                 font=('Segoe UI', 9, 'bold')).pack(pady=(2, 3), padx=10, anchor='w')
        self._build_appearance_row(sf, 'Rapid:', 'rapid')
        self._build_appearance_row(sf, 'Cutting:', 'cutting')
        self._build_appearance_row(sf, 'Arc:', 'arc')
        self._build_appearance_row(sf, 'Point:', 'point')

    def _build_appearance_row(self, parent: tk.Frame, label: str, prefix: str):
        row = tk.Frame(parent, bg='#252526')
        row.pack(pady=1, padx=10, fill=tk.X)
        color_attr = f'{prefix}_color'
        color_val = getattr(self.renderer, color_attr)
        btn = tk.Button(row, text='  ', bg=color_val, activebackground=color_val,
                        width=2, height=1, borderwidth=1, relief=tk.GROOVE,
                        command=lambda p=prefix: self._pick_color(p))
        btn.pack(side=tk.LEFT, padx=(0, 4))
        setattr(self, f'_btn_{prefix}_color', btn)
        tk.Label(row, text=label, bg='#252526', fg='#cccccc',
                 font=('Segoe UI', 9), width=7, anchor='w').pack(side=tk.LEFT)
        if prefix != 'point':
            dash_attr = f'{prefix}_dash'
            dash_var = tk.StringVar(value=getattr(self.renderer, dash_attr))
            cb = ttk.Combobox(row, textvariable=dash_var, values=['solid', 'dashed', 'dotted', 'dash-dot'],
                              state='readonly', width=8)
            cb.pack(side=tk.LEFT, padx=2)
            cb.bind('<<ComboboxSelected>>', lambda e, p=prefix, v=dash_var: self._apply_dash(p, v.get()))
            width_attr = f'{prefix}_width'
            var = tk.IntVar(value=getattr(self.renderer, width_attr))
            setattr(self, f'_var_{prefix}_width', var)
            sp = tk.Spinbox(row, from_=1, to=10, textvariable=var, width=4,
                            bg='#333333', fg='#ffffff', bd=0,
                            command=lambda p=prefix, v=var: self._apply_width(p, v.get()))
            sp.pack(side=tk.RIGHT, padx=2)
            setattr(self, f'_spin_{prefix}_width', sp)
        else:
            var = tk.IntVar(value=self.renderer.point_size)
            setattr(self, '_var_point_size', var)
            sp = tk.Spinbox(row, from_=1, to=20, textvariable=var, width=4,
                            bg='#333333', fg='#ffffff', bd=0,
                            command=lambda v=var: self._apply_point_size(v.get()))
            sp.pack(side=tk.RIGHT, padx=2)

    def _pick_color(self, prefix: str):
        import tkinter.colorchooser as cc
        color_attr = f'{prefix}_color'
        current = getattr(self.renderer, color_attr)
        result = cc.askcolor(color=current, title=f'Pick {prefix} color')
        if result[1]:
            setattr(self.renderer, color_attr, result[1])
            btn = getattr(self, f'_btn_{prefix}_color')
            btn.config(bg=result[1], activebackground=result[1])
            self._redraw()

    def _apply_width(self, prefix: str, val: int):
        setattr(self.renderer, f'{prefix}_width', int(val))
        self._redraw()

    def _apply_dash(self, prefix: str, val: str):
        setattr(self.renderer, f'{prefix}_dash', val)
        self._redraw()

    def _apply_point_size(self, val: int):
        self.renderer.point_size = int(val)
        self._redraw()

    def _apply_backplotter(self):
        self.renderer.show_grid = self._bp_grid_var.get()
        self.renderer.show_rapid = self._bp_rapid_var.get()
        self.renderer.show_points = self._bp_points_var.get()
        self.renderer.hide_after_position = self._bp_hide_after_var.get()
        self.renderer.sim_index = self.simulation.current_index if self._bp_hide_after_var.get() else -1
        self._redraw()

    def _update_dro(self):
        seg = self.simulation.current_segment
        if not seg:
            self._dro_x_var.set('0.000'); self._dro_z_var.set('0.000')
            self._dro_extra_var.set('\u2014'); self._dro_gcode_var.set(''); return
        pos = seg.end
        self._dro_x_var.set(f'{pos.x:.3f}')
        self._dro_z_var.set(f'{pos.z:.3f}')
        if seg.type in ('arc-cw', 'arc-ccw'):
            self._dro_extra_label.config(text='R:')
            self._dro_extra_var.set(f'R{seg.radius:.3f}' if seg.radius else 'R0.000')
        elif seg.type in ('rapid', 'cutting'):
            self._dro_extra_label.config(text='A:')
            self._dro_extra_var.set(f'{math.degrees(math.atan2(seg.end.x - seg.start.x, seg.end.z - seg.start.z)):.1f}\u00b0')
        else:
            self._dro_extra_var.set('\u2014')
        self._dro_gcode_var.set(seg.raw_line.strip()[:50])

    def _build_statusbar(self):
        sf = ttk.Frame(self.root, padding=2); sf.pack(side=tk.BOTTOM, fill=tk.X)
        self._status_var = tk.StringVar(value='Ready - Open a G-code file (Ctrl+O)')
        ttk.Label(sf, textvariable=self._status_var).pack(side=tk.LEFT)
        self._segment_info_var = tk.StringVar(value='')
        ttk.Label(sf, textvariable=self._segment_info_var).pack(side=tk.RIGHT)

    def _build_context_menu(self):
        self._ctx_menu = Menu(self.canvas, tearoff=0, bg='#2d2d2d', fg='#cccccc')
        self._ctx_menu.add_command(label='Delete', command=self._edit_delete)
        self._ctx_menu.add_command(label='Split Here', command=self._edit_split)
        self._ctx_menu.add_separator()
        self._ctx_menu.add_command(label='Convert to Rapid (G00)', command=self._convert_to_rapid)
        self._ctx_menu.add_command(label='Convert to Cutting (G01)', command=self._convert_to_cutting)
        self._ctx_menu.add_separator()
        self._ctx_menu.add_command(label='Select All', command=self._edit_select_all)
        self._ctx_menu.add_command(label='Deselect All', command=self._deselect_all)
        self._ctx_click_canvas_x: float = 0.0
        self._ctx_click_canvas_y: float = 0.0

    def _bind_events(self):
        self.canvas.bind('<Button-1>', self._on_click)
        self.canvas.bind('<Button-3>', self._on_right_click)
        self.canvas.bind('<B1-Motion>', self._on_drag)
        self.canvas.bind('<ButtonRelease-1>', self._on_release)
        self.canvas.bind('<MouseWheel>', self._on_scroll)
        self.canvas.bind('<Configure>', self._on_resize)
        self.canvas.bind('<Escape>', lambda e: self._deselect_all())

    def _bind_keyboard(self):
        for key, cb in [('<Control-z>', self._edit_undo), ('<Control-y>', self._edit_redo),
                        ('<Control-s>', self._file_save), ('<Control-o>', self._file_open),
                        ('<Control-a>', self._edit_select_all), ('<Delete>', self._edit_delete),
                        ('<KeyPress-v>', lambda e: self._set_mode('view')),
                        ('<KeyPress-s>', lambda e: self._set_mode('select')),
                        ('<KeyPress-f>', self._view_fit), ('<space>', self._sim_play_pause),
                        ('<Right>', lambda e: self._step_by_line(1)),
                        ('<Down>', lambda e: self._step_by_line(1)),
                        ('<Left>', lambda e: self._step_by_line(-1)),
                        ('<Up>', lambda e: self._step_by_line(-1)),
                        ('<Button-4>', lambda e: self._on_scroll_alt(1)),
                        ('<Button-5>', lambda e: self._on_scroll_alt(-1))]:
            self.root.bind(key, cb)

    def _setup_simulation(self):
        self.simulation.on_index_changed = self._on_sim_index_changed
        self.simulation.on_finished = self._on_sim_finished

    def _on_editor_changed(self, event=None):
        if self._sync_job_id: self.root.after_cancel(self._sync_job_id)
        self._sync_job_id = self.root.after(300, self._sync_editor_to_canvas)

    def _sync_editor_to_canvas(self):
        text = self._gcode_editor.get_text()
        if not text.strip(): return
        try:
            new_segments = parse_gcode(text)
            old_idx = self.simulation.current_index
            self.segments = new_segments
            self.selected_ids.clear()
            self.simulation.set_segments(self.segments)
            if old_idx < len(self.segments): self.simulation.go_to(old_idx)
            self._update_status(); self._redraw()
        except Exception: pass

    def _sync_canvas_to_editor(self):
        self._gcode_editor.set_text(generate_gcode(self.segments))

    def _on_editor_line_clicked(self, event_or_line):
        ln = event_or_line if isinstance(event_or_line, int) else \
            int(self._gcode_editor.text_widget.index(f'@{event_or_line.x},{event_or_line.y}').split('.')[0])
        for i, seg in enumerate(self.segments):
            if seg.line_number == ln:
                self.simulation.go_to(i); self._redraw(); self._update_dro(); break

    def _file_open(self):
        fp = filedialog.askopenfilename(title='Open G-code File',
            filetypes=[('NC Files', '*.nc *.cnc *.txt *.gcode *.ncg'), ('All Files', '*.*')])
        if not fp: return
        try:
            with open(fp, 'r', encoding='utf-8', errors='replace') as f: text = f.read()
        except Exception as e: messagebox.showerror('Error', f'Cannot open file:\n{e}'); return
        self._gcode_editor.set_text(text)
        self.segments = parse_gcode(text)
        self.selected_ids.clear(); self.history.clear(); self.current_file = fp
        self.simulation.set_segments(self.segments)
        self._status_var.set(f'Loaded: {os.path.basename(fp)} - {len(self.segments)} segments')
        self._view_fit()

    def _file_save(self):
        if not self.current_file: self._file_save_as(); return
        try:
            self._sync_canvas_to_editor()
            with open(self.current_file, 'w', encoding='utf-8') as f: f.write(self._gcode_editor.get_text())
            self._status_var.set(f'Saved: {os.path.basename(self.current_file)}')
        except Exception as e: messagebox.showerror('Error', f'Cannot save file:\n{e}')

    def _file_save_as(self):
        fp = filedialog.asksaveasfilename(title='Save G-code As', defaultextension='.nc',
                                          filetypes=[('NC Files', '*.nc'), ('All Files', '*.*')])
        if fp: self.current_file = fp; self._file_save()

    def _edit_delete(self):
        if not self.selected_ids: return
        self.history.push(self.segments, 'Delete segments')
        self.segments = self.editor.delete_segments(self.segments, list(self.selected_ids))
        self.selected_ids.clear(); self.simulation.set_segments(self.segments)
        self._sync_canvas_to_editor(); self._update_status(); self._redraw()

    def _edit_split(self):
        if not self.selected_ids: return
        sid = next(iter(self.selected_ids))
        sw = self.coords.canvas_to_world(self._ctx_click_canvas_x, self._ctx_click_canvas_y)
        self.history.push(self.segments, 'Split segment')
        r = self.editor.split_segment(self.segments, sid, sw)
        if r: self.segments = r; self.selected_ids.clear(); self.simulation.set_segments(self.segments)
        self._sync_canvas_to_editor(); self._update_status(); self._redraw()

    def _convert_to_rapid(self):
        if not self.selected_ids: return
        self.history.push(self.segments, 'Convert to rapid')
        tg = [sid for sid in self.selected_ids if _g(self.segments, sid) and _g(self.segments, sid).type == 'cutting']
        if tg:
            ns = self.editor.convert_type(self.segments, tg)
            if ns: self.segments = ns; self.simulation.set_segments(self.segments); self._sync_canvas_to_editor()
        self._update_status(); self._redraw()

    def _convert_to_cutting(self):
        if not self.selected_ids: return
        self.history.push(self.segments, 'Convert to cutting')
        tg = [sid for sid in self.selected_ids if _g(self.segments, sid) and _g(self.segments, sid).type == 'rapid']
        if tg:
            ns = self.editor.convert_type(self.segments, tg)
            if ns: self.segments = ns; self.simulation.set_segments(self.segments); self._sync_canvas_to_editor()
        self._update_status(); self._redraw()

    def _edit_undo(self):
        r = self.history.undo(self.segments)
        if r: self.segments = r; self.selected_ids.clear(); self.simulation.set_segments(self.segments)
        self._sync_canvas_to_editor(); self._update_status(); self._redraw()

    def _edit_redo(self):
        r = self.history.redo(self.segments)
        if r: self.segments = r; self.selected_ids.clear(); self.simulation.set_segments(self.segments)
        self._sync_canvas_to_editor(); self._update_status(); self._redraw()

    def _edit_select_all(self):
        self.selected_ids = {seg.id for seg in self.segments}; self._update_status(); self._redraw()

    def _deselect_all(self):
        self.selected_ids.clear(); self._update_status(); self._redraw()

    def _view_fit(self):
        w, h = self.canvas.winfo_width(), self.canvas.winfo_height()
        if w < 10 or h < 10:
            # Canvas not ready yet — retry later
            self.root.after(100, self._view_fit)
            return
        self.coords.fit_view(self.segments, w, h)
        self._redraw()

    def _update_flip(self):
        self.coords.set_flip_x(self._flip_x_var.get()); self.coords.set_flip_z(self._flip_z_var.get())
        self._redraw()

    def _toggle_flip_x(self): self._flip_x_var.set(not self._flip_x_var.get()); self._update_flip()
    def _toggle_flip_z(self): self._flip_z_var.set(not self._flip_z_var.get()); self._update_flip()

    def _toggle_diameter_mode(self):
        is_dia = self._diarad_var.get() == 'diameter'
        self.coords.transform.diameter_mode = is_dia
        self._diameter_mode_var.set(is_dia)
        self._redraw()

    def _set_mode(self, mode: str):
        self.mode = mode; self._mode_var.set(mode)
        self.canvas.config(cursor='crosshair' if mode == 'view' else 'arrow')

    def _update_mode(self): self._set_mode(self._mode_var.get())

    def _sim_play_pause(self):
        if self.simulation.is_playing:
            self.simulation.pause(); self._btn_play.config(text='\u25B6')
            self._status_var.set('Simulation paused')
        else:
            self.simulation.play(); self._btn_play.config(text='\u23F8')
            self._status_var.set('Simulation running...')

    def _sim_stop(self):
        self.simulation.stop(); self._btn_play.config(text='\u25B6')
        self._status_var.set('Simulation stopped'); self._redraw()

    def _sim_step_forward(self):
        self.simulation.pause(); self._btn_play.config(text='\u25B6'); self._step_by_line(1)

    def _sim_step_backward(self):
        self.simulation.pause(); self._btn_play.config(text='\u25B6'); self._step_by_line(-1)

    def _step_by_line(self, direction: int):
        if not self.segments: return
        ci = self.simulation.current_index
        ni = min(ci + 1, len(self.segments) - 1) if direction > 0 else max(ci - 1, 0)
        if ni != ci: self.simulation.go_to(ni); self._redraw(); self._update_dro()

    def _update_speed(self, value: float):
        self.simulation.speed = value; self._speed_label.config(text=f'{value:.1f}x')

    def _simulation_tick(self):
        self.simulation.update()
        if self.simulation.is_playing: self._redraw()
        self.root.after(30, self._simulation_tick)

    def _on_sim_index_changed(self, current: int, total: int):
        seg = self.simulation.current_segment
        if seg:
            self._segment_info_var.set(f'L{current + 1}/{total} | {seg.raw_line.strip()[:40]}')
            self._gcode_editor.jump_to_line(seg.line_number)
        if self._bp_hide_after_var.get(): self.renderer.sim_index = current
        self._update_dro()

    def _on_sim_finished(self):
        self._btn_play.config(text='\u25B6'); self._status_var.set('Simulation completed')
        self._redraw()

    def _on_click(self, event: tk.Event):
        if self.mode == 'select': self._handle_select_click(event)
        else: self._pan_start = (event.x, event.y)

    def _on_right_click(self, event: tk.Event):
        self._ctx_click_canvas_x, self._ctx_click_canvas_y = event.x, event.y
        sid = find_segment_at_canvas_point(self.segments, event.x, event.y,
                                           self.coords.world_to_canvas, hit_threshold=12.0)
        if sid:
            if not (event.state & 0x0004): self.selected_ids.clear()
            self.selected_ids.add(sid); self._redraw()
        self._ctx_menu.post(event.x_root, event.y_root)

    def _on_drag(self, event: tk.Event):
        if self.mode == 'view' and self._pan_start:
            dx = event.x - self._pan_start[0]
            dy = event.y - self._pan_start[1]
            self.coords.pan(dx, -dy); self._pan_start = (event.x, event.y); self._redraw()

    def _on_release(self, event: tk.Event): self._pan_start = None

    def _on_scroll(self, event: tk.Event):
        self.coords.zoom(1.1 if event.delta > 0 else 0.9, event.x, event.y); self._redraw()

    def _on_scroll_alt(self, direction: int):
        self.coords.zoom(1.1 if direction > 0 else 0.9); self._redraw()

    def _on_resize(self, event: tk.Event):
        if event.width > 10 and event.height > 10:
            self.coords.set_canvas_center(event.width / 2, event.height / 2)
        self._redraw()

    def _handle_select_click(self, event: tk.Event):
        sid = find_segment_at_canvas_point(self.segments, event.x, event.y,
                                           self.coords.world_to_canvas, hit_threshold=12.0)
        if event.state & 0x0004:
            if sid:
                if sid in self.selected_ids: self.selected_ids.remove(sid)
                else: self.selected_ids.add(sid)
        else: self.selected_ids = {sid} if sid else set()
        self._update_status(); self._redraw()

    def _redraw(self):
        tp = self.simulation.current_tool_position if self.simulation.current_segment else None
        self.renderer.redraw(self.segments, self.selected_ids, tool_pos=tp)

    def _print_debug_log(self):
        import datetime
        log_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'debug_arc.log')
        log_path = os.path.normpath(log_path)
        with open(log_path, 'w', encoding='utf-8') as f:
            f.write(f'NCPlot Debug Log - {datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")}\n')
            f.write(f'File: {self.current_file or "(none)"}\n')
            f.write(f'Total segments: {len(self.segments)}\n')
            f.write(f'Diameter mode: {self.coords.transform.diameter_mode}\n')
            f.write(f'Scale: {self.coords.transform.scale:.3f}\n')
            f.write(f'Flip X: {self.coords.transform.flip_x}, Flip Z: {self.coords.transform.flip_z}\n')
            f.write('='*70 + '\n\n')
            for s in self.segments:
                sx, sz = self.coords.world_to_canvas(s.start)
                ex, ez = self.coords.world_to_canvas(s.end)
                f.write(f'L{s.line_number:4d} {s.type:8s} | ')
                f.write(f'world: ({s.start.x:7.2f},{s.start.z:7.2f}) -> ({s.end.x:7.2f},{s.end.z:7.2f}) | ')
                f.write(f'canvas: ({sx:7.1f},{sz:7.1f}) -> ({ex:7.1f},{ez:7.1f})')
                if s.type in ('arc-cw', 'arc-ccw') and s.center:
                    cx, cz = self.coords.world_to_canvas(s.center)
                    f.write(f'\n       center world=({s.center.x:.3f},{s.center.z:.3f}) canvas=({cx:.1f},{cz:.1f}) R={s.radius:.4f}')
                    r = s.radius
                    sa = math.atan2((s.start.x - s.center.x)/2.0, s.start.z - s.center.z)
                    ea = math.atan2((s.end.x - s.center.x)/2.0, s.end.z - s.center.z)
                    if s.type == 'arc-cw':
                        if ea > sa: ea -= 2.0*math.pi
                    else:
                        if ea < sa: ea += 2.0*math.pi
                    f.write(f' | angles: {math.degrees(sa):.1f}->{math.degrees(ea):.1f} deg')
                f.write('\n')
            f.write(f'\n{"="*70}\nDone.\n')
        messagebox.showinfo('Log', f'Debug log saved to:\n{log_path}')

    def _update_status(self):
        fn = os.path.basename(self.current_file) if self.current_file else '(no file)'
        sel = f' | {len(self.selected_ids)} selected' if self.selected_ids else ''
        self._status_var.set(f'{fn} | {len(self.segments)} segments{sel}')


def _g(segments, sid):
    for s in segments:
        if s.id == sid: return s
    return None