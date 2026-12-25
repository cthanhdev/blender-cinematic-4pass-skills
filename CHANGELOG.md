# Changelog

Mọi thay đổi đáng chú ý của bộ skill, memory và rules được ghi lại rõ ràng tại file này (theo chuẩn [Keep a Changelog](https://keepachangelog.com/vi/1.1.0/)).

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
