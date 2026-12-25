# Chuẩn bám sát cấu trúc & bố cục ảnh tham chiếu

Tài liệu này giúp khóa bố cục 3D sát với ảnh gốc **trước khi** rải chi tiết hay làm ánh sáng phức tạp.

---

## Checklist phân tích ảnh tham chiếu trước khi dựng

1. **Tỷ lệ khung hình (Aspect Ratio):** **Mặc định luôn xuất theo tỉ lệ điện ảnh Cine `2.39:1`** (`1920 × 804` tiêu chuẩn, `3840 × 1608` 4K, `sensor_fit = 'HORIZONTAL'`, `sensor_width = 36.0` — theo **Rule #2** trong [rules.md](rules.md)), chỉ chuyển dọc khi người dùng yêu cầu riêng. Khi ảnh tham chiếu là khung dọc, mở rộng hợp lý hai cánh trái/phải theo quy tắc 1/3 để tạo chiều rộng điện ảnh tự nhiên.
2. **Vị trí & kích thước Hero:** Xác định chủ thể chiếm bao nhiêu % chiều rộng/chiều cao khung hình, đặt ở đường 1/3 nào hay giữa khung, xoay góc yaw/pitch bao nhiêu độ.
3. **Góc máy & tiêu cự:**
   - Góc thấp nhìn ngước lên (tạo cảm giác hùng vĩ/mơ màng) hay ngang tầm mắt / nhìn từ trên?
   - Kiểm tra độ nén phối cảnh để chọn tiêu cự (`35mm–50mm` rộng vừa, `65mm–85mm` chân dung nén nền) và ghi rõ `sensor_fit` + `sensor_width` để tính góc nhìn chuẩn.
4. **Phân lớp chiều sâu (Depth Ladder 4–5 bậc — nâng cấp từ 3 lớp cơ bản để đạt đỉnh bước MIST):**
   - **Bậc 1 — FG Framing (`Mist 0.00–0.15`, đen tuyền):** Vật/đá/hoa/lan can/tán cây ôm sát 2 mép hoặc đáy khung tạo khung viền & bokeh, tuyệt đối không che Hero.
   - **Bậc 2 — Near-MG (`Mist 0.18–0.35`, xám rất đậm):** Đường dẫn mắt (cầu thang, dòng sông, lối đi, bờ đá gần).
   - **Bậc 3 — Hero-MG (`Mist 0.35–0.55`, xám trung đậm):** Chủ thể chính (Hero) + địa hình nâng đỡ. Phải tách bậc xám với lớp ngay sau nó tối thiểu **`+0.15` đến `+0.25`**.
   - **Bậc 4 — Far-MG / BG (`Mist 0.58–0.80`, xám trung → sáng):** Các lớp núi/kiến trúc **chồng lấn so le trái–phải (overlapping stagger)**, tuyệt đối cấm tường phẳng chắn cụt (Rule #4).
   - **Bậc 5 — Far-BG / Horizon (`Mist 0.82–1.00`, trắng sáng):** Đường chân trời, đỉnh núi xa mờ nhất, khe sáng sâu tạo không gian vô tận.
5. **Khoảng thở cho Silhouette & Scale Cues:**
   - Quan sát vùng nền ngay sau lưng Hero (chừa khoảng trời/khe sáng sạch sau lưng Hero, không để mây rối hay cành cây cắt ngang).
   - Luôn bố trí **Scale Cues** (bậc thang, thuyền nhỏ, cửa sổ, đèn lồng, chim bay cắt ngang khoảng sáng giữa các tầng) để mắt cảm nhận ngay quy mô hùng vĩ của cảnh.

---

## Quy trình khóa bố cục & Kiểm chứng CLAY + MIST bắt buộc (Rule #6)
- **Giai đoạn 1 (Layout):** Dựng blockout địa hình + Hero + Camera → render test góc máy mẫu (`preview_01_layout.png`) đối chiếu ngay với ảnh tham chiếu.
- **Giai đoạn 2 (CLAY + MIST Mastery — Trọng tâm cao nhất):**
  - Hoàn thiện đủ 3 tầng chi tiết **Macro (địa hình lớn) → Meso (công trình/bậc thang/thân cây) → Micro (`COL_VFX_Organic` + bụi cây + đá vụn + Scale Cues)**.
  - Kiểm tra **Tiếp đất (grounding `0.0mm`)** và **Tiền cảnh không che chủ thể**.
  - Xuất song song **`01_clay.png`** (AO khe khối, bảo toàn Alpha lá cây/nước) và **`02_mist.png`** (đọc rõ `≥4–5` bậc xám tách bạch; nếu dính tầng phải kéo giãn/thêm hình học 3D thực sự) → **Dừng tại Cổng duyệt #2 (`CLAY + MIST Gate`) chờ người dùng duyệt OK** rồi mới sang **RAW** & **COMP**.

---

## Ghi chú rút kinh nghiệm thực tế
- **Scene `10_Hill_Chair_01` (ghế trên đồi hoa):**
  - Đồi tròn mềm dùng công thức super-gaussian (mũ `~2.55`) cho đỉnh rộng phẳng tự nhiên hơn gaussian thường (vốn dễ quá nhọn).
  - Với khung dọc `2:3`, đặt `sensor_fit = 'HORIZONTAL'`, `sensor_width = 24.0`, `lens = 45mm`, `DOF f/1.9` lấy nét đúng Hero cho tiền cảnh bokeh mịn đẹp ở khoảng cách `~2.4m`.
