---
description: Quy tắc sống còn (8 Hard Rules) & Auto-Router 8 pha / 3 Wave Swarm cho workspace Blender (Single Source of Truth chi tiết tại Memory/rules.md)
---

# Quy Tắc Workspace Blender & Auto-Router

## 1. 8 HARD RULES (Luật sống còn — dạng `PASS / FAIL`, KHÔNG ĐƯỢC bỏ qua)

> Chi tiết kỹ thuật & ngoại lệ chỉ lưu tại **`Memory/rules.md`** (+ `reference-4pass.md`, `reference-lighting.md v2.2`, `reference-models.md`). Đọc đúng file theo pha đang làm — **không** nạp cả `Memory/` cùng lúc.

1. **Tool & an toàn Blender:** Chỉ dùng **`blender_blender` MCP** (`get_objects_summary`, `get_screenshot_of_area_as_image`, `render_viewport_to_path`, `execute_blender_code`). **CẤM** `read_factory_settings()`.
2. **Cine `2.39:1` mặc định:** `1434×600` (preview) / `1920×804` (final) / `3840×1608` (4K), `sensor_fit='HORIZONTAL'`, `sensor_width=36.0`. *(Trừ khi người dùng yêu cầu khổ dọc.)*
3. **Rule #1 Asset & `/browser`:** `(1)` Tái sử dụng `Model\_Asset_Catalog\` *(mở ảnh preview bằng `read_file`, tránh `SKIP_MISSING_TEX`)* **và** tìm/tải **`Fab` / `Poly Haven`** → `(2b)` thiếu mới qua **`Sketchfab` / `BlenderKit`** → `(3)` **Kitbash** → `(4)` Tự nặn cuối cùng. **Tìm/tải web BẮT BUỘC dùng subagent `browser` (`/browser`)** *(đã login sẵn — cấm API thô/`curl`)*.
4. **3 Cổng duyệt BẮT BUỘC DỪNG:** **#0 `Reference Gate`** → **#1 `Model Gate`** → **#2 `CLAY + MIST Gate`** *(trừ khi người dùng ủy quyền bỏ qua hoặc chạy Fast-Track sửa nhẹ)*.
5. **Chốt `GATE_CHECK.md` + `scripts/validate_gate.py`:** Copy `Memory/GATE_CHECK_TEMPLATE.md` vào `01_Projects\<tên>\GATE_CHECK.md`. **Trước khi trình Cổng #2 hoặc Final**, chạy `scripts/validate_gate.py` phải đạt **`fail=0`** và tick `[x]` kèm bằng chứng vào `GATE_CHECK.md`.
6. **CLAY, MIST & Anti-White-Void (Rule #4 & #6):** Cấm tường cụt / nền trắng `1.000` cắt đường chân trời *(ngoại lệ: isometric diorama)*. Ẩn đệ quy `Assets_Source`. CLAY bảo toàn Alpha cả trong `ShaderNodeGroup`. `02_mist.png` tách 4–5 bậc, `0` pixel lọt trời trong silhouette Hero.
7. **Ánh sáng `v2.2` + Max-Quality Cycles + `COMP_04` Optical FX (Rule #9):** Đọc `Memory/reference-lighting.md` ở Pha 5. HDRI `puresky` (8K final) / Split `Key SPOT` vs `Back Haze + GOBO`, `WB 6500K`, `AgX - Base Contrast` (A/B `Khronos PBR Neutral`), gọi `configure_cycles_max_quality` (`use_simplify=False`, `texture_limit_render='OFF'`, `volume_biased=False`, `volume_bounces=8–16`, `transparent_max_bounces>=32`, `OIDN HIGH/ACCURATE`), chọn `COMP_04 preset="clean" | "cinematic_backlit"` (`Streaks`/`Sun-Wash Blur`/`SCREEN` Flare mờ), **`ENABLE_VIGNETTE=0`**, không grain/LUT/aberration.
8. **5 file đầu ra & GitHub Sync (Rule #8):** Xuất đủ `01_clay`, `02_mist`, `03_raw`, `04_comp`, `00_breakdown_4pass.png` vào `renders\`. Mọi sửa đổi `AGENTS.md`, `Memory/`, `.agents/skills/`, `scripts/` đồng bộ lên `cthanhdev/blender-cinematic-4pass-skills` qua nhánh → `CHANGELOG.md` → PR.

---

## 2. Auto-Flow 8 Pha (tương ứng 3 Wave Swarm — không cần gõ `/`)

| Pha / Wave | Skill kích hoạt | Đọc kèm (chỉ khi vào pha) | Đầu ra / Cổng |
| :---: | :--- | :--- | :--- |
| **0–1** *(Wave 0)* | `scene-director` | `reference-analysis-template.md` | Master Ref (`2.39:1`) → **Cổng #0** → Scene Contract |
| **2** *(Wave 1)* | `asset-catalog` | `Memory/reference-models.md` | Tìm/tải qua `/browser`, cập nhật `_Asset_Catalog\` → **Cổng #1** |
| **3** *(Wave 1)* | `blender-cinematography` + `blender-clay-mist` | `Memory/reference-structure.md` | `CAM_*` (`2.39:1`), `COL_Blocking`, `preview_01_layout.png` |
| **4** *(Wave 2)* | `scene-director` + `blender-clay-mist` | `Memory/reference-4pass.md` | `mixer` + `articulation` + `mask_seam`, `01_clay` + `02_mist` + `validate_gate(gate2)` → **Cổng #2** |
| **5** *(Wave 3)* | `blender-lookdev` + `blender-clay-mist` | `Memory/reference-lighting.md` | `multi_uv_shader` + `COMP_04` (`clean` / `cinematic_backlit`, 19 socket, `ENABLE_VIGNETTE=0`) → `03_raw`, `04_comp` |
| **6–7** *(Wave 3)* | `scene-director` + `blender-lookdev` | `visual-match-checklist.md` | Compare Loop (`≤2×3`), `validate_gate(final)` + 5 file + dọn `.blend` |

> Nếu phiên chạy kèm `/swarm`: kích hoạt thêm **`blender-swarm-orchestrator`** (Collection Locking, Write Token, tổ soi `@micro-inspector` lưới `2×3`).  
> **Chống quên trên phiên dài:** Gợi ý `/compact` (hoặc mở phiên mới) ngay sau mỗi Cổng duyệt đã OK; `GATE_CHECK.md` trên đĩa giữ nguyên toàn bộ trạng thái.
