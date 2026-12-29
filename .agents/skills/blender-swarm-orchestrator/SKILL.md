---
name: blender-swarm-orchestrator
description: >-
  Kiến trúc điều phối Swarm chuyên dụng cho dựng scene 3D Blender qua Blender Lab MCP
  (`blender_blender`). CHỈ kích hoạt khi người dùng gọi `/swarm` (hoặc phiên đang có
  swarm hoạt động) cho scene 3D để khắc phục Single-Scene Bottleneck bằng Collection
  Locking, Write Token, Phased Handoff (3 Wave khớp 8 pha & 3 Cổng duyệt) và tổ soi
  kính lúp song song `@micro-inspector` trên lưới crop `R2C3` + `overview_grid.png`.
---

# Blender Swarm Orchestrator — Điều Phối Đội Hình 3D Chống Xung Đột

> **Quy tắc kích hoạt:** Chỉ sử dụng khi người dùng chủ động chạy `/swarm` hoặc phiên đã có swarm hoạt động (không tự khởi tạo swarm khi không được yêu cầu). Toàn bộ quy trình vẫn tuân thủ tuyệt đối `Memory/rules.md` (Rule #1–#10), 8 pha (`Pha 0–7`) và **3 Cổng duyệt (#0, #1, #2)**.

---

## 1. Tại sao 3D Swarm cần kiến trúc riêng? (Single-Scene Bottleneck)

Khác với lập trình phần mềm (mỗi worker sửa 1 file code độc lập), toàn bộ worker 3D đều thao tác qua **Blender Lab MCP trên 1 file `.blend` sống duy nhất** và Main Thread của Blender chạy đơn luồng. Nếu để swarm chia việc tự động kiểu mặc định, các worker dễ ghi đè transform, đặt trùng tên object, phá hệ thống đèn hoặc va chạm `bpy.context`.

Do đó, mọi phiên `/swarm` 3D bắt buộc áp dụng **4 Nguyên Tắc Vàng**:
1. **Collection Locking:** Mỗi worker chỉ có quyền tạo/sửa object bên trong Collection được khóa cho vai trò của mình (xem bảng quyền ở [references/swarm-roster.md](./references/swarm-roster.md)).
2. **Write Token (Khóa lượt ghi Blender MCP):**
   - **Chạy SONG SONG 100% thật sự:** Mọi việc chạy *ngoài* scene Blender sống — `@asset-scout` (tìm/tải web, chuẩn hóa `.glb` bằng Blender CLI `--background`), `@director` (phân tích/chốt Scene Contract), và toàn bộ dàn **`@micro-inspector`** (soi ảnh crop song song, chỉ đọc file ảnh).
   - **Ghi TUẦN TỰ theo lượt:** Mọi lệnh `execute_blender_code` vào file `.blend` sống phải do `@director` điều phối lượt ghi rõ ràng và bắt buộc dùng **Data API (`bpy.data.*`, `col.objects.link()`)** thay vì `bpy.ops.*` phụ thuộc selection.
3. **Phased Handoff (3 Wave khớp chặt 8 Pha & 3 Cổng Duyệt):** Không thả toàn bộ 5–7 worker đụng scene cùng lúc.
4. **Chọn đúng quy mô đội hình (Scale-to-Need — Tránh đốt quota oan):**
   - **Swarm Gọn (Scene vừa — 4 vai):** `@director` + `@scene-builder` (gộp layout/geo/lookdev) + `@visual-critic` + `@micro-inspector` (chỉ gọi tại Cổng #2 và Final).
   - **Swarm Full Production (Scene lớn/nhiều công trình — 7+ vai):** Đủ đội hình `1 Coordinator + 5 Specialist + @visual-critic + dàn @micro-inspector`.

---

## 2. Đội Hình Chuẩn Full Production (1 + 5 + 1 + `@micro-inspector`)

| Vai trò (Handle) | Nhiệm vụ cốt lõi | Quyền sở hữu Blender (Collection Lock) | Gợi ý Model |
| :--- | :--- | :--- | :--- |
| **`@director`** *(Coordinator)* | Chốt Master Reference (Cổng #0), viết **Scene Contract** (`2.39:1`, đơn vị mét, cây Collection, Depth Ladder 5 bậc, bảng màu Hex), cấp Write Token, tổng hợp & khử trùng lặp báo cáo `@micro-inspector`. | **Chỉ đọc** (Read-only, không viết `bpy`) | Model mạnh nhất về reasoning |
| **`@layout-cam`** | Khóa `CAM_*` + `EMPTY_CamTarget_*` (`2.39:1`, tiêu cự, DoF, `clip_start/end`), dựng **greybox / blocking** khóa 5 bậc chiều sâu trước khi rải chi tiết. | `COL_Cameras`, `COL_Blocking` | Model tiêu chuẩn |
| **`@asset-scout`** | Chạy song song tìm/tải asset (Rule #1: `_Asset_Catalog\` → Fab/Poly Haven → Sketchfab/BlenderKit), làm sạch `.glb`/`.blend` ngoài CLI (apply scale/rot, origin về đáy, gỡ modifier nặng, cập nhật catalog) rồi import vào scene. | `Assets_Source`, `COL_Assets` | Model nhanh/nhẹ (`flash`) |
| **`@geo-builder`** | Thực hiện **Pha 4A (Compound Kitbashing, Layered Model Mixing `scripts/blender_model_mixer.py`, Articulation/Khớp `scripts/blender_model_articulation.py`, Organic Variance)**, ghi **`Named Attribute` (`mask_seam`, `mask_moss`, `mask_dirt`)** cho shader đọc, dựng `COL_VFX_Organic` và hiệu chuẩn **CLAY + MIST 5 bậc** (`scripts/blender_4pass_helpers.py`). | `COL_Hero`, `COL_FG`, `COL_MG`, `COL_BG`, `COL_VFX_Organic` *(+ ghi `Named Attribute`)* | Model mạnh về Python `bpy` |
| **`@lookdev-shader`** | Dựng **Multi-UV & Multi-Texture PBR** (`scripts/blender_multi_uv_shader.py`: `NG_MultiUV_Layered_Master` kết hợp `UVMap` + `World BOX`, đọc trực tiếp `mask_seam` từ `@geo-builder`), Waterline Contact, Foliage `Translucent BSDF`. **CẤM tự ý dời vị trí/xoay object** (nhưng được tạo `UV_Detail` / đọc `Named Attribute`). | **Material / Multi-UV / đọc `Named Attribute`** | Model tiêu chuẩn |
| **`@lighting-atmo`** | Dựng ánh sáng thống nhất **`reference-lighting.md v3.0`** (`apply_unified_backlit_lighting`, World xanh-ngọc sâu, Split `Key SPOT` vs `Back Haze + GOBO`, `LGT_Bounce_Cool` `0.273%` Key, `VOL_Atmosphere_Box` unbiased, `configure_cycles_max_quality`), **`VL_CleanPasses`** và **`COMP_04_SCENE_ROOT → COMP_04_MASTER` (6 `GRP_*` + 19 controls, mặc định `cinematic_backlit`, `ENABLE_MIST=0` w/ 3D vol)**. | `COL_Lights`, `COL_Volumetrics`, `COL_FogCards`, `World`, `Compositor`, `VL_CleanPasses` | Model mạnh về thẩm mỹ / Vision |
| **`@visual-critic`** | Render preview từ `CAM_*` sau mỗi Wave, đối chiếu ảnh gốc + `visual-match-checklist.md`, kiểm tra flood-fill MIST & 3 góc cận cảnh Hero, `@mention` đích danh worker sai sửa. | **Chỉ chụp viewport / render** | Model mạnh về Vision & Critique |
| **`@micro-inspector`** *(Nhóm song song)* | **Thợ soi kính lúp:** Mỗi worker nhận `1–2` ô crop (`R1C1..R2C3`) kèm `overview_grid.png`, chấm đúng 5 nhóm lỗi kỹ thuật 3D, **không suy diễn**, chỉ báo lỗi thấy rõ kèm tọa độ ô. | **Không đụng Blender** (chỉ `read_file` ảnh) | Model mạnh về Vision (hoặc `flash` để tiết kiệm quota) |

---

## 3. Luồng Chạy 3 Wave (Phased Handoff) Khớp 8 Pha & 3 Cổng Duyệt

### Wave 0 — Chuẩn Hóa & Scene Contract (Pha 0–1)
- `@director` hoàn thành Pha 0 (chuẩn hóa/mix Master Reference) → dừng **Cổng duyệt #0 (`Reference Gate`)**.
- Sau khi người dùng OK, `@director` viết **Scene Contract** (theo `reference-analysis-template.md` + khóa cây Collection) lên board.

### Wave 1 — Song Song Thực: Layout Camera & Chuẩn Bị Asset (Pha 2–3)
- Chạy **đồng thời**:
  - `@layout-cam` khóa `CAM_*` (`2.39:1`) + dựng `COL_Blocking` trên Blender MCP.
  - `@asset-scout` tra `Model\_Asset_Catalog\` / tải nguồn ngoài / làm sạch `.glb` qua CLI `--background` (không đụng scene sống) → gửi preview chờ **Cổng duyệt #1 (`Model Gate`)**.
- `@visual-critic` chụp `preview_01_layout.png` kiểm tra góc máy & Depth Ladder.

### Wave 2 — CLAY & MIST Mastery + Tổ Soi `@micro-inspector` (Pha 4)
1. `@asset-scout` nhận Write Token để import asset đã duyệt vào `Assets_Source` / `COL_Assets` (ẩn đệ quy `Assets_Source`).
2. `@geo-builder` nhận Write Token thực hiện **Bước 4A (Compound Architecture Kitbashing + Multi-Layer Stacking)**, dựng `COL_VFX_Organic`, chuẩn bị `01_clay.png` (kèm 3 góc cận cảnh Hero) và `02_mist.png` (5 bậc, flood-fill `0` pixel lọt trời, chống nền trắng `1.000`).
3. `@visual-critic` cắt lưới crop `2×3` (`R1C1..R2C3`, overlap 10–15%) + `overview_grid.png` → tung song song **3 worker `@micro-inspector`** soi toàn bộ ảnh CLAY & MIST.
4. `@director` tổng hợp, khử trùng lặp overlap, xếp hạng `Critical / Major / Minor` → `@geo-builder` sửa sạch mọi lỗi `Critical` → dừng **Cổng duyệt #2 (`CLAY + MIST Gate`)**.

### Wave 3 — RAW, `COMP_04_ATMOSPHERIC_MASTER` & Nghiệm Thu Final (Pha 5–7)
1. `@lookdev-shader` nhận Write Token dựng Multi-Texture PBR + Waterline Contact + Foliage SSS (cấm dời object).
2. `@lighting-atmo` nhận Write Token dựng ánh sáng thống nhất **`reference-lighting.md v3.0`** (`apply_unified_backlit_lighting`, `configure_cycles_max_quality`) + `VL_CleanPasses` + **`COMP_04_SCENE_ROOT → COMP_04_MASTER` (6 `GRP_*` + 19 controls, mặc định `cinematic_backlit`, `ENABLE_MIST=0` w/ 3D vol, `ENABLE_VIGNETTE=0`)**.
3. `@visual-critic` + dàn **`@micro-inspector`** chạy kiểm định cuối (so ảnh gốc + 4 nhóm QC A/B/C/D) → sửa sạch mọi lỗi `Critical/Major`.
4. Xuất đủ **5 file Final** (`01_clay`, `02_mist`, `03_raw`, `04_comp`, `00_breakdown_4pass.png`) + dọn `.blend` (`purge_orphans`).

---

## 4. Giao Thức Tổ Soi Kính Lúp `@micro-inspector` (5 Nhóm Lỗi Bắt Buộc)

Trước khi spawn `@micro-inspector`, dùng Python (`PIL`) cắt ảnh render (`1920×804` hoặc `1434×600`) thành **6 ô lưới 2×3 (`R1C1..R2C3`) có overlap 10–15%** và sinh ảnh **`overview_grid.png`** có khung đỏ + nhãn tọa độ ô. Mỗi worker `@micro-inspector` chỉ đọc `overview_grid.png` + 2 ô được giao và chấm đúng **5 nhóm lỗi**:
1. **Mesh / Kitbash Tears & Clipping:** Hở lưới, lọt trời, xuyên vật thể bất hợp lý, thẻ z-fighting.
2. **Grounding & Waterline Contact:** Vật bay lơ lửng (`> 0.0mm`), nhân vật đứng trần trên mặt nước gương, thiếu wetness/gợn sóng mép nước.
3. **Scale & Silhouette Integrity:** Lệch tỷ lệ so với người `1.75 m` (miniature effect), tán lá cục vuông lỗi Alpha, edge tangent cắt mép khung.
4. **Material & Shading Artifacts:** Texture hồng (missing), vật thể lớn chỉ phủ 1 chất liệu đơn điệu nhìn tù, bề mặt nhựa giả hoặc cháy sáng.
5. **Lighting, Volumetric & Comp Artifacts:** Đốm đen speckles trong vùng god-rays, Mist banding, nền trắng rỗng `1.000` cắt cụt chân trời, crushed blacks ở FG.

> **Mẫu Brief chuẩn cho từng worker & cấu hình chi tiết:** Xem đầy đủ tại [references/swarm-roster.md](./references/swarm-roster.md).
