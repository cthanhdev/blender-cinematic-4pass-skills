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

### 3. Ánh Sáng (Chuẩn Thống Nhất `Memory/reference-lighting.md v3.0`) & COMP (`COMP_04_ATMOSPHERIC_MASTER`)
- **Mood & Gu ánh sáng:** [Chuẩn thống nhất `v3.0`: `Cinematic Backlit Dappled-Sun + Optical FX` — bóng xanh-ngọc sâu, focal pool ấm-ngà Hero, god-rays ngược sáng, không film-look]
- **Rig ánh sáng (`apply_unified_backlit_lighting`, `scene_scale = ...`):** [World `(0.12, 0.20, 0.24)×0.22`, `LGT_Key_DappledSun` (`SPOT 38°`, không gobo), `LGT_Back_HazeShaft` (`1.25×` + `GOBO_Canopy_Shafts`), `LGT_Bounce_Cool` (`0.273%` Key)]
- **Shadow Blockers / 3D Vignette:** [lá tối tiền cảnh `DoF f/1.6` tạo khung mờ 3D tự nhiên]
- **RAW Volumetrics:** [`VOL_Atmosphere_Box` (`Density = 0.030/s`, `Anisotropy 0.80`, `Volume Bounces = 8–16`, `volume_biased = False`)]
- **COMP `COMP_04_ATMOSPHERIC_MASTER` (6 Module + 19 Socket + `VL_CleanPasses`):** [mặc định **`preset="cinematic_backlit"`** (`ENABLE_MIST=0` & `ENABLE_AO=0` khi có 3D volume box; `Streaks` → `Fog Glow` → `Sun-Wash Blur` → `SCREEN` bokeh flare TRƯỚC Color Filter `Lift/Gamma/Gain`); **`ENABLE_VIGNETTE=0`**]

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
