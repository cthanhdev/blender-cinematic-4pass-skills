# Chuẩn bám sát cấu trúc & bố cục ảnh tham chiếu

Tài liệu này giúp khóa bố cục 3D sát với ảnh gốc **trước khi** rải chi tiết hay làm ánh sáng phức tạp.

---

## Checklist phân tích ảnh tham chiếu trước khi dựng

1. **Tỷ lệ khung hình (Aspect Ratio):** **Mặc định luôn xuất theo tỉ lệ điện ảnh Cine `2.39:1`** (`1920 × 804` tiêu chuẩn, `3840 × 1608` 4K, `sensor_fit = 'HORIZONTAL'`, `sensor_width = 36.0` — theo **Rule #2** trong [rules.md](rules.md)), chỉ chuyển dọc khi người dùng yêu cầu riêng. Khi ảnh tham chiếu là khung dọc, mở rộng hợp lý hai cánh trái/phải theo quy tắc 1/3 để tạo chiều rộng điện ảnh tự nhiên.
2. **Vị trí & kích thước Hero:** Xác định chủ thể chiếm bao nhiêu % chiều rộng/chiều cao khung hình, đặt ở đường 1/3 nào hay giữa khung, xoay góc yaw/pitch bao nhiêu độ.
3. **Góc máy & tiêu cự:**
   - Góc thấp nhìn ngước lên (tạo cảm giác hùng vĩ/mơ màng) hay ngang tầm mắt / nhìn từ trên?
   - Kiểm tra độ nén phối cảnh để chọn tiêu cự (`35mm–50mm` rộng vừa, `65mm–85mm` chân dung nén nền) và ghi rõ `sensor_fit` + `sensor_width` để tính góc nhìn chuẩn.
4. **Phân lớp chiều sâu (Depth Ladder 4–5 bậc — tách Clarity cho Hero & chống Void Horizon):**
   - **Bậc 1 — FG Framing (`Mist 0.00–0.15`, đen tuyền):** Vật/đá/hoa/lan can/tán cây ôm sát 2 mép hoặc đáy khung tạo khung viền & bokeh, tuyệt đối không che Hero. **Chống Edge Tension / Tangent:** Cấm cắt lửng lơ ban công/tòa nhà hiện đại ngay sát mép trái/phải khung gây chật chội và lệch ngôn ngữ kiến trúc (đẩy lùi xa vào sương hoặc thay bằng viền đá/kết cấu vỡ tự nhiên).
   - **Bậc 2 — Near-MG (`Mist 0.16–0.28`, xám rất đậm):** Đường dẫn mắt (cầu thang, dòng sông, lối đi, bờ đá gần, tảng bê tông vỡ chìm nửa nước dưới chân nhân vật).
   - **Bậc 3 — Hero-MG (`Mist 0.25–0.38`, xám đậm rõ nét — ưu tiên Clarity):** Chủ thể chính (Hero) + địa hình nâng đỡ. Phải tách bậc xám rõ khỏi vòm/kiến trúc ngay sau nó tối thiểu **`+0.15` đến `+0.25`** để Compositor không phủ mờ Hero y hệt hậu cảnh!
   - **Bậc 4 — MG-Back / Far-MG (`Mist 0.50–0.72`, xám trung → sáng):** Vòm bao, tòa nhà phế tích, các lớp núi/kiến trúc **chồng lấn so le trái–phải (overlapping stagger)**, tuyệt đối cấm tường phẳng chắn cụt (Rule #4).
   - **Bậc 5 — Far-BG / Horizon (`Mist 0.80–0.95`, xám rất sáng — KHÔNG trắng rỗng `1.000`):** Bắt buộc có **2–3 lớp silhouette cực mờ ở xa** (đồi thấp, cầu cạn đổ nát, cụm cao ốc hoang phế) mở rộng thế giới ra hàng cây số, tránh cảm giác sa bàn (diorama) trôi nổi.
5. **Khoảng thở cho Silhouette, Chống Miniature Effect & Micro-Storytelling:**
   - Quan sát vùng nền ngay sau lưng Hero (chừa khoảng trời/khe sáng sạch sau lưng Hero, không để mây rối hay cành cây cắt ngang).
   - **Tỷ lệ thực & Anti-Miniature:** Kích thước lá dương xỉ, tán cây, dây leo phải tuân theo chiều cao nhân vật `1.75 m` (lá quá to sẽ làm công trình `30–40 m` trông như mô hình thu nhỏ).
   - **Scale Cues & Directional Flocking:** Bậc thang, thuyền, cửa sổ, nhân vật đứng trên **bệ đá/bê tông vỡ chìm nửa nước + vòng gợn sóng mảnh** (không đứng trần lên mặt gương phẳng); **đàn chim gom thành 1–2 cụm có hướng bay rõ** xuyên khoảng trống dẫn mắt về Hero (cấm rải đều như confetti hay dính viền vòm/ngọn cây); dây cáp treo có **độ chùng bất đối xứng + ngàm/móc sắt gỉ ở 2 đầu neo + sợi đứt bay gió**.

---

## Chuẩn Độ Sai Lệch Tự Nhiên (`Organic Variance Profiles`) & Kết Hợp Lớp Bề Mặt

Để bối cảnh có chiều sâu thực sự (không đều tăm tắp, không lộ cảm giác lắp ghép hay chỉ xoay X/Y/Z cứng), bắt buộc áp dụng các hồ sơ sai lệch trong `scripts/blender_model_mixer.py` và khớp biến dạng trong `scripts/blender_model_articulation.py`:

| Nhóm vật thể | Profile | Chôn chân (`embed_ratio`) | Nghiêng (`Pitch/Roll`) | Xoay (`Yaw`) | Nhịp cụm & Biến dạng |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **Đá / Vách / Phế tích** | `ROCK` | `15%–45%` chiều cao | `±6°–18°` | `0°–360°` | Cụm **1 Lớn + 2–3 Trung + 5–8 Nhỏ** + `add_rock_shape_variation` (World `DISPLACE`) |
| **Kiến trúc cổ / Bậc thang / Cột** | `ARCH_AGED` | `0%–3%` (lún nhẹ `1–4 cm`) | `±0.8°–2.5°` | `±1°–3.5°` | Giữ vững kết cấu, dùng `Lattice` uốn võng mái/tường cổ nếu cần |
| **Thực vật (Cây / Hoa / Cỏ / Rễ)** | `FOLIAGE` | `2%–8%` | `±5°–14°` | `0°–360°` | Trộn hoa+cỏ+lá thành **1 lớp phủ 3D (`NG_Composite_Surface_Mix`)**; dùng **khớp xương `Armature`** / **`Curve`** bẻ cành & rễ đa góc |
| **Xà bần / Đá dăm / Lá rụng** | `DEBRIS` | `10%–35%` | `±15°–35°` | `0°–360°` | Tập trung ở biên tiếp giáp chân tường/đá (`Geometry Proximity`) |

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
