# Kế hoạch chi tiết dự án NCPlot

> **Mô tả**: Ứng dụng Desktop Python đọc chương trình G-code tiện CNC, plot đường chạy dao 2D và hỗ trợ edit toolpath.  
> **Thư mục phát triển**: `D:\WORKSPACE\Project\NCPlot`  
> **Tham khảo**: [NCneticNp](https://github.com/NCalu/NCneticNp), [NCViewer](https://ncviewer.com/)

---

## 1. Yêu cầu chức năng

| # | Chức năng | Mô tả | Trạng thái |
|---|-----------|-------|------------|
| F1 | Đọc G-code tiện CNC | Parser hỗ trợ G00-G04, G90/G91, X, Z, Y, I, K, F, P | ✅ Done |
| F2 | Plot 2D | Hiển thị đường chạy dao trên mặt phẳng XZ (mặc định) hoặc XY | ✅ Done |
| F3 | Flip trục | Flip X (đảo dấu X), Flip Z (đảo dấu Z), chỉ đổi góc nhìn | ✅ Done |
| F4 | Chuyển mặt phẳng | Toggle XZ ↔ XY, khi XY: trục Z thay bằng Y, logic giữ nguyên | ✅ Done |
| F5 | Mô phỏng chạy dao | Play, pause, step, speed control, highlight vị trí dao hiện tại | ✅ Done |
| F6 | View All | Vẽ toàn bộ đường chạy dao + Fit View | ✅ Done |
| F7 | Step by Step | Vẽ từng đoạn, tiến/lùi từng bước | ✅ Done |
| F8 | Edit toolpath | Select, delete, split, extend, convert type (rapid ↔ cutting) | ✅ Done |
| F9 | Undo/Redo | Lịch sử thao tác edit | ✅ Done |
| F10 | Đồng bộ G-code | Edit trên plot → cập nhật lại file G-code text (Save) | ✅ Done |

---

## 2. Hệ tọa độ

### 2.1 Mặt phẳng XZ (mặc định - tiện CNC)

| Trục | Hướng |
|------|-------|
| **Z** (ngang) | Trái → Âm (-), Phải → Dương (+) |
| **X** (dọc) | Dưới → Âm (-), Trên → Dương (+) |

### 2.2 Mặt phẳng XY (toggle)

| Trục | Hướng |
|------|-------|
| **Y** (ngang) | Thay thế Z, cùng logic |
| **X** (dọc) | Giữ nguyên |

### 2.3 Flip

- **Flip X**: Nhân -1 giá trị X hiển thị (đảo trên/dưới)
- **Flip Z**: Nhân -1 giá trị Z hiển thị (đảo trái/phải)
- Chỉ thay đổi góc nhìn, không thay đổi dữ liệu gốc

---

## 3. G-code hỗ trợ (Phase 1)

| Mã lệnh | Mô tả | Cách render | Trạng thái |
|---------|-------|-------------|------------|
| **G00** | Chạy dao nhanh (rapid) | Đường nét đứt (dashed), màu xanh lá | ✅ |
| **G01** | Nội suy thẳng (cutting) | Đường nét liền (solid), màu trắng | ✅ |
| **G02** | Nội suy cung tròn CW | Cung tròn hướng CW, màu vàng | ✅ |
| **G03** | Nội suy cung tròn CCW | Cung tròn hướng CCW, màu vàng | ✅ |
| **G04** | Dừng (dwell) | Điểm đánh dấu cam, hiển thị thời gian P | ✅ |
| **G90** | Tọa độ tuyệt đối | Modal | ✅ |
| **G91** | Tọa độ tương đối | Modal | ✅ |
| **X, Z, Y** | Tọa độ đích | - | ✅ |
| **I, K** | Tâm cung tròn (incremental) | - | ✅ |
| **F** | Tốc độ tiến dao | Lưu trong segment | ✅ |
| **P** | Thời gian dừng (G04) | - | ✅ |

---

## 4. Kiến trúc dự án (Python + Tkinter)

```
NCPlot/
├── main.py                    # Entry point, chạy ứng dụng
├── requirements.txt           # Không cần dependencies ngoài (Tkinter built-in)
├── samples/
│   └── test.nc                # File G-code mẫu để test (10 segments)
└── src/
    ├── parser/
    │   ├── types.py           # Data classes: Point, PathSegment, CoordTransform, HistoryState
    │   ├── gcode_parser.py    # G-code lexer & parser → List[PathSegment]
    │   └── gcode_generator.py # List[PathSegment] → G-code text
    ├── renderer/
    │   ├── coordinate_system.py # Transform, flip, zoom, pan, XZ ↔ XY, fit_view
    │   └── canvas_renderer.py   # Vẽ line/arc/dwell/tool lên Tkinter Canvas
    ├── editor/
    │   ├── hit_test.py         # Click detection trên segment (line + arc)
    │   ├── path_editor.py      # Edit operations (delete, split, extend, convert type)
    │   └── history_manager.py  # Undo/Redo stack (max 100 states)
    └── ui/
        ├── main_window.py      # Cửa sổ chính: menu, toolbar, canvas, statusbar, context menu
        └── simulation.py       # Simulation engine: play, pause, step, speed control
```

---

## 5. Data Flow

```
┌──────────────┐      parse      ┌──────────────┐
│   G-code     │ ──────────────→ │ PathSegment[] │
│   (text)     │                 │               │
└──────────────┘                 └───────┬───────┘
       ▲                                │
       │        generate                │ edit ops
       │ ────────────────────────────── │ (delete, split,
       │                               │  extend, convert)
       │                               ▼
       │                      ┌──────────────────┐
       └──────────────────────│  HistoryManager  │
                              │  (undo/redo)     │
                              └──────────────────┘
```

1. **Parser** đọc text G-code → tạo `List[PathSegment]`
2. **Renderer** vẽ `PathSegment[]` lên Tkinter Canvas 2D
3. **Editor** sửa `PathSegment[]` qua HistoryManager (undo/redo)
4. **Generator** xuất ngược `PathSegment[]` → text G-code, đồng bộ save ra file

---

## 6. Kiểu dữ liệu (Python dataclasses)

```python
# types.py

@dataclass
class Point:
    x: float = 0.0
    z: float = 0.0
    y: Optional[float] = None  # dùng khi ở chế độ XY

@dataclass
class PathSegment:
    id: str              # UUID unique
    type: str            # 'rapid' | 'cutting' | 'arc-cw' | 'arc-ccw' | 'dwell'
    start: Point
    end: Point
    center: Optional[Point] = None   # cho G02/G03 (tâm cung tròn)
    radius: Optional[float] = None
    dwell_time: Optional[float] = None  # cho G04 (seconds)
    feed_rate: Optional[float] = None
    raw_line: str = ''        # giữ text gốc để tham chiếu
    line_number: int = 0      # số dòng trong file gốc

@dataclass
class CoordTransform:
    offset_x: float = 0.0     # pan offset horizontal (pixels)
    offset_y: float = 0.0     # pan offset vertical (pixels)
    scale: float = 1.0        # zoom scale (pixels per mm)
    flip_x: bool = False      # negate X when True
    flip_z: bool = False      # negate Z when True
    plane_xy: bool = False    # True = use Y instead of Z

@dataclass
class HistoryState:
    segments: list            # list of PathSegment copies
    description: str = ''
```

---

## 7. Giao diện (Tkinter Desktop)

```
┌──────────────────────────────────────────────────────────┐
│ File  Edit  View  Simulation                             │  ← Menu bar
├──────────────────────────────────────────────────────────┤
│ [✓ Flip X] [✓ Flip Z] [✓ XZ/XY] | [View] [Select]      │  ← Toolbar
│ ▶ ⏮ ⏭ ⏹ | Speed: [────●────] 2.0x | [Fit View]        │
├──────────────────────────────────────────────────────────┤
│                                                          │
│                  Tkinter Canvas                           │
│              (Plot đường chạy dao 2D)                     │
│              Background: #1e1e1e (dark)                   │
│                                                          │
│         ┌── + ── (tool position - red)                   │
│                                                          │
├──────────────────────────────────────────────────────────┤
│ Ready - samples/test.nc | 10 segments | 2 selected       │  ← Status bar
└──────────────────────────────────────────────────────────┘
```

### Chế độ hiển thị

| Mode | Phím tắt | Mô tả |
|------|---------|-------|
| **View** | `V` | Mặc định: pan (drag), zoom (scroll), mô phỏng |
| **Select** | `S` | Click chọn segment, Ctrl+Click multi-select, context menu |
| **Measure** | `M` | (Future) Đo khoảng cách giữa 2 điểm |

---

## 8. Chi tiết các thao tác Edit

| Thao tác | Mô tả | UX |
|----------|-------|----|
| **Select** | Click vào segment → highlight màu xanh da trời | Chuột trái click (Select mode) |
| **Multi-Select** | Chọn nhiều segment | Ctrl + Click |
| **Deselect** | Bỏ chọn | Click vùng trống hoặc Esc |
| **Delete** | Xóa segment(s) đã chọn | Phím Delete hoặc context menu |
| **Split** | Tách segment tại điểm click thành 2 | Chuột phải → "Split Here" |
| **Convert Type** | Đổi G00 ↔ G01 | Menu Edit hoặc context menu |
| **Undo/Redo** | Quay lại / làm lại thao tác | Ctrl+Z / Ctrl+Y |
| **Select All** | Chọn tất cả segment | Ctrl+A |

### Context Menu (chuột phải)

```
┌─────────────────────────┐
│ Delete                  │
│ Split Here              │
│ ─────────────────────── │
│ Convert to Rapid (G00)  │
│ Convert to Cutting (G01)│
│ ─────────────────────── │
│ Select All              │
│ Deselect All            │
└─────────────────────────┘
```

---

## 9. Công nghệ sử dụng

| Tầng | Công nghệ | Lý do |
|------|-----------|-------|
| Application Framework | Python Desktop App | Đơn giản, Python cơ bản |
| Ngôn ngữ | **Python 3.10+** | Dễ học, cú pháp rõ ràng |
| GUI | **Tkinter** (built-in) | Có sẵn trong Python, nhẹ, không cần cài thêm |
| Render đồ họa | **Tkinter Canvas** | Vẽ line, arc, oval dễ dàng |
| Data classes | `dataclasses` | Type-safe, auto `__init__` |
| UUID | `uuid.uuid4()` | ID unique cho mỗi segment |

---

## 10. Kế hoạch triển khai (đã hoàn thành)

| # | Bước | Nội dung | Trạng thái |
|---|------|----------|------------|
| 1 | **Khởi tạo project** | Cấu trúc thư mục, types.py, requirements.txt, samples/test.nc | ✅ |
| 2 | **G-code Parser** | Lexer + Parser: G00-G04, G90/G91, X,Z,Y,I,K,F,P → List[PathSegment] | ✅ |
| 3 | **G-code Generator** | List[PathSegment] → G-code text (xuất file) | ✅ |
| 4 | **Canvas Renderer** | Hệ tọa độ XZ, vẽ line/arc/dwell/tool, zoom/pan, fit view | ✅ |
| 5 | **Flip & Plane Toggle** | Checkbox Flip X, Flip Z, XZ ↔ XY | ✅ |
| 6 | **Simulation Engine** | Play, pause, step, speed slider (0.1x–10x), highlight tool position | ✅ |
| 7 | **UI hoàn chỉnh** | Menu bar, toolbar, canvas, status bar, context menu, keyboard shortcuts | ✅ |
| 8 | **Selection & Hit Test** | Click chọn segment, highlight, Ctrl+Click multi-select | ✅ |
| 9 | **Edit Operations** | Delete, split, extend, convert type (rapid ↔ cutting) | ✅ |
| 10 | **History Manager** | Undo/Redo stack (Ctrl+Z / Ctrl+Y, max 100 states) | ✅ |
| 11 | **G-code Sync** | Edit trên plot → File > Save cập nhật file G-code | ✅ |
| 12 | **Test & hoàn thiện** | Test với file `samples/test.nc`, parser verified OK | ✅ |

---

## 11. Render specification

### G00 - Rapid (nét đứt)
- Màu: `#00FF00` (xanh lá)
- Kiểu: dashed line `(8, 4)`
- Độ dày: 1px

### G01 - Cutting (nét liền)
- Màu: `#FFFFFF` (trắng, mặc định)
- Kiểu: solid line
- Độ dày: 2px

### G02/G03 - Arc
- Màu: `#FFFF00` (vàng)
- Kiểu: solid line
- Độ dày: 2px

### G04 - Dwell
- Ký hiệu: vòng tròn nhỏ tại vị trí
- Màu: `#FF8800` (cam)
- Bán kính: 4px

### Tool Position
- Ký hiệu: vòng tròn + crosshair
- Màu: `#FF0000` (đỏ)
- Bán kính: 6px

### Highlight (selected)
- Màu: `#00BFFF` (xanh da trời sáng)
- Độ dày: 3px

### Grid & Background
- Background: `#1e1e1e` (dark)
- Grid axis: `#666666`
- Grid lines: `#333333`

---

## 12. Phím tắt

| Phím tắt | Chức năng |
|----------|-----------|
| `Ctrl+O` | Mở file G-code |
| `Ctrl+S` | Lưu file G-code |
| `Ctrl+Z` | Undo |
| `Ctrl+Y` | Redo |
| `Ctrl+A` | Chọn tất cả segment |
| `Delete` | Xóa segment(s) đã chọn |
| `Esc` | Bỏ chọn tất cả |
| `V` | Chuyển sang chế độ View |
| `S` | Chuyển sang chế độ Select |
| `F` | Fit View (tự động căn khung nhìn) |
| `Space` | Play / Pause mô phỏng |
| `←` | Step backward |
| `→` | Step forward |
| `Scroll` | Zoom in/out |
| `Kéo chuột` | Pan (trong chế độ View) |

---

## 13. Cách chạy

```bash
cd D:\WORKSPACE\Project\NCPlot
python main.py

# Hoặc mở file G-code trực tiếp:
python main.py samples/test.nc
```

---

## 14. Hướng phát triển tương lai (Future)

| # | Tính năng | Mô tả |
|---|-----------|-------|
| 1 | **Measure Mode** | Đo khoảng cách giữa 2 điểm trên plot |
| 2 | **Drag endpoint** | Kéo endpoint để chỉnh sửa trực tiếp |
| 3 | **Nhiều layer** | Hỗ trợ mở nhiều file G-code cùng lúc |
| 4 | **3D View** | Hiển thị đường chạy dao 3D |
| 5 | **Cycle time** | Tính toán thời gian gia công |
| 6 | **Syntax highlight** | Highlight lỗi G-code trong text view |

---

*Tài liệu cập nhật: 07/12/2026 — Phiên bản Python + Tkinter*