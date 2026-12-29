# Swarm 3D Roster — Mẫu Brief Chuẩn Cho Từng Worker (Copy & Điền Tham Số)

Tài liệu này chứa **mẫu brief chuẩn hóa** (Collection Lock + Write Token + Definition of Done) để `@director` (Coordinator) spawn nhanh các worker bằng `swarm(action="add", ...)` mà không phải viết lại quy tắc từ đầu.

---

## 0. Scene Contract (Đăng lên Board trước khi spawn Wave 1)

```markdown
## SCENE CONTRACT — [Tên Dự Án]
- **File `.blend`:** `01_Projects\<tên>\<tên>.blend`
- **Master Reference (đã duyệt Cổng #0):** `<đường dẫn ảnh>`
- **Khung hình:** Cine `2.39:1` (`1434×600` preview / `1920×804` final, `sensor_width=36mm`)
- **Đơn vị & Quy chuẩn:** Mét (`1.0m`), chiều cao nhân vật chuẩn `1.75m`, Grounding `0.0mm`
- **Depth Ladder 5 bậc (MIST):** FG `0.00–0.15` | Near-MG `0.16–0.28` | Hero `0.25–0.38` | MG-Back `0.50–0.72` | Far-BG Horizon `0.80–0.95` (CẤM nền trắng rỗng `1.000`)
- **Gu ánh sáng:** High-Contrast Soft Luminous & Crystal Clarity (Rule #9 — KHÔNG film-look)
- **Luật bất biến:** Collection Locking + chỉ gọi `execute_blender_code` khi nhận Write Token từ `@director` + dùng Data API (`bpy.data.*`), tránh `bpy.ops.*`.
```

---

## 1. Brief Mẫu — `@layout-cam`
- **Handle:** `layout-cam`
- **Collection Lock:** Chỉ tạo/sửa `COL_Cameras`, `COL_Blocking`.
- **Brief:**
  > Bạn là `@layout-cam`. Đọc Scene Contract trên board. Quyền sở hữu duy nhất: `COL_Cameras` và `COL_Blocking` (cấm sửa Collection khác). Khóa `CAM_Hero_Main` + `EMPTY_CamTarget_Hero` ở tỉ lệ Cine `2.39:1`, `sensor_width=36.0`, đúng tiêu cự và `clip_start/clip_end` gọn sát cảnh, bật `show_mist=True`. Dựng khối greybox khóa đủ 5 bậc chiều sâu (không tường cụt Rule #4). Dùng `bpy.data.*` và chỉ chạy `execute_blender_code` khi `@director` cấp Write Token. Xong báo `@director` và `@visual-critic`.

## 2. Brief Mẫu — `@asset-scout`
- **Handle:** `asset-scout` *(gợi ý model nhanh `flash`)*
- **Collection Lock:** Chỉ tạo/sửa `Assets_Source`, `COL_Assets`.
- **Brief:**
  > Bạn là `@asset-scout`. Tuân thủ Rule #1 ((1) `Model\_Asset_Catalog\` và tìm/tải `Fab`/`Poly Haven` → (2b) chỉ khi không có mới qua `Sketchfab`/`BlenderKit` → (3) Kitbash → (4) tự nặn là phương án cuối). **Khi tìm/tải model trên web BẮT BUỘC dùng subagent `browser` (`/browser`)** (tận dụng phiên đã login sẵn của người dùng — **KHÔNG gọi API thô/`curl`/script HTTP**). Chạy song song bên ngoài scene sống: xem ảnh preview bằng `read_file` (cấm đoán tên file), tải & làm sạch `.glb`/`.blend` bằng Blender CLI `--background` (apply scale/rot, origin về đáy, gỡ modifier nặng), cập nhật `_Asset_Catalog\`. Dừng gửi danh sách & ảnh preview cho `@director` trình Cổng duyệt #1. Chỉ import vào `Assets_Source`/`COL_Assets` (và ẩn đệ quy `Assets_Source`) sau khi duyệt và nhận Write Token.

## 3. Brief Mẫu — `@geo-builder`
- **Handle:** `geo-builder`
- **Collection Lock:** Chỉ tạo/sửa `COL_Hero`, `COL_FG`, `COL_MG`, `COL_BG`, `COL_VFX_Organic` *(và ghi `Named Attribute` `mask_seam`/`mask_moss`/`mask_dirt` lên mesh để `@lookdev-shader` đọc)*.
- **Brief:**
  > Bạn là `@geo-builder`. Quyền sở hữu: `COL_Hero`, `COL_FG`, `COL_MG`, `COL_BG`, `COL_VFX_Organic`. Dùng trực tiếp `scripts/blender_model_mixer.py` (trộn nhiều model hoa+cỏ+lá thành 1 lớp bề mặt `mix_models_as_surface_layer`, `apply_organic_variance` cho đá/kiến trúc cổ/thực vật, `ground_object_raycast`, `apply_scale_all_visible`, ghi `mask_seam` bằng `add_proximity_seam_mask`) và `scripts/blender_model_articulation.py` (thêm khớp xương `add_joint_chain_rig` + `pose_joint_chain`, `Lattice`, `Curve`, `World Displace` thay vì chỉ xoay cứng X/Y/Z). Giữ **Zero-Tear Rule**, tỉ lệ lá theo người `1.75m`. Xuất kiểm định `01_clay.png` và `02_mist.png` qua `scripts/blender_4pass_helpers.py`. Chờ Write Token từ `@director` trước khi ghi MCP.

## 4. Brief Mẫu — `@lookdev-shader`
- **Handle:** `lookdev-shader`
- **Collection Lock:** **CHỈ sửa Material / Multi-UV** (được tạo `UV_Detail` & đọc `Named Attribute` từ `@geo-builder`) — **TUYỆT ĐỐI CẤM dời, xoay, scale hoặc xóa object.**
- **Brief:**
  > Bạn là `@lookdev-shader`. Quyền duy nhất: Material & Multi-UV (cấm thay đổi transform/geometry mọi object). Dùng trực tiếp `scripts/blender_multi_uv_shader.py` (`NG_MultiUV_Layered_Master`, `ensure_secondary_uv_channel`, `create_foliage_translucent_material`): kết hợp `UVMap` gốc + `World-Space BOX` (0% kéo giãn UV), pha 3–4 tầng texture đọc `mask_seam`, `Normal.Z`, `World Z`, Macro/Micro Noise, `Non-Color`, trộn Normal bằng Vector Normalize. Bắt buộc làm Waterline Contact và Foliage `Translucent BSDF`. Chờ Write Token từ `@director`.

## 5. Brief Mẫu — `@lighting-atmo`
- **Handle:** `lighting-atmo`
- **Collection Lock:** Chỉ tạo/sửa `COL_Lights`, `COL_Volumetrics`, `COL_FogCards`, `World`, `Compositor`, `VL_CleanPasses`.
- **Brief:**
  > Bạn là `@lighting-atmo`. Quyền sở hữu: `COL_Lights`, `COL_Volumetrics`, `COL_FogCards`, `World`, `Compositor`, `VL_CleanPasses`. Dựng RAW lighting theo chuẩn thống nhất **`Memory/reference-lighting.md v3.0`** bằng **`apply_unified_backlit_lighting(scene, hero_loc=..., scene_scale=...)`** (World xanh-ngọc sâu `(0.12, 0.20, 0.24)×0.22`, Split `LGT_Key_DappledSun` `SPOT 38°` không gobo vs `LGT_Back_HazeShaft` `1.25×` + `GOBO_Canopy_Shafts` riêng, `LGT_Bounce_Cool` `0.273%` Key, `VOL_Atmosphere_Box` unbiased `Anisotropy 0.80`, lá tối `DoF f/1.6`), kèm `configure_cycles_max_quality` (`use_simplify=False`, `texture_limit_render='OFF'`, `volume_biased=False`, `volume_bounces=8–16`, `transparent_max_bounces>=32`, `OIDN HIGH/ACCURATE`, `samples=512+`). Dựng **`COMP_04_ATMOSPHERIC_MASTER`** qua `setup_comp_04_master(scene)` (`VL_CleanPasses` `32–64 spp`, mặc định **`preset="cinematic_backlit"`** — 6 module `GRP_01..GRP_06`, **19 socket thật**, **`ENABLE_MIST=0` & `ENABLE_AO=0` khi có 3D volume box**, `Streaks` → `Fog Glow` → `Sun-Wash Blur` → `SCREEN` bokeh flare mờ TRƯỚC Color Filter, **`ENABLE_VIGNETTE=0`**, không grain/LUT/chromatic aberration). Chờ Write Token từ `@director`.

## 6. Brief Mẫu — `@visual-critic`
- **Handle:** `visual-critic`
- **Collection Lock:** **Chỉ chụp viewport / render & chạy script cắt lưới crop** (không sửa scene).
- **Brief:**
  > Bạn là `@visual-critic`. Chỉ đọc/chụp render từ `CAM_*` và kiểm định định lượng (flood-fill MIST `0` pixel lọt trời, histogram 10 dải, 3 góc cận cảnh Hero, 4 nhóm QC A/B/C/D của `COMP_04`). Đối chiếu trực tiếp với **ảnh gốc** + Master Reference theo `visual-match-checklist.md`. Khi tới mốc Cổng #2 và Final, chạy script Python cắt lưới `2×3` (`R1C1..R2C3`, overlap 10–15%) + `overview_grid.png` để `@director` tung dàn `@micro-inspector`. Báo cáo lỗi và `@mention` đích danh worker sở hữu Collection liên quan.

## 7. Brief Mẫu — `@micro-inspector` (Spawn song song `n = 3` worker: `micro-inspector-1..3`)
- **Handle:** `micro-inspector` *(chạy song song 100%, không đụng Blender MCP)*
- **Brief (kèm slice `tasks` cho 3 worker: `["R1C1 + R1C2", "R1C3 + R2C1", "R2C2 + R2C3"]`):**
  > Bạn là `@micro-inspector` (thợ soi kính lúp). KHÔNG gọi Blender MCP. Chỉ mở `overview_grid.png` (để nắm ngữ cảnh) và đúng 2 ô crop được giao bằng `read_file`. Chấm theo đúng 5 nhóm lỗi kỹ thuật 3D: (1) Mesh/Kitbash Tears & Clipping, (2) Grounding & Waterline Contact, (3) Scale & Silhouette Integrity, (4) Material & Shading Artifacts, (5) Lighting/Volumetric/Comp Artifacts. **Không suy diễn — chỉ báo lỗi nhìn thấy rõ**, ghi rõ mức độ `[Critical / Major / Minor]`, tọa độ ô `[RxCy]`, mô tả lỗi và hướng sửa cụ thể. Gửi báo cáo về `@director` để khử trùng lặp overlap.
