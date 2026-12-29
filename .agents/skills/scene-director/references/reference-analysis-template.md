# Reference Analysis Template

Điền ngắn gọn mẫu này **TRƯỚC khi gọi lệnh dựng cảnh trong Blender MCP** mỗi khi có ảnh tham chiếu.

```markdown
## Reference Analysis: [Tên Scene / Dự án]

**Ảnh tham chiếu:** [đường dẫn hoặc mô tả ảnh]
**File hiện có:** [đường dẫn .blend hoặc "scene mới"]
**Tỉ lệ khung hình:** Cine 2.39:1 (`1920×804`, `sensor_width=36mm`) *(hoặc tỷ lệ riêng nếu người dùng yêu cầu)*
**Mục tiêu bám sát:** [sát bố cục + mood / nâng cấp tại chỗ / lấy cảm hứng]

---

### 1. Chủ thể, Tổ Hợp Kiến Trúc CLAY & Thang Chiều Sâu 5 Bậc (MIST Depth Ladder — Trọng tâm tối đa)
- **Bậc 1 — FG Framing (`Mist 0.00–0.15`, đen tuyền):** [vật/đá/hoa/lan can/tán cây ôm mép tạo khung viền, không che Hero]
- **Bậc 2 — Near-MG (`Mist 0.16–0.28`, xám rất đậm):** [đường dẫn mắt: cầu thang, dòng sông, lối đi, bờ đá gần, nhân vật Scale Cue]
- **Bậc 3 — Hero-MG (`Mist 0.25–0.38`, xám đậm rõ nét — Ưu tiên Clarity):** [chủ thể chính, vị trí đường 1/3, hướng xoay yaw/pitch, chiếm ~% khung, tách bậc ≥ `+0.15` khỏi lớp sau]
- **Bậc 4 — MG-Back / Far-MG (`Mist 0.50–0.72`, xám trung → sáng):** [các lớp kiến trúc/vòm/núi xếp chồng sub-layer so le trái–phải, không tường cụt Rule #4]
- **Bậc 5 — Far-BG / Horizon (`Mist 0.80–0.95`, xám rất sáng — CẤM nền trắng rỗng `1.000`):** [2–3 lớp silhouette cực mờ phủ kín đường chân trời; `1.000` chỉ nằm ở khoảng trời mở phía trên đỉnh núi/kiến trúc xa]
- **Kế hoạch Tổ hợp CLAY & Scale Cues:** [cách kết hợp 2–5 module thành kiến trúc mới (cấm đặt 1 model đơn); vật chuẩn tỷ lệ người `1.75 m`; kế hoạch Macro / Meso / Micro + `COL_VFX_Organic`]

### 2. Camera & Thông Số MIST Dự Kiến (Khóa đầu tiên)
- **Góc máy:** [thấp ngước lên / ngang tầm mắt / 3/4 / nhìn từ trên]
- **Tiêu cự ước lượng:** [24–32mm rộng / 35–50mm tự nhiên / 65–85mm nén nền / 100–150mm+ kịch tính]
- **DoF:** [sâu rõ toàn cảnh / nông bokeh tiền cảnh, focus vào `EMPTY_CamTarget_*`]
- **Mist Pass dự kiến:** `Start ≈ [X]m`, `Depth ≈ [Y]m`, `Falloff = [INVERSE_QUADRATIC (>150m) / QUADRATIC / LINEAR]`, `Clip = [start..end]`
- **Kế hoạch đặt:** `CAM_[Shot]_Hero` + `EMPTY_CamTarget_[Hero]`

### 3. Ánh Sáng (RAW — High-Contrast Soft Luminous Rule #9 & `reference-lighting.md v2.3`) & COMP (`COMP_04_ATMOSPHERIC_MASTER`)
- **Mood & Gu ánh sáng:** [Mặc định: High-Contrast Soft Luminous & Crystal Clarity — KHÔNG film-look / hoặc preset Backlit Dappled-Sun mục 4F]
- **Key Light (`80–99%`):** [hướng nắng bên hông / chéo trên-trái / ngược sáng — KHÔNG sau lưng camera, Angle mềm `1.8°–3.5°`, hoặc Split `LGT_Key_DappledSun` (`SPOT 35°–42° ~5000K`) vs `LGT_Back_HazeShaft + GOBO_Canopy_Shafts`; Warm Focal Pool `4200–5000K` vs bóng râm lạnh `7500K+`]
- **Shadow Blockers / 3D Vignette:** [vật chắn ngoài khung hình / lá tối tiền cảnh `DoF f/1.6–2.4` để gom mắt vào Hero]
- **RAW Volumetrics (chỉ cục bộ cho god-rays nếu cần):** [Bounding-Box `Volume Scatter` cực nhẹ hoặc `VOL_*Beam`, `Anisotropy ~0.70–0.82`, `Volume Bounces = 8–16`, `volume_biased = False`]
- **COMP `COMP_04_ATMOSPHERIC_MASTER` (6 Module + 19 Socket + `VL_CleanPasses`):** [chọn `preset="clean"` hoặc `"cinematic_backlit"` (`Streaks`, `Sun-Wash Blur`, `SCREEN` Flare mờ, Color Filter); vị trí 2–4 khe Fog Cards `visible_shadow=False`; màu Mist chỉ áp `Mist > 0.25`; Sky Mask độc lập; AO `8–15%`; `ENABLE_VIGNETTE=0`]
- **Sky / Bounce:** [HDRI đồng bộ `Sun Position` / Image-Plane Sky khớp hướng nắng / Fake Bounce ở vùng đón nắng]

### 4. Bảng Màu (Tỷ lệ vàng 70–80% chủ đạo : ≤25% điểm nhấn)
| Vai trò | Mã Hex ước lượng | Ghi chú vật liệu / vùng áp dụng |
| :--- | :--- | :--- |
| Màu chủ đạo (70–80%) | `#` | |
| Trung tính / bóng râm mát | `#` | |
| Điểm nhấn (≤25%) | `#` | |
| Da / gỗ / đá / bê tông | `#` | |
| Bầu trời / ánh sáng môi trường | `#` | |

### 5. Danh Sách Asset Cần Có (Kiểm tra `Model\_Asset_Catalog\` trước)
- [ ] [Asset 1 — Hero] → *Tra `_Asset_Catalog\` / tải Fab hoặc Poly Haven / tinh chỉnh PBR*
- [ ] [Asset 2 — MG/BG]
- [ ] [Asset 3 — Vegetation / Decal / PBR]

### 6. Khoảng Trống So Với Scene Hiện Tại *(chỉ điền khi nâng cấp `.blend` có sẵn)*
| Hạng mục | Ảnh tham chiếu | Hiện trạng | Ưu tiên |
| :--- | :--- | :--- | :---: |
| | | | P0/P1/P2 |
```

## Quy tắc sử dụng
- **Không bỏ qua** dù người dùng nói "làm nhanh" — giữ ngắn gọn, đi thẳng vào thông số thực dụng.
- Bắt buộc có **bảng màu hex**, **Thang chiều sâu 5 bậc (Depth Ladder cho MIST)** và **kế hoạch 3 tầng CLAY + Scale Cues** để đảm bảo 2 bước trọng tâm nhất đạt chất lượng tối đa ngay từ đầu.
