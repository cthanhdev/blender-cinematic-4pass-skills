---
description: Quy tắc làm việc bắt buộc & Auto-Router 8 pha (Pha 0–7) tích hợp quy trình 4-Pass (CLAY → MIST → RAW → COMP) và kiến trúc Swarm 3D cho workspace Blender (tự động điều phối Memory rules và 6 skill trong .agents/skills/ mà không cần gõ slash command)
---

# Quy Tắc Workspace Blender & Auto-Router

## 1. Thứ tự ưu tiên khi có xung đột (Precedence)
1. **`Memory/rules.md`** *(Rule #1 tái sử dụng → tải → kitbash nhiều model → tự nặn là phương án CUỐI CÙNG + Cổng duyệt #1 Model; Rule #2 mặc định Cine `2.39:1`; Rule #3 thư viện preview thống nhất `Model\_Asset_Catalog\`; Rule #4 cấm tấm chắn cụt chiều sâu / ưu tiên god-rays cục bộ; Rule #5 phá cảm giác lắp ghép + BẮT BUỘC Multi-Material & Multi-Texture Layering chống vật thể đơn điệu/tù; Rule #6 quy trình 4-Pass `CLAY → MIST → RAW → COMP` tập trung tối đa CLAY & MIST + Cổng duyệt #2 `CLAY + MIST Gate` & Breakdown 2×2; Rule #7 Fallback tạo ảnh qua Antigravity Browser → Gemini Web khi Nano Banana quá tải với giới hạn giữ lại ≥50% hạn mức ngày; Rule #8 đồng bộ mọi thay đổi Memory/Skill/Rule lên repo GitHub `cthanhdev/blender-cinematic-4pass-skills` qua nhánh → `CHANGELOG.md` → PR → Squash & merge; Rule #9 Pha 0 chuẩn hóa/mix ảnh tham chiếu + Cổng duyệt #0 `Reference Gate` & gu ánh sáng mặc định High-Contrast Soft Luminous / Crystal Clarity, không kiểu ảnh phim; Rule #10 tận dụng đúng 11 Blender 5.3.1 extensions đã cài sẵn theo từng pha)* — **cao nhất, không được vi phạm.**
2. **`Memory/reference-4pass.md`**, **`Memory/reference-lighting.md` (Max Hay Playbook)**, **`Memory/reference-structure.md`**, **`Memory/reference-models.md`**, **`Memory/style-lessons.md`**.
3. **Các skill trong `.agents/skills/`** *(bổ trợ chuyên môn theo pha, hoạt động bên trong kế hoạch của Antigravity — không đè lên `update_steps` hay các Cổng duyệt)*.

Luôn dùng đúng tool của **Blender Lab MCP chính chủ (`blender_blender`)** (`get_objects_summary`, `get_screenshot_of_area_as_image`, `render_viewport_to_path`, `execute_blender_code`) và **KHÔNG bao giờ gọi `read_factory_settings()`**.

---

## 2. Auto-Flow tự động khi dựng / chỉnh Scene 3D từ ảnh tham chiếu (Không cần gõ `/`)

Bất cứ khi nào người dùng gửi **ảnh tham chiếu** hoặc yêu cầu **dựng / nâng cấp bố cục, ánh sáng, chiều sâu scene 3D**, tự động kích hoạt đúng chuỗi **6 skill** theo **8 pha (Pha 0–7) tích hợp quy trình 4-Pass (`CLAY → MIST → RAW → COMP`)** sau *(ưu tiên mức CAO NHẤT vào 2 bước **CLAY** & **MIST**; nếu người dùng chạy `/swarm` thì kích hoạt thêm skill **`blender-swarm-orchestrator`** để khóa Collection Locking, Write Token, Phased Handoff và tổ soi `@micro-inspector`)*:

| Pha | Skill tự động kích hoạt | Bước 4-Pass | Công việc cốt lõi |
| :-: | :--- | :---: | :--- |
| **0** | **`scene-director`** | *Chuẩn hóa Ref* | **Rule #9:** Nếu gửi **1 ảnh** → chuẩn hóa tối ưu đủ 6 tiêu chí (Cine `2.39:1`, 4–5 bậc chiều sâu, rõ silhouette/grounding/scale/chất liệu/ánh sáng). Nếu gửi **nhiều ảnh** → mix hợp lý theo gu **trong trẻo, mềm mại, tương phản cao giữa các vật thể, Japanese/Chinese style** (dùng Nano Banana hoặc Fallback Rule #7). **DỪNG CHỜ DUYỆT OK (Cổng duyệt #0 — `Reference Gate`)** trước khi vào Pha 1. |
| **1** | **`scene-director`** | *Chuẩn bị* | Phân tích ảnh Master Reference trước khi đụng Blender (`references/reference-analysis-template.md`, gồm **Depth Ladder 4–5 bậc** & kế hoạch CLAY/MIST); chụp baseline nếu sửa `.blend` cũ. |
| **2** | **`asset-catalog`** | *Asset* | **Thứ tự 4 cấp (Rule #1):** (1) Tra ảnh & tái sử dụng tối đa `Model\_Asset_Catalog\` → (2) Tải ngoài **Tầng 1 (`Fab` & `Poly Haven`)** → **Tầng 2 (`Sketchfab`, `BlenderKit` & nguồn miễn phí không login)** → (3) **Kitbash ghép nhiều model sẵn có** → (4) Tự nặn **CHỈ là phương án cuối cùng** → nâng cấp đa lớp PBR (Nano Banana hoặc **Antigravity Browser → Gemini Web** nếu 503, dừng khi quota ngày còn ≤50%) → render preview cập nhật catalog → **DỪNG CHỜ DUYỆT OK (Cổng duyệt #1)**. |
| **3** | **`blender-cinematography` + `blender-clay-mist`** | **1. CLAY** *(Blockout)* | Khóa `CAM_*` + `EMPTY_CamTarget_*` ở tỉ lệ Cine **`2.39:1`**, đúng tiêu cự, khóa **Depth Ladder 4–5 tầng**, dựng khối chính Macro/Meso + grounding `0.0mm` (tận dụng **`A.N.T.Landscape`**, **`Archimesh`**, **`Extra Mesh Objects`** — Rule #10) → chụp `preview_01_layout.png`. |
| **4** | **`scene-director` + `blender-clay-mist`** | **1. CLAY & 2. MIST** *(TRỌNG TÂM TỐI ĐA)* | **Bước 4A — Compound Kitbashing, Layered Model Mixing, Articulation & Organic Variance:** Trộn nhiều asset `.blend`/`.glb` (hoa + cỏ + lá rụng + đá vụn) thành **1 lớp phủ bề mặt 3D** (`scripts/blender_model_mixer.py`: `mix_models_as_surface_layer`, `apply_organic_variance`, `add_proximity_seam_mask`), thêm **khớp xương `Armature` / `Lattice` / `Curve` / `World Displace`** (`scripts/blender_model_articulation.py`) thay vì chỉ xoay cứng X/Y/Z, tổ hợp **2–5 model/module**, xếp chồng sub-layer so le trái–phải, ẩn đệ quy `Assets_Source`. Xuất song song **`01_clay.png`** & **`02_mist.png`** (`scripts/blender_4pass_helpers.py`) → **DỪNG CHỜ DUYỆT OK (Cổng duyệt #2 — `CLAY + MIST Gate`, Rule #6)**. |
| **5** | **`blender-lookdev` + `blender-clay-mist`** | **3. RAW → 4. COMP** | **RAW:** Bật **Multi-UV & Multi-Texture PBR** (`scripts/blender_multi_uv_shader.py`: `NG_MultiUV_Layered_Master` kết hợp `UVMap` + `World BOX` 0% giãn + đọc `mask_seam`) + giữ nguyên ánh sáng chuẩn **High-Contrast Soft Luminous & Max Hay Playbook** (`Memory/reference-lighting.md`) → xuất **`03_raw.png`** sạch + đủ passes (`Combined`, `Mist`, `AO`). **COMP (`COMP_04_ATMOSPHERIC_MASTER` — `scripts/blender_4pass_helpers.py`):** Tạo `VL_CleanPasses` (16 spp, tách Sky Mask độc lập) + đặt **2–4 khe Fog Cards / VDB wisps** theo MIST (`visible_shadow = False`) + 6 module Compositor Blender 5.3 (`Quality='High'`, `'Lift/Gamma/Gain'`) → xuất **`04_comp.png`**. |
| **6** | **`scene-director`** *(+ `@micro-inspector` nếu dùng `/swarm`)* | *Kiểm định* | **VLM Compare Loop (tối đa 2 chu kỳ × 3 vòng):** Luôn đối chiếu trực tiếp **`ảnh gốc`** (+ Master Reference) cùng độ sạch của `CLAY/MIST/RAW/COMP`. Nếu hết 3 vòng vẫn lệch → **reset sạch ngữ cảnh** (bỏ giả định cũ, dọn `tmp_*`, gọi subagent đánh giá độc lập context sạch — gợi ý `/compact`, KHÔNG xóa file nội bộ Antigravity), phân tích lại ảnh gốc ↔ model hiện tại rồi chạy Chu kỳ 2 (3 vòng). Hết 2×3 thì lấy output cuối tốt nhất. |
| **7** | **`scene-director` + `blender-lookdev` + `blender-clay-mist`** | *Xuất 4-Pass & Chốt* | Đối chiếu `references/visual-match-checklist.md` (≥8/10, 0 Auto-Fail) → render final Cycles đủ **4 pass riêng (`01_clay`, `02_mist`, `03_raw`, `04_comp`)** + tự động ghép ảnh **`00_breakdown_4pass.png` (2×2)** vào `01_Projects\<tên>\renders\` (tùy chọn xuất `passes/*.exr` khi cần re-grade) → mở kiểm tra bằng `read_file` → dọn `.blend` sạch (`purge_orphans`, relative paths) & ghi bài học mới vào `style-lessons.md` nếu có. |

---

## 3. Quy tắc cốt lõi (Single Source of Truth → `Memory/rules.md`)

> Chi tiết đầy đủ, thông số và ngoại lệ chỉ lưu duy nhất tại **`Memory/rules.md`** (tránh lặp & lệch phiên bản). Tóm tắt bắt buộc luôn áp dụng:

- **Rule #1 & #3 (Asset 4 cấp + Catalog):** Xem ảnh preview trực tiếp trong `Model\_Asset_Catalog\` (`read_file`, tránh cờ `SKIP_MISSING_TEX` / relink `RECOVERABLE_TEX`). Ưu tiên: (1) Tái sử dụng `Model\` → (2) Tải (`Fab`/`Poly Haven` → `Sketchfab`/`BlenderKit`) → (3) Kitbash ghép nhiều model → (4) Tự nặn cuối cùng. Luôn tự động cập nhật preview vào `_Asset_Catalog\` khi có model mới.
- **Rule #2 (Cine `2.39:1`):** Mặc định khung ngang `1434×600` (preview) / `1920×804` (final) / `3840×1608` (4K), `sensor_width=36.0`.
- **3 Cổng duyệt bắt buộc:** **#0 `Reference Gate`** (Rule #9) → **#1 `Model Gate`** (Rule #1) → **#2 `CLAY + MIST Gate`** (Rule #6).
- **Rule #4 (No Dead-End / White-Void):** Cấm tường cụt hoặc nền trắng `1.000` cắt đường chân trời *(ngoại lệ: diorama/isometric cô lập)*.
- **Rule #5 (Anti-Kitbash & Multi-Layer PBR):** Cấm 1 chất liệu đơn điệu; dùng 2–4 lớp texture qua `AO`/`Pointiness`/`Normal.Z`/`mask_seam` + `COL_VFX_Organic`.
- **Rule #6 (4-Pass & `COMP_04`):** Trọng tâm cao nhất vào `CLAY` (bảo toàn Alpha cả bên trong `ShaderNodeGroup`) & `MIST` (`4–5` bậc). `COMP_04_ATMOSPHERIC_MASTER` dùng `VL_CleanPasses` + 6 `GRP_01..GRP_06` + 14 socket thật qua `scripts/blender_4pass_helpers.py`. Đầu ra đủ 5 file (`01_clay`, `02_mist`, `03_raw`, `04_comp`, `00_breakdown_4pass.png`).
- **Rule #7 (Image Fallback & Quota ≤50%):** Khi Nano Banana `503` → Antigravity Browser → Gemini Web; dừng ngay khi hạn mức ngày còn `≤ 50%`.
- **Rule #8 (GitHub Sync):** Đồng bộ mọi thay đổi `Memory/`, `.agents/skills/`, `AGENTS.md`, `scripts/` lên `cthanhdev/blender-cinematic-4pass-skills` qua nhánh feature → `CHANGELOG.md` → PR → Squash & merge.
- **Rule #9 & #10:** Gu sáng mặc định *High-Contrast Soft Luminous / Crystal Clarity* (phi-film) và ưu tiên 4 module `scripts/` + 11 extension Blender 5.3.1 theo pha.
