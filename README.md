# NCPlot

> **G-code CNC Lathe Toolpath Plotter & Editor** — A Python desktop application for visualizing and editing CNC turning toolpaths.

[![Python](https://img.shields.io/badge/Python-3.10%2B-blue)](https://python.org)
[![Tkinter](https://img.shields.io/badge/GUI-Tkinter-orange)](https://docs.python.org/3/library/tkinter.html)
[![License](https://img.shields.io/badge/License-MIT-green)](LICENSE)
[![Platform](https://img.shields.io/badge/Platform-Windows%20%7C%20Linux%20%7C%20macOS-lightgrey)]()

<p align="center">
  <b>English</b> | <a href="#tieng-viet">Tieng Viet</a> | <a href="#japanese">Japanese</a>
</p>

---

## Features

- G-code Parser — Supports G00, G01, G02, G03, G04, G90, G91 with X, Z, I, K, F, P
- 2D Toolpath Visualization — XZ plane with zoom, pan, flip, and diameter/radius toggle
- Built-in G-code Editor — Syntax highlighting, line numbers, find & replace (Ctrl+F/H)
- Simulation Engine — Play, pause, step forward/backward, speed control (0.1x-10x)
- Digital Read Out (DRO) — Real-time X, Z, angle, and radius display
- Toolpath Editing — Select, delete, split, convert (G00<->G01), undo/redo
- Backplotter Settings — Toggle grid, rapid moves, toolpath points, hide after position
- Fully Customizable Appearance — Colors, line styles (solid/dashed/dotted/dash-dot), widths
- Auto-save Config — All settings persist across sessions (ncplot_config.json)
- Editor <-> Canvas Sync — Click a G-code line -> jump to toolpath position; step simulation -> highlight line

---

## Installation & Usage

### Prerequisites
- Python 3.10+ (Tkinter is included with Python — no extra dependencies)

### Run
```bash
git clone https://github.com/maiquocdung95/NCPlot.git
cd NCPlot
python main.py

# Or open a G-code file directly:
python main.py samples/test.nc
```

---

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Language | Python 3.10+ |
| GUI | Tkinter (built-in) |
| Graphics | Tkinter Canvas (line, arc, oval, polyline) |
| Data | dataclasses, json |
| Parsing | re (regex-based G-code lexer) |

---

## Project Structure

```
NCPlot/
  main.py                       # Entry point
  requirements.txt              # (empty - Tkinter is built-in)
  samples/
      test.nc                   # Sample G-code file
  src/
      parser/
          types.py              # Point, PathSegment, CoordTransform
          gcode_parser.py       # G-code lexer & parser
          gcode_generator.py    # PathSegment -> G-code text
      renderer/
          coordinate_system.py  # XZ -> canvas transform
          canvas_renderer.py    # Draw line, arc, dwell, tool, points
      editor/
          hit_test.py           # Click detection on segments
          path_editor.py        # Delete, split, extend, convert
          history_manager.py    # Undo/Redo stack
      ui/
          main_window.py        # Main application window
          gcode_editor.py       # Editor widget + line numbers
          syntax_highlighter.py # Regex-based syntax highlighting
          simulation.py         # Play/pause/step/speed engine
```

---

## Keyboard Shortcuts

| Key | Action |
|-----|--------|
| Ctrl+O | Open G-code file |
| Ctrl+S | Save G-code file |
| Ctrl+Z / Ctrl+Y | Undo / Redo |
| Ctrl+A | Select all segments |
| Delete | Delete selected segments |
| V / S | Switch View / Select mode |
| F | Fit View |
| Space | Play / Pause simulation |
| Left,Right,Up,Down | Step through toolpath |
| Scroll | Zoom in/out |
| Drag | Pan (View mode) |

---

## License

MIT — see LICENSE file

---

## References

- NCViewer (https://ncviewer.com/) — Web-based G-code viewer
- NCneticNp (https://github.com/NCalu/NCneticNp) — Desktop G-code plotter

---

<a name="tieng-viet"></a>
## Tieng Viet

### NCPlot — Trinh ve va chinh sua duong chay dao CNC tien

NCPlot la ung dung desktop Python dung de doc, hien thi va chinh sua chuong trinh G-code tien CNC. Ung dung ve duong chay dao 2D tren mat phang XZ, ho tro mo phong, chinh sua truc tiep tren do thi va dong bo nguoc voi ma G-code.

#### Tinh nang chinh
- Doc va phan tich G-code (G00-G04, G90/G91)
- Hien thi duong chay dao 2D voi zoom, pan, flip truc
- Trinh soan thao G-code tich hop voi syntax highlighting
- Mo phong chay dao: play, pause, step, dieu chinh toc do
- Chinh sua toolpath: chon, xoa, tach, doi loai duong chay
- Tuy chinh mau sac, kieu net, do day
- Tu dong luu cau hinh

#### Cai dat & Chay
```bash
pip install -r requirements.txt   # khong can, Tkinter co san
python main.py
```

---

<a name="japanese"></a>
## Japanese

### NCPlot — CNC senban tsuru pasu purotta & edita

NCPlot wa, CNC senban no G-kodo puroguramu o yomikomi, 2D tsuru pasu o hyoji henshu suru Python desukutoppu apurikeshon desu. XZ heimen de tsuru pasu o purotto shi, shinyureshon, gurafu-jo de no chokusetsu henshu, G-kodo e no gyaku doki o sapoto shimasu.

#### Shuyona kino
- G-kodo pasa (G00-G04, G90/G91 taio)
- Zumu, pan, jiku hanten kano na 2D tsuru pasu hyoji
- Shintakkusu hairaito-tsuki G-kodo edita
- Tsuru pasu shinyureshon (saisei, ichiji teishi, suteppu, sokudo chosei)
- Tsuru pasu henshu (sentaku, sakujo, bunkatsu, shurui henko)
- Iro, senshu, senhaba no kasutamaizu
- Settei no jido hozon

#### Insutoru to jikko
```bash
python main.py
```

---

## Contact

I specialize in CAD/CAM/CNC application development. If you need custom features or extensions for NCPlot, feel free to reach out!

Email: maiwuocdung95@gmail.com
GitHub: maiquocdung95 (https://github.com/maiquocdung95)

---

### 🇻🇳 Liên hệ

Mình chuyên CAD/CAM/CNC, nếu bạn cần mở rộng tính năng theo yêu cầu hãy liên hệ với mình qua:  
📧 **Email:** maiwuocdung95@gmail.com  
🔗 **GitHub:** [maiquocdung95](https://github.com/maiquocdung95)

---

### 🇯🇵 お問い合わせ

CAD/CAM/CNCアプリケーション開発を専門としています。NCPlotの機能拡張やカスタマイズが必要な場合は、お気軽にご連絡ください。  
📧 **Email:** maiwuocdung95@gmail.com  
🔗 **GitHub:** [maiquocdung95](https://github.com/maiquocdung95)

---

<p align="center">
  Made with ❤️ for CNC machinists
</p>