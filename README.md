# ![NCPlot](https://img.shields.io/badge/NCPlot-v1.0-00aa00) 

> **G-code CNC Lathe Toolpath Plotter & Editor** — A Python desktop application for visualizing and editing CNC turning toolpaths.

[![Python](https://img.shields.io/badge/Python-3.10%2B-blue)](https://python.org)
[![Tkinter](https://img.shields.io/badge/GUI-Tkinter-orange)](https://docs.python.org/3/library/tkinter.html)
[![License](https://img.shields.io/badge/License-MIT-green)](LICENSE)
[![Platform](https://img.shields.io/badge/Platform-Windows%20%7C%20Linux%20%7C%20macOS-lightgrey)]()

---

<p align="center">
  <b>English</b> | <a href="#tiếng-việt">Tiếng Việt</a> | <a href="#日本語">日本語</a>
</p>

---

## ✨ Features

- 📖 **G-code Parser** — Supports G00, G01, G02, G03, G04, G90, G91 with X, Z, I, K, F, P
- 🎨 **2D Toolpath Visualization** — XZ plane with zoom, pan, flip, and diameter/radius toggle
- 📝 **Built-in G-code Editor** — Syntax highlighting, line numbers, find & replace (Ctrl+F/H)
- ▶️ **Simulation Engine** — Play, pause, step forward/backward, speed control (0.1x–10x)
- 📊 **Digital Read Out (DRO)** — Real-time X, Z, angle, and radius display
- 🔧 **Toolpath Editing** — Select, delete, split, convert (G00↔G01), undo/redo
- 🎮 **Backplotter Settings** — Toggle grid, rapid moves, toolpath points, hide after position
- 🎨 **Fully Customizable Appearance** — Colors, line styles (solid/dashed/dotted/dash-dot), widths
- 💾 **Auto-save Config** — All settings persist across sessions (`ncplot_config.json`)
- 🔄 **Editor ↔ Canvas Sync** — Click a G-code line → jump to toolpath position; step simulation → highlight line

---

## 📸 Screenshot

```
┌──────────────────────────────────────────────────────────────────────┐
│ File  Edit  View  Machine  Simulation                                │
├──────────────────────────────────────────────────────────────────────┤
│ [Plot] | [FlipX] [FlipZ] | (Dia)(Rad) | [View][Select] | ▶ ⏮ ⏭ ⏹  │
│                         Speed: [────●────] 1.0x | [Log] [Fit View]   │
├──────────────────────┬──────────────────────┬────────────────────────┤
│ G-code Editor        │ DRO: X:62.000       │ Backplotter            │
│ ┌──────────────────┐ │       Z:-100.670     │ ☑ Show grid           │
│ │1 G90 (comment)   │ │       R:6.800        │ ☑ Show rapid movement │
│ │2 G00 X0. Z0.     │ ├──────────────────────┤ ☐ Show toolpath points│
│ │3 G01 X5. Z-10.   │ │ Canvas (Toolpath)    │ ☐ Hide after position │
│ │   F0.15          │ │ ┌──────────────────┐ │ ─────────────────────  │
│ │4 G02 X15. Z-25.  │ │ │  ─── (rapid)     │ │ Appearance            │
│ │   I5. K0.        │ │ │  ─── (cutting)   │ │ [■] Rapid:  [dashed] 1│
│ │5 G03 X20. Z-30.  │ │ │  ╭──╮ (arc)      │ │ [■] Cutting:[solid]  2│
│ │   I0. K-5.       │ │ │  ● (dwell)       │ │ [■] Arc:    [solid]  2│
│ └──────────────────┘ │ └──────────────────┘ │ [■] Point:         [3] │
├──────────────────────┴──────────────────────┴────────────────────────┤
│ Ready - test.nc | 115 segments                                      │
└──────────────────────────────────────────────────────────────────────┘
```

---

## 🚀 Installation & Usage

### Prerequisites
- **Python 3.10+** (Tkinter is included with Python — no extra dependencies)

### Run
```bash
git clone https://github.com/YOUR_USERNAME/NCPlot.git
cd NCPlot
python main.py

# Or open a G-code file directly:
python main.py samples/test.nc
```

---

## 🛠 Tech Stack

| Layer | Technology |
|-------|-----------|
| Language | **Python 3.10+** |
| GUI | **Tkinter** (built-in) |
| Graphics | **Tkinter Canvas** (line, arc, oval, polyline) |
| Data | `dataclasses`, `json` |
| Parsing | `re` (regex-based G-code lexer) |

---

## 📁 Project Structure

```
NCPlot/
├── main.py                       # Entry point
├── requirements.txt              # (empty — Tkinter is built-in)
├── samples/
│   └── test.nc                   # Sample G-code file
└── src/
    ├── parser/
    │   ├── types.py              # Point, PathSegment, CoordTransform
    │   ├── gcode_parser.py       # G-code lexer & parser
    │   └── gcode_generator.py    # PathSegment → G-code text
    ├── renderer/
    │   ├── coordinate_system.py  # XZ → canvas transform
    │   └── canvas_renderer.py    # Draw line, arc, dwell, tool, points
    ├── editor/
    │   ├── hit_test.py           # Click detection on segments
    │   ├── path_editor.py        # Delete, split, extend, convert
    │   └── history_manager.py    # Undo/Redo stack
    └── ui/
        ├── main_window.py        # Main application window
        ├── gcode_editor.py       # Editor widget + line numbers
        ├── syntax_highlighter.py # Regex-based syntax highlighting
        └── simulation.py         # Play/pause/step/speed engine
```

---

## ⌨️ Keyboard Shortcuts

| Key | Action |
|-----|--------|
| `Ctrl+O` | Open G-code file |
| `Ctrl+S` | Save G-code file |
| `Ctrl+Z` / `Ctrl+Y` | Undo / Redo |
| `Ctrl+A` | Select all segments |
| `Delete` | Delete selected segments |
| `V` / `S` | Switch View / Select mode |
| `F` | Fit View |
| `Space` | Play / Pause simulation |
| `←` `→` `↑` `↓` | Step through toolpath |
| `Scroll` | Zoom in/out |
| `Drag` | Pan (View mode) |

---

## 📄 License

MIT — see [LICENSE](LICENSE)

---

## 🔗 References

- [NCViewer](https://ncviewer.com/) — Web-based G-code viewer
- [NCneticNp](https://github.com/NCalu/NCneticNp) — Desktop G-code plotter

---

---

<a name="tiếng-việt"></a>
## 🇻🇳 Tiếng Việt

### NCPlot — Trình vẽ và chỉnh sửa đường chạy dao CNC tiện

**NCPlot** là ứng dụng desktop Python dùng để đọc, hiển thị và chỉnh sửa chương trình G-code tiện CNC. Ứng dụng vẽ đường chạy dao 2D trên mặt phẳng XZ, hỗ trợ mô phỏng, chỉnh sửa trực tiếp trên đồ thị và đồng bộ ngược với mã G-code.

#### Tính năng chính
- Đọc và phân tích G-code (G00-G04, G90/G91)
- Hiển thị đường chạy dao 2D với zoom, pan, flip trục
- Trình soạn thảo G-code tích hợp với syntax highlighting
- Mô phỏng chạy dao: play, pause, step, điều chỉnh tốc độ
- Chỉnh sửa toolpath: chọn, xóa, tách, đổi loại đường chạy
- Tùy chỉnh màu sắc, kiểu nét, độ dày
- Tự động lưu cấu hình

#### Cài đặt & Chạy
```bash
pip install -r requirements.txt   # không cần, Tkinter có sẵn
python main.py
```

---

<a name="日本語"></a>
## 🇯🇵 日本語

### NCPlot — CNC旋盤ツールパスプロッタ＆エディタ

**NCPlot**は、CNC旋盤のGコードプログラムを読み込み、2Dツールパスを表示・編集するPythonデスクトップアプリケーションです。XZ平面でツールパスをプロットし、シミュレーション、グラフ上での直接編集、Gコードへの逆同期をサポートします。

#### 主な機能
- Gコードパーサー（G00-G04、G90/G91対応）
- ズーム、パン、軸反転可能な2Dツールパス表示
- シンタックスハイライト付きGコードエディタ
- ツールパスシミュレーション（再生、一時停止、ステップ、速度調整）
- ツールパス編集（選択、削除、分割、種類変更）
- 色、線種、線幅のカスタマイズ
- 設定の自動保存

#### インストールと実行
```bash
python main.py
```

---

<p align="center">
  Made with ❤️ for CNC machinists
</p>