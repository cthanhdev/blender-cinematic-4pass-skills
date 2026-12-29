---
name: blender-cinematography
description: >-
  Thiết lập máy quay điện ảnh, khóa bố cục và góc máy khớp ảnh tham chiếu trong Blender
  qua `blender_blender` MCP. Kích hoạt khi tạo/chỉnh camera, chọn tiêu cự (focal length),
  cấu hình tỉ lệ Cine 2.39:1 (Rule #2), phân lớp FG/MG/BG, Depth of Field (DoF) hoặc
  chuyển động máy quay (orbit, dolly, crane).
---

# Blender Cinematography — Máy Quay & Bố Cục Điện Ảnh

> **Quy tắc gốc bắt buộc:** Luôn tuân thủ **Rule #2, Rule #4, Rule #6** (`Memory/rules.md`), checklist bố cục trong `Memory/reference-structure.md` và thang chiều sâu 5 bậc trong `Memory/reference-4pass.md`.

## Quy chuẩn mặc định của Workspace

- **Tỉ lệ khung hình mặc định (Cine `2.39:1`):**
  - Preview / duyệt nhanh: `1434 × 600`
  - Final chuẩn: **`1920 × 804`**
  - Final 4K: **`3840 × 1608`**
  - Luôn đặt `sensor_fit = 'HORIZONTAL'`, `sensor_width = 36.0` (full-frame ngang).
  - *Không dùng khung dọc* trừ khi người dùng yêu cầu rõ trong phiên đó. Nếu ảnh tham chiếu là khung dọc, mở rộng hợp lý hai cánh trái/phải theo quy tắc 1/3.
- **Đặt tên & Collection:**
  - Collection: `COL_Cameras`
  - Camera: `CAM_[Shot]_[Angle]` (ví dụ `CAM_Hero_Main`, `CAM_Layout_Check`)
  - Điểm ngắm / lấy nét: `EMPTY_CamTarget_[Subject]` (dùng constraint `TRACK_TO` với `-Z` track, `Y` up)

## Chọn tiêu cự có chủ đích (KHÔNG mặc định 50mm cho mọi shot)

| Ý đồ khung hình | Tiêu cự (Full-Frame 36mm) | Ghi chú bố cục |
| :--- | :---: | :--- |
| Toàn cảnh rộng, hùng vĩ, kiến trúc/đường phố sâu | `24–32mm` | Cẩn thận méo phối cảnh sát mép trái/phải |
| Kể chuyện tự nhiên, cảnh môi trường cân bằng | `35–50mm` | Dễ giữ tỷ lệ người–cảnh chân thực |
| Chân dung Hero, nén hậu cảnh gần lại, bokeh tiền cảnh mượt | `65–85mm` | Rất hợp cảnh đồi hoa / đường phố Nhật |
| Kịch tính, nén không gian mạnh (mặt trời/núi lớn sau lưng) | `100–150mm+` | Cần lùi camera xa, tránh vật tiền cảnh che kín |

## Quy trình khóa góc máy (Pha 3)

1. Tạo `EMPTY_CamTarget_[Hero]` đặt đúng tâm vùng trọng tâm chủ thể (không đặt bừa ở gốc tọa độ).
2. Tạo `CAM_[Shot]_Hero`, gắn `TRACK_TO` vào `EMPTY_CamTarget_[Hero]`, khóa `2.39:1` + `sensor_width = 36.0` + tiêu cự khớp độ nén phối cảnh ảnh mẫu. **Khóa `clip_start / clip_end` gọn sát phạm vi cảnh** và bật `camera.data.show_mist = True` để chuẩn bị trực tiếp cho bước **MIST** ở Pha 4.
3. Kiểm tra 6 điểm bố cục & chiều sâu:
   - **Silhouette Hero sạch:** Có khoảng thở nền sạch ngay sau lưng chủ thể (tách bậc MIST tối thiểu `+0.15` với lớp ngay sau).
   - **Thang chiều sâu 4–5 bậc (Depth Ladder):** Bố trí rõ **FG Framing → Near-MG → Hero-MG → Far-MG/BG (xếp chồng so le trái–phải) → Far-BG/Horizon**.
   - **Leading Lines & Scale Cues:** Đường dẫn mắt (sông, cầu thang, lối đi) hướng về Hero; chừa vị trí cho vật chuẩn tỷ lệ người (thuyền, bậc thang, chim bay).
   - **Headroom / Lead room:** Chừa khoảng trống hợp lý theo hướng nhìn/di chuyển của nhân vật.
   - **Đường chân trời & Tránh tangent:** Thẳng (trừ Dutch angle chủ đích); không để cột, đường chân trời hay cành cây cắt ngang sát đỉnh đầu/vai Hero.
   - **Không có tấm chắn cụt chiều sâu (Rule #4):** Mọi hành lang, hai cánh bên và ô cửa sổ có chiều sâu trước camera phải kết thúc bằng **lặp kiến trúc** (cột/vòm/kệ sách kéo dài), **không gian nối tiếp**, hoặc **cảnh quan hậu cảnh nhiều tầng** — tuyệt đối không chặn bằng tường phẳng hay tấm phát sáng trống.
4. Cấu hình **DoF** (chuẩn `v3.0` mặc định cho `cinematic_backlit`): gắn `dof.focus_object = EMPTY_CamTarget_[Hero]` (hoặc `focus_distance`), chọn **`aperture_fstop = 1.6`** (`1.6–2.0`) cho lá tối tiền cảnh bokeh tạo khung 3D tự nhiên thay thế vignette hậu kỳ (`5.6–11` chỉ khi người dùng yêu cầu toàn cảnh sắc nét).
5. Chụp kiểm tra bằng `render_viewport_to_path` (`preview_01_layout.png`) và mở xem bằng `read_file` để khóa bố cục trước khi rải chi tiết.

## Chuyển động máy quay (nếu làm video/animation)
- Animate cả `CAM_*` và `EMPTY_CamTarget_*` (ưu tiên đường cong mượt ease-in/out; không đổi FOV đột ngột).
- Luôn kiểm tra framing ở 3 mốc: khung đầu, khung giữa, khung cuối.
- Preview chuyển động bằng **EEVEE**, tắt Motion Blur khi kiểm tra layout.
