# Blender Cinematic 4-Pass Skills

Bộ **AI Agent Skills, Memory Rules & Auto-Router** cho quy trình dựng scene 3D điện ảnh trong **Blender** (qua official Blender Lab MCP `blender_blender`), tập trung tối đa vào chất lượng hình khối và chiều sâu theo quy trình **4-Pass (`CLAY → MIST → RAW → COMP`)**.

---

## Tổng quan kiến trúc

### 1. Chuỗi 6 Skill phối hợp theo 8 Pha (Pha 0–7) (`AGENTS.md`)

| Pha | Skill | Bước 4-Pass | Mục tiêu chính |
| :-: | :--- | :---: | :--- |
| **0** | `scene-director` | Chuẩn hóa Ref | Chuẩn hóa 1 ảnh hoặc mix nhiều ảnh thành Master Reference `2.39:1` theo gu High-Contrast Soft Luminous, **Cổng duyệt #0 (`Reference Gate`)** |
| **1** | `scene-director` | Chuẩn bị | Phân tích ảnh Master Reference, khóa Depth Ladder 5 bậc |
| **2** | `asset-catalog` | Asset | Chọn model theo 4 cấp (Rule #1), nâng cấp đa lớp PBR, **Cổng duyệt #1 (Model Gate)** |
| **3** | `blender-cinematography` + `blender-clay-mist` | `1. CLAY` (Blockout) | Khóa camera Cine `2.39:1`, tiêu cự, bố cục Macro/Meso & grounding `0.0mm` |
| **4** | `scene-director` + `blender-clay-mist` | `1. CLAY` & `2. MIST` | **Bước 4A:** Tổ hợp kiến trúc 2–5 module + xếp chồng đa lớp + `COL_VFX_Organic`; xuất `01_clay.png` (kèm 3 góc cận Hero) & `02_mist.png` (5 bậc, 0 lọt trời), **Cổng duyệt #2 (`CLAY + MIST Gate`)** |
| **5** | `blender-lookdev` + `blender-clay-mist` | `3. RAW` → `4. COMP` | Bật Multi-Texture PBR + Ánh sáng thống nhất **`reference-lighting.md v3.0`** (`apply_unified_backlit_lighting` + `configure_cycles_max_quality`) → `03_raw.png`; **`COMP_04_SCENE_ROOT → COMP_04_MASTER`** (`VL_CleanPasses` + 6 `GRP_*` Node Groups + 19 controls, mặc định `preset="cinematic_backlit"`, `ENABLE_MIST=0` w/ 3D vol) → `04_comp.png` |
| **6** | `scene-director` *(+ `blender-swarm-orchestrator`)* | Kiểm định | VLM Compare Loop (tối đa 2 chu kỳ × 3 vòng, có Reset sạch) + tổ soi `@micro-inspector` (nếu chạy `/swarm`) |
| **7** | `scene-director` + `blender-lookdev` + `blender-clay-mist` | Xuất 4-Pass & Chốt | Xuất đủ `01_clay`, `02_mist`, `03_raw`, `04_comp`, ghép `00_breakdown_4pass.png` (2×2) + dọn `.blend` (`purge_orphans`) |

### 2. Các quy tắc cốt lõi (`Memory/rules.md`)

- **Rule #1:** Ưu tiên asset 4 cấp: Tái sử dụng `Model\_Asset_Catalog\` → Tải ngoài (Tầng 1: Fab & Poly Haven; Tầng 2: Sketchfab, BlenderKit & CC0 miễn phí) → Kitbash ghép nhiều model → Tự nặn là phương án cuối cùng + **Cổng duyệt #1 (Model Gate)**.
- **Rule #2:** Khung hình điện ảnh **Cine `2.39:1`** mặc định.
- **Rule #3:** Thư viện preview thống nhất `Model\_Asset_Catalog\` & tự động cập nhật khi có model mới.
- **Rule #4:** Cấm tấm chắn phẳng cụt chiều sâu & cấm nền trắng rỗng `#FFFFFF` (`1.000`) cắt cụt đường chân trời; ưu tiên lặp kiến trúc, không gian nối tiếp, 2–3 lớp silhouette chân trời và god-rays cục bộ.
- **Rule #5:** Phá cảm giác lắp ghép (`COL_VFX_Organic`) & bắt buộc **Multi-Material / Multi-Texture Layering** (2–4 lớp texture + mask AO/Pointiness/Normal.Z/Noise) + Waterline Contact.
- **Rule #6:** Quy trình **4-Pass (`CLAY → MIST → RAW → COMP`)**, trọng tâm cao nhất ở `CLAY` (Compound Assembly + Multi-Layer Depth) & `MIST` (5 bậc), bắt buộc **Cổng duyệt #2 (`CLAY + MIST Gate`)**, **`COMP_04_ATMOSPHERIC_MASTER`** (6 module phi phá hủy) và xuất Breakdown 2×2.
- **Rule #7:** Fallback tạo ảnh qua **Antigravity Browser → Gemini Web** khi Nano Banana quá tải (`HTTP 503`), giữ lại ≥ 50% hạn mức ngày.
- **Rule #8:** Đồng bộ mọi thay đổi `Memory/`, `.agents/skills/`, `AGENTS.md` lên repo này qua nhánh feature → cập nhật `CHANGELOG.md` → Pull Request → **Squash & merge**.
- **Rule #9:** Pha 0 chuẩn hóa/mix Master Reference + **Cổng duyệt #0 (`Reference Gate`)** & gu ánh sáng mặc định **High-Contrast Soft Luminous & Crystal Clarity** (không film-look).
- **Rule #10:** Tận dụng đúng **11 Blender 5.3.1 extensions** miễn phí đã cài sẵn theo từng pha (`A.N.T.Landscape`, `Archimesh`, `Extra Mesh Objects`, `Bagapie`, `Sapling Tree Gen`, `Bool Tool`, `LoopTools`, `EdgeFlow`, `Sun Position`, `Ucupaint`, `Node Wrangler`).

---

## Kết quả kiểm chứng trực quan (`v1.6.0` — `JadeCanal_Sanctuary`)

> Giữ nguyên 100% ánh sáng gốc (`Memory/reference-lighting.md`, `LGT_*`, HDRI, Fog Cards, `SCENE_COMP_ROOT`), chỉ áp dụng 4 module mới trong `scripts/` lên bản sao thử nghiệm.

### So sánh Trước (trên) vs Sau (dưới) — `04_comp.png`
![Before vs After JadeCanal v1.6.0](docs/releases/v1.6.0/compare_before_after_comp.jpg)

### Breakdown 4-Pass (`CLAY | MIST | RAW | COMP`)
![4-Pass Breakdown v1.6.0](docs/releases/v1.6.0/00_breakdown_4pass.jpg)

| Cận cảnh Multi-UV Karst (đá vôi + rêu + World Displace) | Cận cảnh bờ kênh FG (Mix 3 tầng + rễ bẻ khớp + `mask_seam`) |
| :---: | :---: |
| ![Karst Multi-UV](docs/releases/v1.6.0/closeup_karst_multi_uv.jpg) | ![FG Surface Mix and Articulation](docs/releases/v1.6.0/closeup_fg_mix_and_joints.jpg) |

---

## Cấu trúc thư mục

```text
blender-cinematic-4pass-skills/
├── README.md                          # Tổng quan repo & hướng dẫn sử dụng
├── CHANGELOG.md                       # Nhật ký thay đổi chi tiết theo từng phiên bản / PR
├── .gitignore                         # Bỏ qua file tạm / OS / editor
├── .github/
│   └── pull_request_template.md       # Mẫu mô tả PR chuẩn
├── AGENTS.md                          # Auto-Router 8 pha & thứ tự ưu tiên rules
├── scripts/                           # Thư viện Python thực thi chuẩn Blender 5.3.1 (v1.6.0)
│   ├── blender_model_mixer.py         # Mix model 3 tầng bề mặt, Organic Variance, ray_cast, mask_seam
│   ├── blender_model_articulation.py  # Armature multi-joint, Lattice FFD, Curve deform, World Displace
│   ├── blender_multi_uv_shader.py     # Dual-Space Multi-UV, NG_MultiUV_Layered_Master, Foliage Translucent
│   └── blender_4pass_helpers.py       # Alpha-preserving CLAY, MIST, VL_CleanPasses, COMP_04, Breakdown 2×2
├── docs/
│   └── releases/v1.6.0/               # Ảnh minh họa Trước/Sau & cận cảnh bản v1.6.0
├── Memory/
│   ├── README.md                      # Mục lục Memory
│   ├── rules.md                       # Rule #1 – #10
│   ├── reference-4pass.md             # Chuẩn kỹ thuật 4-Pass (CLAY/MIST/RAW/COMP_04)
│   ├── reference-lighting.md          # Chuẩn ánh sáng thống nhất v3.0: Cinematic Backlit Dappled-Sun + Optical FX
│   ├── reference-models.md            # Chuẩn model, PBR & nguồn tải
│   ├── reference-structure.md         # Chuẩn bố cục & chiều sâu tham chiếu
│   └── style-lessons.md               # Bài học rút kinh nghiệm qua từng scene
└── .agents/
    └── skills/
        ├── asset-catalog/SKILL.md
        ├── blender-cinematography/SKILL.md
        ├── blender-clay-mist/SKILL.md
        ├── blender-lookdev/SKILL.md
        ├── blender-swarm-orchestrator/
        │   ├── SKILL.md
        │   └── references/
        │       └── swarm-roster.md
        └── scene-director/
            ├── SKILL.md
            └── references/
                ├── reference-analysis-template.md
                └── visual-match-checklist.md
```

---

## Cách sử dụng

Sao chép `AGENTS.md`, `scripts/`, `Memory/` và `.agents/skills/` vào thư mục gốc của workspace Blender của bạn (yêu cầu Antigravity / agent tương thích kèm **Blender Lab MCP** `blender_blender` và **Blender 5.3.1**).

---

## Quy trình cập nhật & lịch sử thay đổi

Mọi thay đổi về `Memory/`, `.agents/skills/` hoặc `AGENTS.md` đều được quản lý qua **branch → commit (Conventional Commits) → Pull Request (có mô tả rõ theo template) → Squash & merge**. Xem lịch sử chi tiết tại [CHANGELOG.md](CHANGELOG.md).
