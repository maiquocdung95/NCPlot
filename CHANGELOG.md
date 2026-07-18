# NCPlot — Nhật ký phát triển

## 07/12/2026

### Đã hoàn thành
- **Bỏ chế độ XY**: Chỉ hỗ trợ mặt phẳng XZ (CNC tiện)
- **Khung Editor G-code** bên trái: syntax highlighting, line numbers, Ctrl+F/H, sync với canvas
- **Khung Toolpath 2D Viewer**: Canvas Tkinter, zoom (scroll), pan (drag)
- **Digital Read Out (DRO)**: X, Z, A/R hiển thị real-time khi mô phỏng
- **Machine Options**: Toggle Diameter / Radius mode (Dia/Rad)
- **Thanh điều khiển mô phỏng**: Play, pause, step, speed
- **Backplotter Settings** (sidebar phải):
  - 4 toggle: Show grid, Show rapid, Show points, Hide after position
  - Appearance panel: đổi màu, kiểu nét (solid/dashed/dotted/dash-dot), độ dày cho Rapid/Cutting/Arc/Point
- **Đồng bộ 2 chiều Editor ↔ Simulation**: Click dòng → jump toolpath; step → highlight dòng
- **Edit toolpath**: Delete, Split, Convert G00↔G01, Undo/Redo
- **Nút Plot**: Parse & draw nhanh toàn bộ toolpath
- **ARC G02/G03**: Fix triệt để — 4 lỗi chính:
  1. Radius tính trong X/2 space
  2. Vẽ arc dùng radius×2 trước khi world_to_canvas
  3. Endpoint chiếu lên đường tròn
  4. I là bán kính → `center_x = start.x + 2×I`
- **Dấu + tool position**: Luôn hiển thị, không bị ẩn
- **Debug log**: File `debug_arc.log` qua nút Log
- **Config save/load**: `ncplot_config.json` lưu tất cả trạng thái (appearance, toggles, sash, geometry)
- **Full screen mặc định** khi khởi động
- **Sash positions** restore (delay 100ms)
- **Fix pan hướng Y**: Kéo lên = hình lên

### Còn tồn tại
- **Fit View**: Chưa fit đúng chiều ngang — cần debug thêm

### File chính
| File | Mô tả |
|------|-------|
| `main.py` | Entry point |
| `src/parser/types.py` | Point, PathSegment, CoordTransform |
| `src/parser/gcode_parser.py` | Lexer + Parser G00-G04 |
| `src/parser/gcode_generator.py` | PathSegment → G-code text |
| `src/renderer/coordinate_system.py` | Transform XZ → canvas |
| `src/renderer/canvas_renderer.py` | Vẽ line/arc/dwell/tool/point |
| `src/editor/hit_test.py` | Click detection |
| `src/editor/path_editor.py` | Delete, split, extend, convert |
| `src/editor/history_manager.py` | Undo/Redo |
| `src/ui/simulation.py` | Play/pause/step/speed |
| `src/ui/main_window.py` | Main window (~720 dòng) |
| `src/ui/gcode_editor.py` | Editor + line numbers |
| `src/ui/syntax_highlighter.py` | Regex highlighting |
| `samples/test.nc` | File test G-code |
| `ncplot_config.json` | Cấu hình lưu tự động |