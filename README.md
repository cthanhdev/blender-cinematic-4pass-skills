# Blender Cinematic 4-Pass Skills

Bộ **AI Agent Skills, Memory Rules & Auto-Router** cho quy trình dựng scene 3D điện ảnh trong **Blender** (qua official Blender Lab MCP `blender_blender`), tập trung tối đa vào chất lượng hình khối và chiều sâu theo quy trình **4-Pass (`CLAY → MIST → RAW → COMP`)**.

---

## Tổng quan kiến trúc

### 1. Chuỗi 5 Skill phối hợp theo 7 Pha (`AGENTS.md`)

| Pha | Skill | Bước 4-Pass | Mục tiêu chính |
| :-: | :--- | :---: | :--- |
| **1** | `scene-director` | Chuẩn bị | Phân tích ảnh tham chiếu, khóa Depth Ladder 4–5 bậc |
| **2** | `asset-catalog` | Asset | Chọn model theo 4 cấp (Rule #1), nâng cấp đa lớp PBR, **Cổng duyệt #1 (Model Gate)** |
| **3** | `blender-cinematography` + `blender-clay-mist` | `1. CLAY` (Blockout) | Khóa camera Cine `2.39:1`, tiêu cự, bố cục Macro/Meso & grounding `0.0mm` |
| **4** | `scene-director` + `blender-clay-mist` | `1. CLAY` & `2. MIST` | Lắp đủ Macro/Meso/Micro + Scale Cues + `COL_VFX_Organic`; xuất `01_clay.png` & `02_mist.png`, **Cổng duyệt #2 (`CLAY + MIST Gate`)** |
| **5** | `blender-lookdev` + `blender-clay-mist` | `3. RAW` → `4. COMP` | Bật full PBR + Max Hay Lighting → `03_raw.png`; Fog Cards + Blender 5.3 Compositor phi phá hủy → `04_comp.png` |
| **6** | `scene-director` | Kiểm định | VLM Compare Loop (tối đa 2 chu kỳ × 3 vòng) đối chiếu ảnh gốc |
| **7** | `scene-director` + `blender-lookdev` + `blender-clay-mist` | Xuất 4-Pass | Xuất đủ `01_clay`, `02_mist`, `03_raw`, `04_comp` và ghép `00_breakdown_4pass.png` (2×2) |

### 2. Các quy tắc cốt lõi (`Memory/rules.md`)

- **Rule #1:** Ưu tiên asset 4 cấp: Tái sử dụng `Model\_Asset_Catalog\` → Tải ngoài (Tầng 1: Fab & Poly Haven; Tầng 2: Sketchfab, BlenderKit & CC0 miễn phí) → Kitbash ghép nhiều model → Tự nặn là phương án cuối cùng + **Cổng duyệt #1 (Model Gate)**.
- **Rule #2:** Khung hình điện ảnh **Cine `2.39:1`** mặc định.
- **Rule #3:** Thư viện preview thống nhất `Model\_Asset_Catalog\` & tự động cập nhật khi có model mới.
- **Rule #4:** Cấm tấm chắn phẳng cụt chiều sâu; ưu tiên lặp kiến trúc, không gian nối tiếp và god-rays cục bộ.
- **Rule #5:** Phá cảm giác lắp ghép (`COL_VFX_Organic`) & bắt buộc **Multi-Material / Multi-Texture Layering** (2–4 lớp texture + mask AO/Pointiness/Normal.Z/Noise).
- **Rule #6:** Quy trình **4-Pass (`CLAY → MIST → RAW → COMP`)**, trọng tâm cao nhất ở `CLAY` & `MIST`, bắt buộc **Cổng duyệt #2 (`CLAY + MIST Gate`)** và xuất Breakdown 2×2.
- **Rule #7:** Fallback tạo ảnh qua **Antigravity Browser → Gemini Web** khi Nano Banana quá tải (`HTTP 503`), giữ lại ≥ 50% hạn mức ngày.
- **Rule #8:** Đồng bộ mọi thay đổi `Memory/`, `.agents/skills/`, `AGENTS.md` lên repo này qua nhánh feature → cập nhật `CHANGELOG.md` → Pull Request → **Squash & merge**.

---

## Cấu trúc thư mục

```text
blender-cinematic-4pass-skills/
├── README.md                          # Tổng quan repo & hướng dẫn sử dụng
├── CHANGELOG.md                       # Nhật ký thay đổi chi tiết theo từng phiên bản / PR
├── .gitignore                         # Bỏ qua file tạm / OS / editor
├── .github/
│   └── pull_request_template.md       # Mẫu mô tả PR chuẩn
├── AGENTS.md                          # Auto-Router 7 pha & thứ tự ưu tiên rules
├── Memory/
│   ├── README.md                      # Mục lục Memory
│   ├── rules.md                       # Rule #1 – #8
│   ├── reference-4pass.md             # Chuẩn kỹ thuật 4-Pass (CLAY/MIST/RAW/COMP)
│   ├── reference-lighting.md          # Max Hay Lighting Playbook
│   ├── reference-models.md            # Chuẩn model, PBR & nguồn tải
│   ├── reference-structure.md         # Chuẩn bố cục & chiều sâu tham chiếu
│   └── style-lessons.md               # Bài học rút kinh nghiệm qua từng scene
└── .agents/
    └── skills/
        ├── asset-catalog/SKILL.md
        ├── blender-cinematography/SKILL.md
        ├── blender-clay-mist/SKILL.md
        ├── blender-lookdev/SKILL.md
        └── scene-director/
            ├── SKILL.md
            └── references/
                ├── reference-analysis-template.md
                └── visual-match-checklist.md
```

---

## Cách sử dụng

Sao chép `AGENTS.md`, `Memory/` và `.agents/skills/` vào thư mục gốc của workspace Blender của bạn (yêu cầu Antigravity / agent tương thích kèm **Blender Lab MCP** `blender_blender`).

---

## Quy trình cập nhật & lịch sử thay đổi

Mọi thay đổi về `Memory/`, `.agents/skills/` hoặc `AGENTS.md` đều được quản lý qua **branch → commit (Conventional Commits) → Pull Request (có mô tả rõ theo template) → Squash & merge**. Xem lịch sử chi tiết tại [CHANGELOG.md](CHANGELOG.md).
