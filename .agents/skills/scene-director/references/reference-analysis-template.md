# Reference Analysis Template

Điền ngắn gọn mẫu này **TRƯỚC khi gọi lệnh dựng cảnh trong Blender MCP** mỗi khi có ảnh tham chiếu.

```markdown
## Reference Analysis: [Tên Scene / Dự án]

**Ảnh tham chiếu:** [đường dẫn hoặc mô tả ảnh]
**File hiện có:** [đường dẫn .blend hoặc "scene mới"]
**Tỉ lệ khung hình:** Cine 2.39:1 (`1920×804`, `sensor_width=36mm`) *(hoặc tỷ lệ riêng nếu người dùng yêu cầu)*
**Mục tiêu bám sát:** [sát bố cục + mood / nâng cấp tại chỗ / lấy cảm hứng]

---

### 1. Chủ thể, Mật Độ CLAY & Thang Chiều Sâu 5 Bậc (MIST Depth Ladder — Trọng tâm tối đa)
- **Bậc 1 — FG Framing (`Mist 0.00–0.15`, đen tuyền):** [vật/đá/hoa/lan can/tán cây ôm mép tạo khung viền, không che Hero]
- **Bậc 2 — Near-MG (`Mist 0.18–0.35`, xám rất đậm):** [đường dẫn mắt: cầu thang, dòng sông, lối đi, bờ đá gần]
- **Bậc 3 — Hero-MG (`Mist 0.35–0.55`, xám trung đậm):** [chủ thể chính, vị trí đường 1/3, hướng xoay yaw/pitch, chiếm ~% khung]
- **Bậc 4 — Far-MG / BG (`Mist 0.58–0.80`, xám trung → sáng):** [các lớp núi/kiến trúc xếp so le trái–phải, không tường cụt Rule #4]
- **Bậc 5 — Far-BG / Horizon (`Mist 0.82–1.00`, trắng sáng):** [đỉnh núi xa mờ nhất, khe sáng sâu, bầu trời]
- **Khoảng thở Silhouette & Scale Cues (CLAY):** [vùng nền sạch tách bậc ≥ `+0.15` sau lưng Hero; vật chuẩn tỷ lệ người: bậc thang, thuyền, cửa, chim bay; kế hoạch chi tiết Macro / Meso / Micro + `COL_VFX_Organic`]

### 2. Camera & Thông Số MIST Dự Kiến (Khóa đầu tiên)
- **Góc máy:** [thấp ngước lên / ngang tầm mắt / 3/4 / nhìn từ trên]
- **Tiêu cự ước lượng:** [24–28mm rộng / 35–50mm tự nhiên / 65–85mm nén nền]
- **DoF:** [sâu rõ toàn cảnh / nông bokeh tiền cảnh, focus vào `EMPTY_CamTarget_*`]
- **Mist Pass dự kiến:** `Start ≈ [X]m`, `Depth ≈ [Y]m`, `Falloff = [QUADRATIC / LINEAR]`, `Clip = [start..end]`
- **Kế hoạch đặt:** `CAM_[Shot]_Hero` + `EMPTY_CamTarget_[Hero]`

### 3. Ánh Sáng (RAW — Max Hay Playbook) & Khí Quyển Hậu Kỳ (COMP Phi Phá Hủy)
- **Mood:** [Sunny Day / Golden Hour / Overcast / Dramatic / Dark Neon]
- **Key Light (`80–99%`):** [hướng nắng bên hông / chéo trên-trái / ngược sáng — KHÔNG sau lưng camera, độ cứng Angle/Radius, nhiệt độ màu]
- **Shadow Blockers / 3D Vignette:** [vật chắn ngoài khung hình để gom mắt vào Hero]
- **RAW Volumetrics (chỉ cục bộ cho god-rays nếu cần):** [Bounding-Box `Volume Scatter` cực nhẹ hoặc `VOL_*Beam`, `Anisotropy ~0.7–0.85`, `Volume Bounces = 2`]
- **COMP Fog Cards / VDB Wisps & Mist Haze:** [vị trí khe tách tầng đặt Fog Cards `visible_shadow=False` (sau Hero / trên mặt sông...); màu tint sương Mist theo ánh sáng thực — cấm trắng bệt; mức Glare/Grading]
- **Sky / Bounce:** [HDRI clamp nắng / Image-Plane Sky khớp hướng nắng / Fake Bounce ở vùng đón nắng]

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
