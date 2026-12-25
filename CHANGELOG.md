# Changelog

Mọi thay đổi đáng chú ý của bộ skill, memory và rules được ghi lại rõ ràng tại file này (theo chuẩn [Keep a Changelog](https://keepachangelog.com/vi/1.1.0/)).

---

## [1.1.0] - 2026-12-26

### Added & Changed
- Cô đọng bài học **CLAY & MIST** thực tế từ dự án `16_Sunken_Goddess_Sanctuary` (chạy bằng Swarm `builder ↔ critic`) vào toàn bộ `Memory/`, `AGENTS.md` và `.agents/skills/`:
  - **Chống nền trắng rỗng (`#FFFFFF` / `Mist = 1.000`) cắt cụt hậu cảnh & đường chân trời (Rule #4 & Rule #6):** Khóa cứng Bậc 5 (`Far-BG Horizon`) bắt buộc phải có dãy núi sương / đồi / skyline kiến trúc 3D phủ liên tục dọc đường chân trời ở dải `0.78–0.94`; cấm tuyệt đối để mép nước hoặc khe sau lưng Hero rơi thẳng vào mảng trắng rỗng `1.000` (chỉ phần trời mở phía trên đỉnh núi/công trình xa mới đạt `1.000`).
  - **Kỷ luật Kitbash Hero liền khối & Kiểm định `0` pixel lọt trời trước Cổng duyệt #2:** Cấm cắt rời chi/vai bằng bounding-box rồi vá bằng thẻ/khối cầu hở; bắt buộc giữ nguyên chi liền khối gốc (nghiêng root hoặc uốn mềm Armature/Lattice), kiểm chứng **3 góc cận cảnh Hero** (chính diện, trái 3/4, phải 3/4) + chạy **flood-fill = `0` pixel lọt trời (`> 0.60`)** trên `02_mist.png`, và cấm đẩy lỗi hở lưới sang Pha 5 để che bằng rêu/dây leo.
  - **Alpha-Preserving Clay toàn nhánh:** Bắt buộc ghi đè cả nhánh màu phụ `Subsurface` / `Translucent BSDF` / `Emission` sang xám trung tính (chỉ giữ duy nhất socket `Alpha`/`Opacity`) để tán cây không bị loang sắc nâu/xanh trên `01_clay.png`.
  - **Hiệu chuẩn MIST ngoại cảnh sâu (`> 150–200 m`):** Chuẩn hóa việc kiểm chứng `INVERSE_QUADRATIC` (trải đều 10 dải histogram cho 5 bậc) bên cạnh `QUADRATIC` (dễ nén FG–Hero xuống `< 0.07`).
  - **View Layer `VL_CleanPasses` cho COMP phi phá hủy:** Tách View Layer phụ (`16 spp`, loại `COL_Volumetrics`/`COL_FogCards`/`Assets_Source`) cấp `Mist` + `AO` (sky-masked `Mist < 0.992`) vào `scene.compositing_node_group` để triệt tiêu 100% đốm nhiễu đen (speckles) từ `Volume Scatter` god-rays mà vẫn giữ trọn khả năng quay video 3D.
- Cập nhật `Memory/style-lessons.md` với mục tổng kết chi tiết dự án `16_Sunken_Goddess_Sanctuary` (2026-12-26) và bổ sung các điều kiện Auto-Fail mới vào `.agents/skills/scene-director/references/visual-match-checklist.md`.

---

## [1.0.0] - 2026-12-25

### Added
- Đóng gói lần đầu toàn bộ hệ thống **Blender Cinematic 4-Pass Skills**:
  - `AGENTS.md`: Auto-Router 7 pha và thứ tự ưu tiên rules.
  - `Memory/`:
    - `README.md`: Mục lục thư viện Memory.
    - `rules.md`: Đầy đủ **Rule #1 → Rule #8**.
    - `reference-4pass.md`: Chuẩn kỹ thuật 4-Pass (`CLAY → MIST → RAW → COMP`).
    - `reference-lighting.md`: Max Hay Lighting Playbook.
    - `reference-models.md`: Tiêu chuẩn model, đa lớp PBR và nguồn tài nguyên 3D.
    - `reference-structure.md`: Tiêu chuẩn phân tích cấu trúc, bố cục và chiều sâu.
    - `style-lessons.md`: Nhật ký bài học kinh nghiệm thực tế.
  - `.agents/skills/`:
    - `scene-director/SKILL.md` cùng `references/reference-analysis-template.md` và `references/visual-match-checklist.md`.
    - `asset-catalog/SKILL.md`.
    - `blender-cinematography/SKILL.md`.
    - `blender-clay-mist/SKILL.md`.
    - `blender-lookdev/SKILL.md`.
- Bổ sung **Rule #8** quy định quy trình đồng bộ `Memory/` + `.agents/skills/` + `AGENTS.md` lên GitHub qua nhánh feature → `CHANGELOG.md` → Pull Request → `Squash & merge`.
- Thêm `README.md`, `.gitignore` và `.github/pull_request_template.md`.
