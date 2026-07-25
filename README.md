# NCPlot

> **G-code CNC Lathe Toolpath Plotter & Editor** — A Python desktop application for visualizing and editing CNC turning toolpaths.

[![Python](https://img.shields.io/badge/Python-3.10%2B-blue)](https://python.org)
[![Tkinter](https://img.shields.io/badge/GUI-Tkinter-orange)](https://docs.python.org/3/library/tkinter.html)
[![License](https://img.shields.io/badge/License-MIT-green)](LICENSE)
[![Platform](https://img.shields.io/badge/Platform-Windows%20%7C%20Linux%20%7C%20macOS-lightgrey)]()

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

## 🚀 Installation & Usage

### Prerequisites
- **Python 3.10+** (Tkinter is included with Python — no extra dependencies)

### Run
```bash
git clone https://github.com/maiquocdung95/NCPlot.git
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

Phần mềm xuất phát từ nhu cầu thực tế khi xuất chương trình tiện bằng Fusion 360 — các chiến lược chạy dao có sẵn chưa đáp ứng đủ yêu cầu thực tế, cần có thêm một bước chỉnh sửa đường chạy dao hậu CAM (post-post-CAM). Mình phát triển phần mềm này để phục vụ việc tùy chỉnh đường chạy dao dễ dàng và chính xác hơn. Hiện tại phần mềm đã hoàn thành phần khung với các chức năng cơ bản, mình sẽ cập nhật thêm những tính năng mới cần thiết ở các phiên bản sau.

#### ✨ Tính năng chính
- 📖 Đọc và phân tích G-code (G00-G04, G90/G91)
- 🎨 Hiển thị đường chạy dao 2D với zoom, pan, flip trục
- 📝 Trình soạn thảo G-code tích hợp với syntax highlighting
- ▶️ Mô phỏng chạy dao: play, pause, step, điều chỉnh tốc độ
- 📊 Digital Read Out (DRO) — hiển thị tọa độ X, Z, góc, bán kính
- 🔧 Chỉnh sửa toolpath: chọn, xóa, tách, đổi loại đường chạy (G00↔G01)
- 🎮 Backplotter Settings: bật/tắt lưới, đường rapid, điểm, ẩn sau vị trí
- 🎨 Tùy chỉnh đầy đủ: màu sắc, kiểu nét (liền/đứt/chấm/gạch-chấm), độ dày
- 💾 Tự động lưu cấu hình — mọi cài đặt được giữ nguyên giữa các phiên

#### 🚀 Cài đặt & Chạy
```bash
git clone https://github.com/maiquocdung95/NCPlot.git
cd NCPlot
python main.py

# Hoặc mở file G-code trực tiếp:
python main.py samples/test.nc
```

#### ⌨️ Phím tắt
| Phím | Chức năng |
|------|-----------|
| `Ctrl+O` | Mở file G-code |
| `Ctrl+S` | Lưu file G-code |
| `Ctrl+Z` / `Ctrl+Y` | Undo / Redo |
| `Ctrl+A` | Chọn tất cả segment |
| `Delete` | Xóa segment đã chọn |
| `V` / `S` | Chuyển chế độ View / Select |
| `F` | Fit View (xem toàn bộ) |
| `Space` | Play / Pause mô phỏng |
| `←` `→` `↑` `↓` | Step từng bước |
| `Scroll` | Zoom in/out |
| `Kéo chuột` | Pan (chế độ View) |

---

---

<a name="日本語"></a>
## 🇯🇵 日本語

### NCPlot — CNC旋盤ツールパスプロッタ＆エディタ

**NCPlot**は、CNC旋盤のGコードプログラムを読み込み、2Dツールパスを表示・編集するPythonデスクトップアプリケーションです。XZ平面でツールパスをプロットし、シミュレーション、グラフ上での直接編集、Gコードへの逆同期をサポートします。

本ソフトウェアは、Fusion 360から旋盤プログラムを出力する際の現場のニーズから生まれました。組み込みのツールパス戦略では実際の要件を十分に満たせず、ポストCAM後の編集ステップが必要でした。ツールパスのカスタマイズをより簡単かつ正確にするために開発しました。現在、基本機能を備えたコアフレームワークが完成しており、今後のリリースでさらに機能を追加していく予定です。

#### ✨ 主な機能
- 📖 Gコードパーサー（G00-G04、G90/G91対応）
- 🎨 ズーム、パン、軸反転可能な2Dツールパス表示
- 📝 シンタックスハイライト付きGコードエディタ
- ▶️ ツールパスシミュレーション（再生、一時停止、ステップ、速度調整）
- 📊 デジタルリードアウト（DRO）— X, Z, 角度, 半径をリアルタイム表示
- 🔧 ツールパス編集（選択、削除、分割、G00↔G01変換）
- 🎮 バックプロッタ設定（グリッド、早送り、点、位置以降の非表示）
- 🎨 色、線種（実線/破線/点線/一点鎖線）、線幅のカスタマイズ
- 💾 設定の自動保存

#### 🚀 インストールと実行
```bash
git clone https://github.com/maiquocdung95/NCPlot.git
cd NCPlot
python main.py

# またはGコードファイルを直接開く:
python main.py samples/test.nc
```

#### ⌨️ キーボードショートカット
| キー | 機能 |
|------|------|
| `Ctrl+O` | Gコードファイルを開く |
| `Ctrl+S` | Gコードファイルを保存 |
| `Ctrl+Z` / `Ctrl+Y` | 元に戻す / やり直し |
| `Ctrl+A` | すべて選択 |
| `Delete` | 選択したセグメントを削除 |
| `V` / `S` | 表示 / 選択モード切替 |
| `F` | ビューに合わせる |
| `Space` | シミュレーション再生/一時停止 |
| `←` `→` `↑` `↓` | ステップ実行 |
| `Scroll` | ズームイン/アウト |
| `ドラッグ` | パン（表示モード） |

---

---

## 📬 Contact

I specialize in CAD/CAM/CNC application development. If you need custom features or extensions for NCPlot, feel free to reach out!

📧 **Email:** maiquocdung95@gmail.com  
🔗 **GitHub:** [maiquocdung95](https://github.com/maiquocdung95)

---

### 🇻🇳 Liên hệ

Mình chuyên CAD/CAM/CNC, nếu bạn cần mở rộng tính năng theo yêu cầu hãy liên hệ với mình qua:  
📧 **Email:** maiquocdung95@gmail.com  
🔗 **GitHub:** [maiquocdung95](https://github.com/maiquocdung95)

---

### 🇯🇵 お問い合わせ

CAD/CAM/CNCアプリケーション開発を専門としています。NCPlotの機能拡張やカスタマイズが必要な場合は、お気軽にご連絡ください。  
📧 **Email:** maiquocdung95@gmail.com  
🔗 **GitHub:** [maiquocdung95](https://github.com/maiquocdung95)

---

<p align="center">
  Made with ❤️ for CNC machinists
</p>
