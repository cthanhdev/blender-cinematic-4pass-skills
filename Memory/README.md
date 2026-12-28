# Blender Memory — Thư viện Quy tắc & Phong cách Tham chiếu

Thư mục `Memory\` lưu lại **các quy tắc làm việc, tiêu chuẩn bám sát ảnh tham chiếu và những bài học tốt nhất** do người dùng yêu cầu ghi nhớ. Mục đích là để mọi phiên dựng 3D Blender sau này đọc lại đây và tái tạo sát nhất về:

1. **Cấu trúc / bố cục** của ảnh tham chiếu
2. **Ánh sáng / mood** của ảnh tham chiếu
3. **Model / vật liệu** của ảnh tham chiếu

---

## Danh sách file trong `Memory\`

| File | Mục đích |
| :--- | :--- |
| [rules.md](rules.md) | Các quy tắc bắt buộc (**Rule #1**: (1) tái sử dụng `Model\` và tìm/tải `Fab`/`Poly Haven` → (2b) `Sketchfab`/`BlenderKit` → (3) kitbash nhiều model → (4) tự nặn cuối cùng + Cổng duyệt #1; **Rule #2**: Cine `2.39:1`; **Rule #3**: tra cứu ảnh & tự động cập nhật `Model\_Asset_Catalog\`; **Rule #4**: cấm tấm chắn cụt chiều sâu / nền trắng rỗng; **Rule #5**: phá lắp ghép & bắt buộc Multi-Material/Multi-Texture Layering; **Rule #6**: quy trình 4-Pass `CLAY → MIST → RAW → COMP`, CLAY Compound Kitbashing + Multi-Layer Depth, MIST 5 bậc, Cổng duyệt #2, `COMP_04_ATMOSPHERIC_MASTER` 6 module & Breakdown 2×2; **Rule #7**: Fallback tạo ảnh qua Antigravity Browser → Gemini Web với ngưỡng giữ lại ≥50% hạn mức ngày; **Rule #8**: đồng bộ thay đổi `Memory/` + `.agents/skills/` + `AGENTS.md` lên GitHub qua nhánh → `CHANGELOG.md` → PR → Squash & merge; **Rule #9**: Pha 0 chuẩn hóa/mix Master Reference + Cổng duyệt #0 `Reference Gate` & gu ánh sáng mặc định High-Contrast Soft Luminous / Crystal Clarity, không film-look; **Rule #10**: tận dụng đúng 11 Blender 5.3.1 extensions đã cài sẵn theo từng pha) |
| [reference-4pass.md](reference-4pass.md) | Chuẩn kỹ thuật 4-Pass (`CLAY → MIST → RAW → COMP`): CLAY bảo toàn Alpha/AO + Macro/Meso/Micro, MIST Depth Ladder 4–5 bậc, RAW sạch nhiều pass và COMP 100% Blender 3D + Compositor phi phá hủy |
| [reference-structure.md](reference-structure.md) | Chuẩn phân tích & khóa bố cục, tỷ lệ, góc máy, thang chiều sâu 4–5 bậc và silhouette theo ảnh tham chiếu |
| [reference-lighting.md](reference-lighting.md) | Chuẩn phân tích hướng sáng, nhiệt độ màu, rim-light, bầu trời/mây và color management |
| [reference-models.md](reference-models.md) | Chuẩn chọn/tải/nặn model, xử lý vật liệu, mật độ thực vật và bảo toàn silhouette chủ thể |
| [style-lessons.md](style-lessons.md) | Nhật ký những gì làm tốt nhất & lỗi đã rút kinh nghiệm qua từng scene |

---

## Cách sử dụng cho các phiên làm việc mới

1. **Trước khi lập plan hoặc dựng scene:** Đọc [rules.md](rules.md), [reference-4pass.md](reference-4pass.md) và [style-lessons.md](style-lessons.md).
2. **Khi phân tích ảnh tham chiếu:** Đối chiếu đủ 4 nhóm tiêu chí trong [reference-structure.md](reference-structure.md), [reference-4pass.md](reference-4pass.md) (Depth Ladder 4–5 bậc), [reference-lighting.md](reference-lighting.md) và [reference-models.md](reference-models.md).
3. **Sau mỗi scene hoặc khi người dùng yêu cầu "học / nhớ cái này":** Cập nhật ngắn gọn, cụ thể bài học mới vào đúng file tương ứng (tránh ghi mơ hồ hoặc trùng lặp).
