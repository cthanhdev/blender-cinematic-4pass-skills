# Changelog

Mọi thay đổi đáng chú ý của bộ skill, memory và rules được ghi lại rõ ràng tại file này (theo chuẩn [Keep a Changelog](https://keepachangelog.com/vi/1.1.0/)).

---

## [2.0.1] - 2026-12-29

### Fixed (Vá 5 lỗ hổng thực tế trong helper `v3.0`, `validate_gate.py` & `sun_corner`)
- **`scripts/blender_4pass_helpers.py`:**
  - `setup_comp_04_master(scene)` tự động bật **`scene.render.use_compositing = True`** *(trước đây khi gọi sau pass `RAW`/`CLAY`, compositor bị bỏ qua âm thầm và trả về ảnh raw `4.5×` thay vì `COMP_04` `~100×`)*.
  - **`sun_corner` mirroring cho optical FX:** `_build_grp_04_atmospheric_glow` và `_build_flare_orb_chain` hiện ánh xạ đối xứng cả 4 bokeh flare orbs + `Streaks Angle` theo góc nắng `sun_corner` *(UL/UR/LL/LR)*; giữ nguyên bit-exact tọa độ cũ khi `sun_corner=(0.08, 0.90)`.
  - `apply_unified_backlit_lighting(..., clear_existing=True)` mở rộng dọn sạch cả `VOL_*` cũ (như `VOL_GodRayBeam*`) và mọi mesh chỉ xuất `Volume` trong `COL_Volumetrics`.
  - `GOBO_Canopy_Shafts` tắt `visible_diffuse`, `visible_glossy`, `visible_transmission`, `visible_volume_scatter` *(chỉ giữ `visible_shadow=True`)* để không phản chiếu mảng đen lên mặt nước/kính hoặc chặn tia gián tiếp.
- **`scripts/validate_gate.py`:**
  - Bổ sung kiểm tra **`compositing_enabled`** (`scene.render.use_compositing=True`) và **`comp_04_root_wiring`** (`COMP_04_MASTER` `Image`/`Mist` inputs & root `NodeGroupOutput` phải được nối link).
  - Mở rộng **`no_double_fog`** quét đệ quy mọi sub-collection trong `COL_Volumetrics` và mọi mesh volume-only đang active trong scene.
- **`.agents/skills/blender-lookdev/SKILL.md`:** Đồng bộ ghi chú `Fake Bounce Lighting` theo chuẩn `v3.0` (`~0.273%` Key, tắt `visible_camera`).
- **Kiểm chứng thực tế:** Regression suite (9/9 assertions trong Blender 5.3.1), kiểm thử **`scene_scale=3.0` + dời `hero_loc=(10, -5, 2)`** (`MAE=0.00511` so với `scale=1.0`, `ratio=104.9×`), rebuild `_Lighting_Test_v23` (`MAE=0.00771` so với ảnh mục tiêu, `ratio=98.8×`), và `validate_gate.py --gate final` → **`PASS (fail=0, warn=0)`** trên đủ 18 kiểm tra.

---

## [2.0.0] - 2026-12-29

### Changed & Fixed (Thống nhất chuẩn ánh sáng `v3.0` + Vá bug gốc Blender 5.3.1 `COMP_04` `NodeGroupInput=0`)
- **`scripts/blender_4pass_helpers.py`:**
  - Thêm hàm dùng lại 1 dòng **`apply_unified_backlit_lighting(scene, hero_loc=..., scene_scale=...)`**: xóa sạch đèn/gobo/volume cũ và dựng đúng rig chuẩn `v3.0` (World xanh-ngọc lục bảo `(0.12, 0.20, 0.24)×0.22`, `LGT_Key_DappledSun` `SPOT 38°` không gobo `8800 W × s²`, `LGT_Back_HazeShaft` `SPOT 58°` `1.25×` Key + `GOBO_Canopy_Shafts` `Object` coords `Noise 3.6` `Ramp 0.44..0.56`, `LGT_Bounce_Cool` `0.273%` Key tắt glossy/vol/cam, `VOL_Atmosphere_Box` `Anisotropy 0.80` `density = 0.030 / s`, `AgX - Base Contrast`, `WB 6500K`).
  - **Vá bug nghiêm trọng Blender 5.3.1 trong `setup_comp_04_master`:** Bọc `COMP_04_ATMOSPHERIC_MASTER` làm node instance **`COMP_04_MASTER`** bên trong **`COMP_04_SCENE_ROOT`** và gán trực tiếp cả **19 control sockets** lên `master_node.inputs[k].default_value` *(trước đây gắn `NodeGroupInput` trực tiếp ở root `scene.compositing_node_group` khiến Blender 5.3.1 âm thầm trả `0.0` cho mọi FX/Contrast/ColorBalance!)*.
  - Đổi mặc định `setup_comp_04_master(scene)` sang **`preset="cinematic_backlit"`**, mặc định **`enable_mist=False` (`mist_strength=0.0`)** và **`enable_ao=False`** khi dùng 3D volume box để triệt tiêu lỗi **Double Fog** rửa trôi bóng tối.
  - Chuyển chuỗi 4 đốm **`SCREEN` bokeh lens flare orbs + sun veil** vào `GRP_04_ATMOSPHERIC_GLOW` (chạy **TRƯỚC** `GRP_05_COLOR_BALANCE`) và bổ sung `Gamma=(1.000, 1.002, 0.998)` khớp chính xác ảnh chuẩn.
- **`scripts/validate_gate.py`:**
  - Bổ sung kiểm tra **`no_root_group_input_bug`** (bắt lỗi `NodeGroupInput` ở cấp root `scene.compositing_node_group`) và **`no_double_fog`** (cảnh báo khi bật `ENABLE_MIST=1, MIST_STRENGTH>0.10` đè lên 3D `VOL_Atmosphere_Box`).
  - Hỗ trợ đọc giá trị live từ `COMP_04_MASTER.inputs[...]` và cập nhật thông báo sang `reference-lighting v3.0`.
- **Viết lại thống nhất `Memory/reference-lighting.md` → `v3.0`** (loại bỏ toàn bộ mâu thuẫn giữa chuẩn daylight cũ và backlit target, kèm bảng quy đổi `scene_scale` và chỉ số benchmark `p05..p99 / darkRGB / midRGB / hiRGB`).
- **Đồng bộ toàn bộ docs & skills sang `v3.0`:** `AGENTS.md`, `Memory/reference-4pass.md`, `Memory/rules.md`, `Memory/style-lessons.md`, `Memory/GATE_CHECK_TEMPLATE.md`, `.agents/skills/blender-lookdev/SKILL.md`, `.agents/skills/blender-clay-mist/SKILL.md`, `.agents/skills/blender-cinematography/SKILL.md`, `.agents/skills/scene-director/SKILL.md`, `.agents/skills/scene-director/references/reference-analysis-template.md`, `.agents/skills/scene-director/references/visual-match-checklist.md`, `.agents/skills/blender-swarm-orchestrator/references/swarm-roster.md`.
- **Kiểm chứng thực tế trên Blender 5.3.1 OptiX GPU (`_Lighting_Test_v23`, `1434×600`, `volume_biased=False`, `volume_bounces=8`, `transparent_max_bounces=32`):**
  - `validate_gate.py --gate final` → **`PASS (fail=0, warn=0)`**.
  - Khớp ảnh chuẩn người dùng với sai số RGB `≤ 0.004` (`p05=0.001, p10=0.005, p50=0.201, p90=0.498, p99=0.813, p90/p10=104.1×`, `meanRGB=[0.170, 0.249, 0.224]`, `darkRGB=[0.000, 0.031, 0.044]`, `midRGB=[0.109, 0.223, 0.206]`, `hiRGB=[0.746, 0.767, 0.667]`).

---

## [1.9.4] - 2026-12-29

### Fixed (Đồng bộ nhất quán thông số `v1.9.2` / `v2.3` giữa Code, Memory & Skills)
- **`scripts/blender_4pass_helpers.py`:** Sửa comment cũ `# 18 centralized real control sockets` → **`# 19 centralized real control sockets`** khớp thực tế API (đã kiểm chứng trên Blender 5.3.1: `linked=19, unlinked=[]`).
- **Đồng bộ quy tắc `Fake Bounce` giữa `Memory/reference-lighting.md` (mục 4C), `Memory/reference-4pass.md` và `.agents/skills/blender-lookdev/SKILL.md`:** mặc định tắt `Volume Scatter` & `Glossy`, chỉ tắt `Multiple Importance` khi thấy đốm sáng lỗi (kèm kiểm tra `hasattr` trên Blender 5.3).
- **`Memory/reference-lighting.md`:** gỡ tag lịch sử `[BS, sửa lỗi v1]` → `[BS]`; bổ sung lưu ý tỉ lệ mật độ `VOL_Atmosphere_Box` (`density ~0.030` chỉ cho test box hẹp `10–15 m`, ngoại cảnh rộng tính theo $T = e^{-\text{density} \times d}$) và mức năng lượng khởi điểm `LGT_Back_HazeShaft` (`~1.25×` Key) ở mục **4F**.
- **`.agents/skills/blender-clay-mist/SKILL.md`:** cập nhật `transparent_max_bounces` (`24–32` → **`>= 32`**).
- **`Memory/style-lessons.md`:** thêm chú thích chuẩn hiện tại `v1.9.2` (`>= 32` bounces, `32–64 spp`) cạnh ghi chép lịch sử cũ để tránh AI chép nhầm số cũ khi đọc trước khi dựng scene.

---

## [1.9.3] - 2026-12-29

### Removed & Changed (Gỡ bỏ hoàn toàn nguồn tham chiếu cũ & đồng bộ chuẩn ánh sáng `v2.3`)
- **Xóa sạch 100% mọi tham chiếu nguồn video bên ngoài cũ** (bảng 10 video mục 10, toàn bộ tag chú thích nguồn video và tên gọi cũ) khỏi toàn bộ hệ thống tài liệu `.md` (`AGENTS.md`, `CHANGELOG.md`, `README.md`, `Memory/`, `.agents/skills/` và các báo cáo phân tích dự án không bị khóa).
- **Nâng cấp `Memory/reference-lighting.md` lên `v2.3`:** chỉ giữ hai nhãn nguồn `[GU]` (gu mặc định & preset đã kiểm chứng theo Rule #9) và `[BS]` (đã kiểm chứng trên Blender 5.3.1); nhấn mạnh quy trình ánh sáng mới nhất (**Preset `Cinematic Backlit Dappled-Sun`** tách đôi `LGT_Key_DappledSun` vs `LGT_Back_HazeShaft + GOBO_Canopy_Shafts` mục 4F, **`COMP_04` Optical FX `preset="clean" | "cinematic_backlit"`** mục 7, **`configure_cycles_max_quality`** với `volume_biased=False`, `volume_bounces=8–16`, `transparent_max_bounces>=32`, `texture_limit_render='OFF'`, `ENABLE_VIGNETTE=0`).
- **Đồng bộ các chỗ thông số cũ còn sót** sang `v1.9.2` / `v2.3`: sửa `Biased` cũ ở bảng mục 9 `reference-lighting.md`, `16 spp` & `volume_biased=True` cũ ở `blender-clay-mist/SKILL.md`, `Volume Bounces = 2` cũ ở `reference-analysis-template.md`, `14 controls` cũ ở `blender-swarm-orchestrator/SKILL.md` và `README.md`, cùng `v2.2 → v2.3` trên `AGENTS.md`, `Memory/GATE_CHECK_TEMPLATE.md`, `scripts/validate_gate.py` và các skill liên quan.

---

## [1.9.2] - 2026-12-29

### Upgraded (Mở Max Chất Lượng Toàn Hệ Thống — Uncapped Cycles & Catalog)
- **`scripts/blender_4pass_helpers.py`:**
  - Thêm hàm **`configure_cycles_max_quality(scene, samples=512, resolution_4k=False, volume_bounces=8, transparent_max_bounces=32)`** cấu hình Cycles Blender 5.3.1 mức tối đa không bóp chất lượng: `use_simplify = False`, `texture_limit = 'OFF'`, `texture_limit_render = 'OFF'`, `gl_texture_limit = 'CLAMP_OFF'`, **`volume_biased = False`** *(unbiased null scattering)*, **`volume_bounces = 8–16`**, **`transparent_max_bounces >= 32`**, `max_bounces = 16`, `OpenImageDenoise (RGB_ALBEDO_NORMAL, HIGH, ACCURATE)`, `Adaptive Sampling 0.008`, `filter_width = 1.3`.
  - Nâng `configure_mist_pass` lên `transparent_max_bounces >= 32` và `VL_CleanPasses` mặc định từ `16 spp` → **`32 spp`** (khuyến nghị `32–64 spp`).
- **`scripts/validate_gate.py`:**
  - Thêm kiểm tra **`no_texture_throttle`** xác nhận `use_simplify = False` và `texture_limit_render = 'OFF'` (bảo đảm không có script nào âm thầm hạ phân giải texture).
  - Nâng ngưỡng tối ưu `transparent_max_bounces >= 32` (cảnh báo `< 32`, lỗi `< 16`) và đồng bộ thông báo sang `reference-lighting v2.2`.
- **Đồng bộ toàn bộ tài liệu & skill sang chuẩn Max Quality (`v1.9.2`):** `AGENTS.md`, `Memory/reference-lighting.md`, `Memory/reference-4pass.md`, `Memory/rules.md`, `Memory/GATE_CHECK_TEMPLATE.md`, `Memory/style-lessons.md`, `.agents/skills/blender-lookdev/SKILL.md`, `.agents/skills/blender-clay-mist/SKILL.md`, `.agents/skills/scene-director/SKILL.md`, `.agents/skills/scene-director/references/visual-match-checklist.md`, `.agents/skills/asset-catalog/SKILL.md`, `.agents/skills/blender-swarm-orchestrator/references/swarm-roster.md`.
- *(Local `Model/_Asset_Catalog/scripts/`, không đẩy GitHub)*: Nâng `render_preview.py` & `03_run_batch.py` lên `CLAMP_OFF`, `use_simplify = False`, `shadow_pool_size = '2048'`, `shadow_resolution_scale = 1.0`, `64 samples`, JPEG `95`, bỏ ép `CLAMP_512` và bỏ timeout cứng (`timeout = None` khi `0`).

---

## [1.9.1] - 2026-12-29

### Removed & Changed
- **Gỡ bỏ toàn bộ ràng buộc/ghi chú giới hạn cấu hình máy cũ (`RTX 3050 4 GB VRAM`, `RAM 15,7 GB`, `máy yếu`, `simplify_texture_limit`, `volume_bounces_vram`)** khỏi toàn bộ hệ thống để không bóp chất lượng hoặc làm trì trệ pipeline:
  - `scripts/validate_gate.py`: gỡ kiểm tra `volume_bounces_vram` (giữ kiểm tra tính đúng API Blender 5.3 `volume_biased_sync`).
  - `.agents/skills/asset-catalog/SKILL.md`: gỡ ép `simplify_texture_limit='1024'/'512'` và timeout cứng 60s/240s khi render preview catalog.
  - Đồng bộ gỡ nhắc cấu hình máy trên: `Memory/reference-4pass.md`, `Memory/reference-lighting.md`, `Memory/reference-models.md`, `Memory/rules.md`, `Memory/style-lessons.md`, `.agents/skills/blender-clay-mist/SKILL.md`, `.agents/skills/blender-lookdev/SKILL.md`, `.agents/skills/scene-director/SKILL.md`.

---

## [1.9.0] - 2026-12-29 *(Draft / Branch thử nghiệm — chưa merge `main`)*

### Added & Changed (Chuẩn Ánh Sáng `Backlit Dappled-Sun` + Camera Optical FX — `reference-lighting.md v2.2`)
- **Nâng cấp `scripts/blender_4pass_helpers.py` (`setup_comp_04_master` — 6 module, 19 socket thật, 2 preset):**
  - `preset="clean"` *(mặc định)*: sạch trong veo, `Fog Glow` nhẹ, tắt `Streaks / DirBlur / Flare / Vignette`.
  - `preset="cinematic_backlit"`: tích hợp **Directional Light Blur** (`CompositorNodeGlare`, `Type='Streaks'`, **`Streaks Angle=-0.35`** — đúng API Blender 5.3.1), **`Fog Glow`**, **Masked Anisotropic Sun-Wash Blur** (giữ Hero nét căng), **3 đốm Lens Flare bokeh mờ + veil góc nắng (`Mix → SCREEN`)**, và **Color Filter `Bright/Contrast + Lift/Gamma/Gain`** — vẫn giữ **`ENABLE_VIGNETTE=0`**, không grain/LUT/chromatic aberration.
- **Nâng cấp `scripts/validate_gate.py`:** Chấp nhận cả `14` socket cũ lẫn **`19` socket mới** (`linked >= 14, unlinked == []`) và báo cáo trạng thái `ENABLE_STREAKS / ENABLE_DIR_BLUR / ENABLE_FLARE`.
- **Đồng bộ toàn bộ tài liệu & skill liên quan RAW/COMP Lighting:** `AGENTS.md`, `Memory/reference-lighting.md` (`v2.2` — thêm **Mục 4F Split Key vs Back Haze+GOBO** & **Mục 7 Optical FX**), `Memory/reference-4pass.md`, `Memory/rules.md`, `Memory/style-lessons.md` (bài học `_Lighting_Test_BacklitForest`), `Memory/GATE_CHECK_TEMPLATE.md`, `.agents/skills/blender-lookdev/SKILL.md`, `.agents/skills/blender-clay-mist/SKILL.md`, `.agents/skills/blender-cinematography/SKILL.md`, `.agents/skills/scene-director/references/reference-analysis-template.md`, `.agents/skills/scene-director/references/visual-match-checklist.md`, `.agents/skills/blender-swarm-orchestrator/references/swarm-roster.md`.

---

## [1.8.0] - 2026-12-28 *(Draft / Branch thử nghiệm — chưa merge `main`)*

### Added & Changed (Chống quên rule ở gốc: Code > Prompt + State Anchor)
- **Tạo mới `scripts/validate_gate.py`:** Script kiểm định tự động **PASS/FAIL** cho `gate2` (`CLAY + MIST`) và `final` (`RAW + COMP + Breakdown 2×2`) chạy trực tiếp trên Blender 5.3.1 (kiểm tra tỉ lệ Cine `2.39:1`, `sensor_width=36`, ẩn đệ quy `Assets_Source`, `transparent_max_bounces >= 16`, cảnh báo `volume_step_rate`/`max_steps` khi `volume_biased=False`, `volume_bounces <= 2`, `VL_CleanPasses`, đủ 6 module `GRP_01..GRP_06`, đủ 14 socket wired, **`ENABLE_VIGNETTE=0`**, thống kê dải xám/white `1.000` của `02_mist.png`, và đủ 5 file đầu ra).
- **Đồng bộ mặc định code & skill với `reference-lighting.md v2.1`:**
  - `scripts/blender_4pass_helpers.py`: đổi mặc định **`enable_vignette = False`** và **`vignette_strength = 0.0`**.
  - `.agents/skills/blender-lookdev/SKILL.md`: đồng bộ `volume_biased = True`, `Image-plane sky` thuần `Emission` (tắt `Shadow` + `Diffuse`), `White Balance 6500K`, `AgX - Base Contrast` / `Khronos PBR Neutral`, `filter_width = 1.2–1.4`, `ENABLE_VIGNETTE = 0` và bước gọi `scripts/validate_gate.py`.
- **Tạo mới `Memory/GATE_CHECK_TEMPLATE.md`:** Checklist vật lý 1 trang copy vào `01_Projects\<tên>\GATE_CHECK.md` — AI bắt buộc tick `[x]` kèm bằng chứng trước mỗi Cổng `#0 / #1 / #2 / Final` (neo rule vào cuối context, chống mất trí nhớ sau `/compact` hoặc restart server).
- **Tái cấu trúc `AGENTS.md` gọn sắc (~1.000 tokens):** Đưa **8 HARD RULES nhị phân `PASS/FAIL`** lên đầu file thay vì đoạn văn dài, kèm bảng Auto-Flow 8 pha / 3 Wave gọn để giữ attention cao nhất trong phiên dài.

---

## [1.7.4] - 2026-12-28

### Changed
- **Bổ sung quy tắc bắt buộc dùng subagent `browser` (`/browser`) khi tìm & tải model trên web (Rule #1):** Tận dụng phiên trình duyệt đã đăng nhập sẵn của người dùng (`Fab`, `Poly Haven`, `Sketchfab`, `BlenderKit`), cấm gọi HTTP API thô/`curl`/script không có session login.
  - Đồng bộ trên: `AGENTS.md`, `Memory/rules.md`, `Memory/reference-models.md`, `.agents/skills/asset-catalog/SKILL.md`, `.agents/skills/scene-director/SKILL.md`, `.agents/skills/blender-swarm-orchestrator/references/swarm-roster.md`.

---

## [1.7.3] - 2026-12-28

### Removed & Changed
- **Gỡ ghi chú quy trình tách Layer tham chiếu (`STEPS_FLOW.md` + `LAYER_STATE.md` / `L0 → L6`) khỏi `Memory/style-lessons.md`:** Quay lại hoàn toàn quy trình **8 pha (Pha 0–7) + 3 Wave Swarm (`Wave 1 → Gate #1 → Wave 2 → Gate #2 → Wave 3`)** theo đúng `AGENTS.md` và `blender-swarm-orchestrator/SKILL.md`.

---

## [1.7.2] - 2026-12-28

### Changed & Fixed
- **Nâng cấp `Memory/reference-lighting.md` lên bản `v2.1` (Trong trẻo, mềm, có chiều sâu, KHÔNG film look) — đã kiểm chứng trực tiếp trên API Blender 5.3.1:**
  - Sửa hướng dẫn `volume_step_rate` / `volume_max_steps`: **chỉ có tác dụng khi bật `scene.cycles.volume_biased = True`** (`Render → Volume → Biased`; mặc định `False` là *null scattering*).
  - Sửa `Image-plane sky`: dùng **`Emission` thuần** (không cắm `Base Color`), tắt `Shadow` + `Diffuse` Ray Visibility (giữ `Glossy`/`Transmission` nếu muốn phản xạ trời).
  - Xác nhận & ghi rõ API **White Balance gốc Blender 5.3.1** (`use_white_balance`, `white_balance_temperature=6500`, `white_balance_tint=0`), **`Khronos PBR Neutral`**, **`Thin Film`**, **`object.light_linking`**, **`filter_width=1.2–1.4`**.
  - Kiểm tra thực tế 6 slug HDRI Poly Haven (`puresky`): **cả 6/6 đều đã có bản `1k` local** trong `Model\Packs_Libraries\Poly Haven\` (dùng test nhanh, tải `4K/8K` khi cần bản final).
  - Giải quyết xung đột với **Rule #5 / #6 (`COMP_04_ATMOSPHERIC_MASTER`)**: tách rõ màu Mist (`#A9B9B5`/`#91A5B5`/`#B9AD98`) khỏi tint toàn khung, mặc định tắt Vignette hậu kỳ (ưu tiên 3D shadow blocker), bổ sung quy tắc Alpha-cutout cho lá `Translucent`, hướng `sun_dir` world-space cho rim shader, và bảng ngưỡng `density` theo khoảng cách $T = e^{-\text{density} \times d} > 0.95$.
  - Đã xóa bảng nguồn tham chiếu video cũ trong bản `v2.3` (`[1.9.3]`).

---

## [1.7.1] - 2026-12-28

### Changed
- **Cập nhật thứ tự ưu tiên Rule #1 đồng bộ toàn hệ thống:** **(1) Tái sử dụng `Model\_Asset_Catalog\` và Tìm & tải `Fab` / `Poly Haven`** → **(2b) chỉ khi không có mới qua `Sketchfab` / `BlenderKit` & nguồn miễn phí không login** → **(3) Kitbash ghép nhiều model sẵn có** → **(4) Tự nặn (phương án cuối cùng)**.
  - Đồng bộ trên: `AGENTS.md`, `Memory/rules.md`, `Memory/README.md`, `Memory/reference-models.md`, `.agents/skills/asset-catalog/SKILL.md`, `.agents/skills/scene-director/SKILL.md`, `.agents/skills/blender-swarm-orchestrator/references/swarm-roster.md`.

---

## [1.7.0] - 2026-12-28

### Added, Fixed & Changed
- **Nâng cấp `scripts/blender_4pass_helpers.py` khớp 100% đặc tả `COMP_04_ATMOSPHERIC_MASTER` & vá 3 lỗi thực tế (đã kiểm chứng headless trên Blender 5.3.1):**
  - **6 Module Node Group + 14 socket điều khiển thật (zero dummy sockets):** Triển khai đầy đủ `GRP_01_MIST_GRADING` (kèm desaturation theo `MIST_SATURATION`), `GRP_02_SKY_MASK` (`Env` độc lập + `SKY_MASK_FEATHER`), `GRP_03_AO_INTEGRATION` (`Sky Influence = 0%`), `GRP_04_ATMOSPHERIC_GLOW` (`Quality = 'High'`), `GRP_05_COLOR_BALANCE` (`CONTRAST` + `Type = 'Lift/Gamma/Gain'`), `GRP_06_VIGNETTE_OUTPUT` (đặt tâm theo `hero_center` + bán kính blur tỉ lệ theo độ rộng ảnh `max(16, w * 0.11)`), kèm 4 công tắc `ENABLE_MIST / ENABLE_AO / ENABLE_GLOW / ENABLE_VIGNETTE`.
  - **CLAY override đệ quy xuyên `ShaderNodeGroup`:** `_material_has_alpha_cutout` và `_neutralize_shader_tree_recursive` duyệt đệ quy vào nhóm node lồng nhau (dành cho asset thực vật Poly Haven), clone tạm `node_tree` để **không sửa dữ liệu gốc**, giữ nguyên nhánh `Alpha`, khử sạch `Base Color`/`Diffuse`/`Subsurface`/`Translucent`/`Emission` và tự dọn toàn bộ datablock tạm khi thoát context.
  - **Nhãn bitmap zero-dependency cho `compose_breakdown_2x2`:** Nhánh fallback `numpy` (khi thiếu Pillow) tự vẽ badge `CLAY | MIST | RAW | COMP` sắc nét trực tiếp bằng font bitmap `5×7`.
- **Đồng bộ & tinh gọn tài liệu (Single Source of Truth):**
  - Sửa enum `Quality = 'HIGH'` → `'High'` trong `Memory/reference-4pass.md`.
  - Bổ sung ngoại lệ 1 dòng cho **Isometric / Diorama cô lập** trong Rule #4 (`Memory/rules.md` & `Memory/reference-4pass.md`).
  - Rút gọn phần lặp nguyên văn tại Mục 3 của `AGENTS.md` để trỏ thẳng về `Memory/rules.md` (giảm token lặp cho `/swarm`).
  - Ghi nhận bài học quản lý scene lớn theo Layer khóa chỉ đọc (`LAYER_STATE.md` + `STEPS_FLOW.md` từ `19_TwinArch_Cliff_Citadel`) vào `Memory/style-lessons.md`.
  - Bổ sung `.gitattributes` chuẩn hóa `eol=lf` cho `*.py` và `*.md` trên repo đồng bộ để tránh diff CRLF/LF ảo.
- **Kiểm toán `47` cảnh báo `MISSING_TEX` trong `Model\_Asset_Catalog\catalog.json`:**
  - `20` mục `Rare_Coral_Pack_20` thực sự thiếu toàn bộ ảnh trên đĩa → gắn cờ **`SKIP_MISSING_TEX`** (`UNRESOLVED_MISSING_TEX`) để tránh chọn nhầm (không xóa file gốc).
  - `23` mục `VEG_Meadow_And_Pine` (đã xác nhận **20/20** ảnh có sẵn trong `Poly Haven\`) và `4` mục còn lại → gắn cờ **`RECOVERABLE_TEX`** (`RECOVERABLE_PH_PATH` / `RECOVERABLE_LOCAL_TEX`).

---

## [1.6.0] - 2026-12-28

### Added & Changed (Giữ nguyên 100% ánh sáng gốc `Memory/reference-lighting.md`)
- **Bổ sung thư viện 4 module Python thực thi chuẩn Blender 5.3.1 trong `scripts/`:**
  1. `scripts/blender_model_mixer.py`: Chuẩn hóa khái niệm **Kết hợp / Mix Model thành 1 lớp phủ bề mặt 3D đa tầng** (`NG_Composite_Surface_Mix` — trộn hoa + cỏ + lá rụng + đá vụn theo Noise/Slope/Proximity), **Organic Variance Profiles** (`ROCK`, `ARCH_AGED`, `FOLIAGE`, `DEBRIS`), `ground_object_raycast` (world-space), `apply_scale_mesh_data` / `apply_scale_all_visible`, và `add_proximity_seam_mask` ghi `Named Attribute` (`mask_seam`/`mask_moss`/`mask_dirt`).
  2. `scripts/blender_model_articulation.py`: Chấm dứt kiểu chỉ xoay X/Y/Z cứng — bổ sung **thêm khớp xương chuỗi (`add_joint_chain_rig` + `pose_joint_chain`)** với smooth VertexGroup weights thuần Python, **lồng uốn mềm (`add_lattice_deform`)**, **uốn theo đường cong (`deform_along_curve`)**, và **biến hình đá theo World `DISPLACE` (`add_rock_shape_variation`)**.
  3. `scripts/blender_multi_uv_shader.py`: Hệ thống **Multi-UV + 4-Layer Texture (`NG_MultiUV_Layered_Master`)** kết hợp `UVMap` gốc + `World-Space BOX` / `UV_Detail` (0% kéo giãn UV), pha trộn Slope/Height/Noise + Low-Zone Contact/Waterline + Seam `Named Attribute` + Macro/Micro breakup + Vector Normal Combine + `Non-Color`, cùng `create_foliage_translucent_material` (không nhân đôi Alpha).
  4. `scripts/blender_4pass_helpers.py`: Thực thi 100% đúng Rule #6 trên API Blender 5.3.1 (`apply_clay_override_context` bảo toàn Alpha, `configure_mist_pass`, `VL_CleanPasses`, `COMP_04_ATMOSPHERIC_MASTER` với `Quality='High'`, `'Lift/Gamma/Gain'` RGBA sockets & `Env` Sky Mask độc lập, `compose_breakdown_2x2`).
- **Cập nhật có chọn lọc `Memory/rules.md`, `Memory/reference-structure.md`, `AGENTS.md`, `blender-clay-mist/SKILL.md`, `scene-director/SKILL.md` và `blender-swarm-orchestrator`:**
  - Nêu rõ bản chất **Mix Model = Layered Surface Composition**, **Articulation/Joints**, **Organic Variance Profiles**, **Multi-UV Layering**; mở luồng `Named Attribute` từ `@geo-builder` sang `@lookdev-shader`; sửa 2 lỗi enum Blender 5.3.1 (`'HIGH' → 'High'`, `'LIFT_GAMMA_GAIN' → 'Lift/Gamma/Gain'`).
  - **Không sửa `Memory/reference-lighting.md`** (giữ nguyên hoàn toàn chuẩn ánh sáng hiện có).
- **Sửa lỗi thực tế phát hiện qua test `JadeCanal_Sanctuary`:**
  - `blender_4pass_helpers.py → apply_clay_override_context`: tự động ẩn/bỏ qua `COL_Volumetrics`, `COL_FogCards` và material chỉ xuất `Volume` để hộp volumetric god-ray không bị biến thành khối trắng đặc trên `01_clay.png`.
- **Ảnh minh họa kiểm chứng `v1.6.0` (test trên bản sao `JadeCanal_Sanctuary_v16_test.blend`, giữ nguyên ánh sáng gốc):**
  - ![Before vs After COMP](docs/releases/v1.6.0/compare_before_after_comp.jpg)
  - ![4-Pass Breakdown 2x2](docs/releases/v1.6.0/00_breakdown_4pass.jpg)
  - ![Karst Multi-UV Close-up](docs/releases/v1.6.0/closeup_karst_multi_uv.jpg)
  - ![FG Mix and Articulated Roots Close-up](docs/releases/v1.6.0/closeup_fg_mix_and_joints.jpg)

---

## [1.5.0] - 2026-12-26

### Added & Changed
- **Nâng cấp Pha 4 — CLAY (`Bước 4A: Compound Architecture Kitbashing & Multi-Layer Depth Orchestration`):**
  - Cấm đặt model đơn lẻ kiểu "place-and-done" cho khối Hero/MG chính; bắt buộc **tổ hợp 2–5 model/module** thành kiến trúc mới độc bản có nhịp điệu & độ dày khối, đồng thời **xếp chồng 2–3 sub-layer so le trái–phải / framing-within-framing** và chừa khe không gian vật lý rõ cho MIST & Fog Cards (`Memory/rules.md`, `Memory/reference-4pass.md`, `blender-clay-mist/SKILL.md`, `scene-director/SKILL.md`, `visual-match-checklist.md`).
- **Nâng cấp Bước 4 — COMP lên chuẩn Production (`COMP_04_ATMOSPHERIC_MASTER`):**
  - Chuẩn hóa **`VL_CleanPasses`** (`16 spp`, loại `COL_Volumetrics`/`COL_FogCards`/`Assets_Source`) với **Sky Mask độc lập (`GRP_02_SKY_MASK`, không dùng Mist đơn thuần làm Sky Mask)** để bầu trời có `Sky Influence = 0%` với AO.
  - Chuẩn hóa **2–4 khe Fog Cards** (`Gap 01..04`, `visible_shadow = False`) theo bản đồ MIST.
  - Đóng gói hệ thống **6 Module Node Group trên Blender 5.3 (`GRP_01_MIST_GRADING` → `GRP_06_VIGNETTE_OUTPUT`)** kèm **14 tham số điều khiển thật tập trung** (`MIST_*`, `AO_STRENGTH`, `SKY_MASK_FEATHER`, `GLOW_*`, `CONTRAST`, `COLOR_BALANCE`, `VIGNETTE_STRENGTH`, và 4 công tắc `ENABLE_*`, cấm dummy socket), bảng màu Mist khởi điểm (Neutral `#A9B9B5`, Cool `#91A5B5`, Warm `#B9AD98`), đặt tâm vignette theo Hero, bỏ mặc định `Lens Distortion / Chromatic Aberration` để đồng nhất 100% với **Rule #9**, cùng tiêu chuẩn QC 4 nhóm (A/B/C/D) và tùy chọn xuất `renders/passes/*.exr`.
- **Tạo mới Skill #6 — `blender-swarm-orchestrator` (`.agents/skills/blender-swarm-orchestrator/SKILL.md` + `references/swarm-roster.md`):**
  - Đóng gói kiến trúc Swarm chuyên dụng cho 3D trên Blender Lab MCP giải quyết **Single-Scene Bottleneck**: đội hình **1 Coordinator (`@director`) + 5 Specialist (`@layout-cam`, `@asset-scout`, `@geo-builder`, `@lookdev-shader`, `@lighting-atmo`) + `@visual-critic` + tổ soi kính lúp song song `@micro-inspector`**.
  - Áp dụng **Collection Locking**, **Write Token** (ghi tuần tự cho `execute_blender_code`, song song 100% cho tải/CLI & soi crop), **Phased Handoff (3 Wave khớp 8 Pha & 3 Cổng duyệt)**, 2 cấu hình Swarm (Gọn 4 vai / Full 7+ vai), và giao thức cắt lưới crop `2×3` (`R1C1..R2C3`) + `overview_grid.png` chấm 5 nhóm lỗi kỹ thuật 3D.
- **Đồng bộ & rà soát toàn hệ thống:**
  - Thống nhất toàn bộ tài liệu sang **8 pha (Pha 0–7)** & **3 Cổng duyệt (#0, #1, #2)** (`AGENTS.md`, `scene-director/SKILL.md`, `README.md`).
  - Cập nhật dải MIST mới (`Hero-MG 0.25–0.38`, `MG-Back 0.50–0.72`, `Far-BG Horizon 0.80–0.95`, `INVERSE_QUADRATIC`) và gu sáng Rule #9 trong `reference-analysis-template.md`.
  - Bổ sung Rule #9–#10 vào `Memory/README.md`, quy ước **3 chế độ Cổng duyệt (Chuẩn / Fast-Track sửa nhẹ / Tự động)** vào `Memory/rules.md`, và **Bước 7.5** (dọn `.blend` sạch `purge_orphans`, relative paths & ghi bài học mới) cuối Pha 7.

---

## [1.4.0] - 2026-12-26

### Added & Changed
- Bổ sung **Rule #10 (Tool-to-Phase Routing)** vào `Memory/rules.md`, `AGENTS.md`, `scene-director/SKILL.md`, `blender-clay-mist/SKILL.md` và `blender-lookdev/SKILL.md` để tự động tận dụng đúng **11 Blender 5.3.1 extensions miễn phí đã cài sẵn** theo từng pha:
  - **Pha 3 (CLAY Blockout):** `A.N.T.Landscape` (địa hình & đường chân trời Bậc 4–5), `Archimesh` (kiến trúc chuẩn tỷ lệ `1.75 m`), `Extra Mesh Objects` (`Rock Generator` cho đá FG & đá chìm mặt nước).
  - **Pha 4 (Kitbash, CLAY & MIST + `COL_VFX_Organic`):** `Bagapie` (scatter Geo-Nodes nhẹ VRAM + dây leo bám kết cấu Ivy), `Sapling Tree Gen` (cây/cành Framing), `Bool Tool` + `LoopTools` + `EdgeFlow` (cắt ghép Boolean phi phá hủy & làm mượt lưới giữ Zero-Tear Rule).
  - **Pha 5 (RAW Lighting & Multi-Layer PBR):** `Sun Position` (khóa `azimuth/elevation` & đồng bộ đèn `SUN` khớp 100% hướng nắng HDRI), `Ucupaint` (xếp nhiều lớp texture PBR phi phá hủy cho Rule #5), `Node Wrangler` (tối ưu node shader).

---

## [1.3.0] - 2026-12-26

### Added & Changed
- Bổ sung **Rule #9** (`Memory/rules.md`, `AGENTS.md`, `scene-director/SKILL.md`) thiết lập **Pha 0 — Chuẩn Hóa / Mix Ảnh Tham Chiếu & Cổng Duyệt #0 (`Reference Gate`)**:
  - **Khi nhận 1 ảnh tham chiếu:** Tự động chuẩn hóa thành **Master Reference** đạt đủ 6 tiêu chí đầu vào (Cine `2.39:1`, 4–5 bậc chiều sâu không tường cụt/nền trắng rỗng, rõ silhouette/grounding/scale cues, đủ 3 tầng Macro/Meso/Micro, đa chất liệu, ánh sáng rõ hướng).
  - **Khi nhận nhiều ảnh tham chiếu:** Tự động mix/tổng hợp thành 1 ảnh Master Reference hợp lý về bố cục, không gian và tỷ lệ theo phong cách **trong trẻo, mềm mại, tương phản chiều sâu cao (Japanese / Chinese style)**.
  - **Cổng duyệt #0 (`Reference Gate`):** Bắt buộc dừng gửi ảnh Master Reference chờ người dùng xác nhận OK trước khi vào Pha 1 phân tích & dựng Blender.
- Chuẩn hóa **Gu Ánh Sáng Mặc Định: High-Contrast Soft Luminous & Crystal Clarity (Phi-Film)** trong `Memory/rules.md`, `Memory/reference-lighting.md` và `.agents/skills/blender-lookdev/SKILL.md`:
  - Ưu tiên **tương phản cao giữa các vật thể để tạo chiều sâu**, kết hợp **ánh sáng mềm mại không gắt** (`SUN Angle ~1.8°–3.5°`, không crushed blacks), **Relight / Rim Light** tách khối tinh tế, **độ trong suốt (`SSS/Translucent`) & phản chiếu specular trong veo**.
  - **Loại bỏ phong cách ảnh phim (No Film-Look):** Không film grain, không LUT vintage đục/bẩn, không vignette đen nặng hay bloom bệt nét.

---

## [1.2.0] - 2026-12-26

### Added & Changed
- Tích hợp **10 tiêu chuẩn chuyên môn 3D ArchViz & Environment Art** từ đánh giá chi tiết dự án `16_Sunken_Goddess_Sanctuary` vào toàn bộ `Memory/` và `.agents/skills/`:
  - **Void Horizon & Diorama Prevention (Rule #4):** Bắt buộc có **2–3 lớp silhouette cực mờ ở đường chân trời (`Mist 0.80–0.95`)** (đồi thấp, cầu cạn đổ nát, cụm cao ốc hoang phế) để mở rộng thế giới ra hàng cây số, chấm dứt hiệu ứng sa bàn trôi nổi.
  - **Hero Clarity Mist Separation (Rule #6):** Giãn rõ dải Mist để Hero đứng riêng ở **`0.25–0.38`**, tách biệt khỏi vòm/tòa nhà phía sau **`0.50–0.72`**, ngăn sương Compositor phủ mờ Hero y hệt hậu cảnh.
  - **Light Motivation & Warm/Cool Focal Pool (`reference-lighting.md`, `blender-lookdev`):** Khi có god-rays chéo phải có **khoảng hở mây sáng gắt (`blown-out sky glow`)** khớp nguồn sáng; đánh Key Light ấm **`4200K–5000K`** quét tập trung tạo **rim light + core shadow** trên Hero & vệt sáng nước quanh nhân vật, giữ FG/BG bóng râm lạnh **`7500K+`**, và cứu **crushed blacks** ở khối đá tiền cảnh.
  - **Waterline Contact & Mặt nước tự nhiên (Rule #5, `blender-lookdev`):** Mọi vật thể cắm nước phải có **wetness gradient** thấm ngược + rêu mép nước + gợn sóng quanh chân + phần chìm mờ khúc xạ; nhân vật đứng trên **tảng bê tông/bậc đá chìm nửa nước** (không "đi trên mặt nước"); mặt nước dùng **2 tầng micro-bump** (sóng gió lớn + rung phản chiếu nhỏ) kèm lá/cành/váng rêu sát mép đá.
  - **Structural Integrity, Anti-Miniature & Biological Continuity (`reference-4pass.md`, `blender-clay-mist`, `reference-structure.md`):** Bê tông lớn cần **formwork seams / expansion joints / tie-rod holes / concrete spalling lộ cốt thép gỉ (exposed rebar)**; sàn nhà đổ nát có tường vỡ & xà bần; khóa kích thước lá dương xỉ/cây/dây leo theo chiều cao nhân vật `1.75 m` chống hiệu ứng thu nhỏ; dây leo trên cao có thân/rễ bám dọc vết nứt từ dưới lên; lá cây có `SSS/Translucency` chống xanh nhựa.
  - **Micro-Details & Composition (`reference-structure.md`, `visual-match-checklist.md`):** Chống **Edge Tension / Tangent** sát mép khung; gom **đàn chim thành 1–2 cụm có hướng bay rõ** dẫn mắt về Hero; **dây cáp treo** chùng bất đối xứng + ngàm/móc sắt gỉ 2 đầu + sợi mảnh đứt bay gió.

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
    - `reference-lighting.md`: Chuẩn ánh sáng & màu sắc nội bộ.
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
