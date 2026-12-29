---
name: scene-director
description: >-
  Điều phối quy trình dựng và nâng cấp scene 3D Blender từ ảnh tham chiếu (photo,
  concept art, render mẫu) qua official Blender Lab MCP (`blender_blender`). Tự động
  kích hoạt khi người dùng gửi ảnh tham chiếu hoặc yêu cầu dựng/chỉnh bố cục, ánh sáng,
  chiều sâu scene 3D để phối hợp các skill `asset-catalog`, `blender-cinematography`,
  `blender-clay-mist`, `blender-lookdev` (và `blender-swarm-orchestrator` khi chạy `/swarm`)
  theo đúng thứ tự 8 pha (Pha 0–7) tích hợp 4-Pass (`CLAY → MIST → RAW → COMP`), ưu tiên
  mức CAO NHẤT vào CLAY & MIST, có Compare Loop tối đa 2×3 vòng và tuân thủ tuyệt đối
  3 Cổng duyệt: #0 (Reference), #1 (Model) & #2 (CLAY + MIST).
---

# Scene Director — Điều Phối Dựng Scene Từ Ảnh Tham Chiếu

> **Thứ tự ưu tiên bất biến:** `Memory/rules.md` (Rule #1–#10) > `Memory/reference-4pass.md`, `Memory/reference-lighting.md` (`v2.3`), `Memory/reference-structure.md` & `Memory/reference-models.md` > Skill này.
> *Không bao giờ đè lên cơ chế lập kế hoạch (`update_steps`) của Antigravity — skill này cung cấp quy trình chuyên môn 3D nằm bên trong kế hoạch đó.*

## Quy ước MCP bắt buộc (`blender_blender`)

Luôn dùng đúng tool của **Blender Lab MCP chính chủ** (tuyệt đối không gọi tool của repo ngoài như `get_viewport_screenshot` hay `get_scene_info`, và **KHÔNG gọi `read_factory_settings()`**):
- Khảo sát scene: `get_objects_summary`, `get_object_detail_summary`, `get_blendfile_summary_datablocks`
- Chụp đối chiếu nhanh / render test: `get_screenshot_of_area_as_image`, `render_viewport_to_path` → mở xem bằng `read_file`
- Thực thi lệnh Blender: `execute_blender_code` (chỉ khi không có tool chuyên biệt)
- Lưu ảnh final: sau khi render qua MCP, copy ảnh từ thư mục temp sang `01_Projects\<tên_dự_án>\renders\`

## Quy ước tổ chức Scene & đặt tên

- `COL_Cameras`: `CAM_[Shot]_[Angle]`, `EMPTY_CamTarget_[Shot]`
- `COL_Lights`: `LGT_Key_*`, `LGT_Rim_*`, `LGT_Bounce_*`, `LGT_Blocker_*` (chia sub-collection theo mood nếu cần)
- `COL_Hero`, `COL_FG`, `COL_MG`, `COL_BG`, `COL_VFX_Organic`, `COL_Volumetrics`, `COL_FogCards`
- `Assets_Source`: collection chứa asset nguồn — **bắt buộc ẩn đệ quy cả `hide_viewport` và `hide_render` trên mọi sub-collection & object con**

---

## Pipeline 8 Pha (Pha 0–7) Tích Hợp 4-Pass (`CLAY → MIST → RAW → COMP`)

### Pha 0 — Chuẩn Hóa / Mix Ảnh Tham Chiếu & Cổng Duyệt #0 (`Reference Gate` — Rule #9)
- **Khi người dùng gửi 1 ảnh tham chiếu:** Chuẩn hóa (optimize/re-frame) ảnh đó bằng `image-generator` (hoặc Fallback Rule #7 qua Gemini Web, giữ ≥ 50% quota ngày) để đạt đủ 6 tiêu chuẩn đầu vào: tỉ lệ ngang Cine `2.39:1`, đủ 4–5 tầng chiều sâu (không tường cụt / nền trắng rỗng), rõ silhouette Hero + Grounding/Waterline + Scale Cues, đủ 3 tầng Macro/Meso/Micro & đa chất liệu, ánh sáng rõ hướng theo gu **High-Contrast Soft Luminous & Crystal Clarity (không kiểu ảnh phim)**.
- **Khi người dùng gửi nhiều ảnh tham chiếu:** Mix / tổng hợp hợp lý thành **1 ảnh Master Reference thống nhất** về bố cục, tỷ lệ, không gian và ánh sáng theo phong cách **tương phản chiều sâu cao, trong trẻo, mềm mại, độ trong suốt & relight rõ ràng** (kiểu **Japanese style / Chinese style** hoặc thanh thoát tương đương).
- **CỔNG DUYỆT #0 (`Reference Gate` — BẮT BUỘC DỪNG):** Gửi ảnh Master Reference vừa chuẩn hóa/mix cho người dùng kiểm tra xem đã ổn chưa. **Chỉ khi người dùng xác nhận OK** mới sang Pha 1.

### Pha 1 — Reference Analysis (TRƯỚC khi đụng vào Blender)
- Đọc và điền ngắn gọn mẫu [reference-analysis-template.md](./references/reference-analysis-template.md): tỷ lệ khung hình (mặc định Cine `2.39:1` theo Rule #2), tiêu cự ước lượng, **Thang chiều sâu 4–5 bậc (Depth Ladder cho MIST)**, vị trí & khoảng thở silhouette Hero, kế hoạch **3 tầng chi tiết CLAY (Macro/Meso/Micro + Scale Cues)**, hướng sáng chính/phụ, bảng màu hex (tỷ lệ vàng `70–80% : ≤25%`), và danh sách asset cần có.
- Nếu chỉnh sửa `.blend` có sẵn: chạy `get_objects_summary` + `get_screenshot_of_area_as_image` làm baseline trước khi sửa; ưu tiên nâng cấp tại chỗ thay vì đập đi làm lại trừ khi được yêu cầu.

### Pha 2 — Asset Selection, Kitbashing & Multi-Texture PBR Prep (kích hoạt `asset-catalog`)
- Thực hiện đúng **Rule #1 (4 cấp độ — tối thiểu hóa tối đa tự nặn), Rule #3, Rule #5 & Rule #7**:
  1. **Cấp 1 (Ưu tiên cao nhất):** Tra ảnh trong `Model\_Asset_Catalog\` (`contact_sheets\` + `catalog.json` + `read_file` mở ảnh preview) và **tái sử dụng tối đa** (kể cả tách module từ pack có sẵn) **cùng ưu tiên tìm & tải từ `Fab` & `Poly Haven` bằng subagent `browser` (`/browser`, tận dụng phiên đã login — không dùng API thô/`curl`)** — **cấm đoán qua tên file**.
  2. **Cấp 2b (CHỈ khi Cấp 1 không có):** Tìm tải tại **`Sketchfab`, `BlenderKit` & nguồn miễn phí không login** *(cũng qua subagent `browser` `/browser` để giữ phiên login; gặp yêu cầu login/paywall/CAPTCHA mới thì báo người dùng hoặc đổi nguồn miễn phí ở chế độ tự động)*.
  3. **Cấp 3 (Bắt buộc trước khi nghĩ đến tự nặn):** **Kitbashing — kết hợp / ghép nhiều model sẵn có lại với nhau** để tạo ra vật thể hoặc bối cảnh mong muốn.
  4. **Cấp 4 (Phương án CUỐI CÙNG — tránh tối đa nhất có thể):** Chỉ tự nặn khi cả 3 bước trên hoàn toàn không khả thi, và phải đầu tư sắc nét vào tạo hình.
  5. Nâng cấp **Đa Lớp Chất Liệu / Multi-Texture PBR** (cấm 1 chất liệu đơn điệu). Nếu cần tạo ảnh/texture mà `image-generator` quá tải (`503`) → **Fallback qua Antigravity Browser → Gemini Web** (chất lượng ổn nhất, **dừng ngay nếu hạn mức ngày còn ≤ 50%**).
  6. Render preview cập nhật vào `Model\_Asset_Catalog\`.
- **CỔNG DUYỆT #1 (Model Gate — Rule #1 — BẮT BUỘC DỪNG):** Gửi ảnh preview các model đã chọn/tải/ghép kitbash/nâng cấp PBR và **chờ người dùng xác nhận OK** trước khi sang Pha 3–7 *(trừ khi được ủy quyền tự động duyệt)*.

### Pha 3 — Camera Match & CLAY Blockout (kích hoạt `blender-cinematography` + `blender-clay-mist`)
- Khóa camera `CAM_*` + `EMPTY_CamTarget_*` ở tỉ lệ mặc định **Cine `2.39:1`** (`1434×600` preview / `1920×804` final, `sensor_fit = 'HORIZONTAL'`, `sensor_width = 36.0`) khớp góc máy, tiêu cự và chân trời ảnh mẫu **trước khi rải chi tiết**; khóa `clip_start / clip_end` gọn sát phạm vi cảnh.
- Dựng địa hình + khối chính (Tier 1 Macro silhouette) theo **Depth Ladder 4–5 bậc** (chồng lấn so le trái–phải, không tường cụt Rule #4; tận dụng **`A.N.T.Landscape`**, **`Archimesh`**, **`Extra Mesh Objects`** đã cài theo Rule #10) + kiểm tra **grounding** (`0.0mm`) và **khoảng thở silhouette sau lưng Hero**.
- Render `preview_01_layout.png` bằng `render_viewport_to_path` → `read_file` đối chiếu ảnh gốc.

### Pha 4 — CLAY & MIST Mastery — TRỌNG TÂM TỐI ĐA #1 & #2 (kích hoạt `blender-clay-mist`)
- **Bước 4A — Compound Architecture Kitbashing, Layered Model Mixing, Articulation & Organic Variance:**
  - **Trộn model thành lớp bề mặt (`scripts/blender_model_mixer.py`):** Khi có nhiều asset `.blend`/`.glb` (hoa + cỏ + lá rụng + đá sỏi), dùng `mix_models_as_surface_layer` (`NG_Composite_Surface_Mix`) để trộn thành 1 lớp phủ 3D đa tầng; áp dụng `apply_organic_variance` (đá cao–thấp–nghiêng, chôn chân `ray_cast`, `apply_scale_all_visible`) và `add_proximity_seam_mask` ghi `mask_seam` tại khe nối giữa các model.
  - **Thêm khớp & uốn phi tuyến (`scripts/blender_model_articulation.py`):** Chấm dứt kiểu chỉ xoay X/Y/Z cứng — dùng `add_joint_chain_rig` + `pose_joint_chain` (`Armature` nhiều khớp), `add_lattice_deform` (`Lattice` FFD), `deform_along_curve` (`Curve`), và `add_rock_shape_variation` (`World DISPLACE`) để tạo dáng đa góc tự nhiên mà vẫn giữ Zero-Tear.
  - Không đặt model đơn lẻ cho khối chính — bắt buộc **tổ hợp 2–5 model/module** thành kiến trúc mới độc bản, **xếp chồng 2–3 sub-layer so le trái–phải, cao–thấp (framing-within-framing)** và chừa khe không gian vật lý rõ cho MIST & Fog Cards.
- Lắp các model đã duyệt đủ **4 tầng chi tiết**: **Macro (địa hình/khối lớn) → Meso (công trình tổ hợp, bậc thang, đường cắt, bevel) → Micro & Scale Cues (bụi cây, thuyền, chim bay, cửa sổ, lan can, scatter bảo vệ silhouette Hero) → Organic Breakup (`COL_VFX_Organic` — Rule #5):** rễ/dây leo ôm sát lan can–trụ, đá vụn 3D, vũng nước phản chiếu, đạo cụ kể chuyện, vật bay dọc luồng sáng và texture đồ họa tự vẽ bằng `image-generator` (Nano Banana). Tận dụng **`Bagapie`** (scatter + Ivy), **`Sapling Tree Gen`**, **`Bool Tool`**, **`LoopTools`**, **`EdgeFlow`** (Rule #10) để dựng sạch & giữ Zero-Tear khi kitbash.
- Ẩn đệ quy `Assets_Source` và ẩn mảnh tường/rào/sân thừa đi kèm model tải về.
- **Xuất & tự kiểm định Bước 1 — CLAY (`01_clay.png`):** Shader trung tính kèm AO nổi khe khối, **bảo toàn Alpha lá cây/cỏ/chim** (ghi đè sạch cả nhánh `Subsurface`/`Translucent` sang xám trung tính; cấm `material_override` thô làm tán cây thành hộp vuông) và đọc rõ mặt nước/kính; đánh sáng 1 Key Light chéo kiểm tra Value Structure. **Bắt buộc chụp 3 góc cận cảnh Hero (chính diện + trái 3/4 + phải 3/4)** xác nhận kitbash liền khối (không cắt rời chi/vai rồi vá tạm, không đẩy lỗi lưới sang Pha 5 che bằng rêu/dây leo).
- **Xuất & tự kiểm định Bước 2 — MIST (`02_mist.png`):** Bật `use_pass_mist = True`, `camera.show_mist = True`, Cycles **`transparent_max_bounces >= 32`**, chỉnh `Start / Depth / Falloff` (ưu tiên kiểm chứng `INVERSE_QUADRATIC` cho ngoại cảnh sâu `> 150 m` để tránh dồn tối vùng gần). Đảm bảo **`≥ 4–5` bậc xám tách bạch**, **flood-fill = `0` pixel lọt trời (`> 0.60`)** bên trong khối Hero, silhouette Hero tách nền sau tối thiểu **`+0.15` bậc**, và **cấm nền trắng rỗng (`1.000`) cắt cụt đường chân trời / hậu cảnh (Rule #4 — bắt buộc có dãy núi/đồi/skyline `0.78–0.94` phủ kín đường chân trời)**. Nếu dính lớp hoặc hở trắng → **sửa hình học 3D thực sự**, lặp tối đa 2–3 vòng nhỏ tới khi hoàn hảo.
- **CỔNG DUYỆT #2 (`CLAY + MIST Gate` — Rule #6 — BẮT BUỘC DỪNG):** Gửi song song **`01_clay.png` và `02_mist.png`** (kèm cận cảnh Hero nếu có kitbash) cho người dùng review hình khối, mật độ chi tiết và chiều sâu từng tầng. **Chỉ khi người dùng xác nhận OK** mới được chuyển sang Pha 5 (**RAW** & **COMP**).

### Pha 5 — Bước 3: RAW & Bước 4: COMP Phi Phá Hủy (kích hoạt `blender-lookdev` + `blender-clay-mist`)
- **Bước 3 — RAW (`03_raw.png`):**
  - Khôi phục 100% **Multi-UV & Multi-Texture PBR (`scripts/blender_multi_uv_shader.py`)** đã duyệt (**cấm kéo giãn 1 UV đơn điệu hay phủ duy nhất 1 chất liệu** — bắt buộc kết hợp `UVMap` gốc + `World-Space BOX` / `UV_Detail` không giãn và pha trộn 3–4 tầng texture PBR qua `NG_MultiUV_Layered_Master` đọc `mask_seam`, `Normal.Z`, `World Z`, Macro/Micro Noise, `Non-Color`, Vector Normal Combine theo Rule #5).
  - Áp dụng **Gu ánh sáng High-Contrast Soft Luminous (Rule #9)** & **`Memory/reference-lighting.md v2.3`**: Pitch-black reset → dùng **`Sun Position`** đồng bộ HDRI `puresky` & đèn `SUN` (hoặc **Split `Key SPOT` vs `Back Haze + GOBO`** mục 4F cho cảnh nắng ngược xiên) → 1 Key Light mềm (`80–99%`, cấm sau lưng camera) → Shadow Blockers / 3D Vignette → Relight / Rim Light tách khối → Fake Bounce → Image-Plane Sky/HDRI khớp 100% hướng nắng + `configure_cycles_max_quality`. Kiểm tra bằng `scene.ray_cast` nếu tối bất thường.
  - Giữ `AgX - Base Contrast` (so A/B `Medium High Contrast` / `Khronos PBR Neutral`). Giữ volumetric cục bộ cho god-rays thật (`VOL_*Beam`) để tiền cảnh luôn sắc nét và sạch nhiễu.
  - Bật đủ Render Passes (`Combined`, `Mist`, `AO`, `Emit`) → xuất **`03_raw.png`** sạch.
- **Bước 4 — COMP (`04_comp.png` — `COMP_04_ATMOSPHERIC_MASTER`, 100% Blender 3D + Compositor phi phá hủy):**
  - Tạo View Layer phụ **`VL_CleanPasses`** (`32–64 spp`, loại `COL_Volumetrics`/`COL_FogCards`/`Assets_Source`) cấp `Mist` + `AO` + **Sky Mask độc lập** (không dùng Mist đơn thuần làm Sky Mask) để triệt tiêu **100% đốm nhiễu đen (speckles)**.
  - Bố trí **2–4 khe Fog Cards / VDB cloud wisps** (`COL_FogCards`, **`visible_shadow = False`**) vào đúng các khe tách tầng theo `02_mist.png` (Gap 01 FG, Gap 02 Hero/MG, Gap 03 BG layers, Gap 04 Far atmo).
  - Xây dựng **6 module Compositor Blender 5.3 (`scene.compositing_node_group` — `setup_comp_04_master(scene, preset="clean" | "cinematic_backlit")`):** `GRP_01_MIST_GRADING` (màu khí quyển thực, cấm `#FFFFFF`) + `GRP_02_SKY_MASK` + `GRP_03_AO_INTEGRATION` (`8–15%`, `Sky Influence = 0%`) + `GRP_04_ATMOSPHERIC_GLOW` (`Fog Glow` nhẹ + tùy chọn `Streaks`/`Sun-Wash Blur`) + `GRP_05_COLOR_BALANCE` (sạch, không vintage/film grain) + `GRP_06_VIGNETTE_OUTPUT` (tùy chọn `SCREEN` bokeh flare mờ, **`ENABLE_VIGNETTE = 0`**, không chromatic aberration) kèm **19 tham số điều khiển thật (`ENABLE_*`)** → xuất **`04_comp.png`**.

### Pha 6 — VLM Compare Loop (Tối đa 2 chu kỳ × 3 vòng = 6 vòng, Có Reset Sạch Tránh Nhớ Lỗi)

1. **Chu kỳ 1 (3 vòng đầu — bắt buộc đặt cạnh `ẢNH GỐC`):**
   - Chụp qua `CAM_*` bằng `render_viewport_to_path` (EEVEE nhanh hoặc Cycles sample thấp).
   - Dùng `read_file` **mở đồng thời CẢ `ảnh gốc ban đầu` của người dùng** (cộng thêm ảnh concept mở rộng nếu có) **VÀ ảnh render mới nhất** — cấm chỉ so với ảnh AI mở rộng mà bỏ quên ảnh gốc.
   - Liệt kê tối đa **5 điểm lệch ưu tiên từ trên xuống**: (1) Camera/Framing → (2) CLAY Silhouette/Mật độ/Grounding → (3) MIST Tách tầng chiều sâu & hậu cảnh → (4) RAW Vật liệu/Bảng màu/Hướng sáng → (5) COMP Sương/Mây/Glow/Grading.
   - Mỗi vòng chỉ tập trung sửa cụm lỗi ưu tiên cao nhất, rồi chụp lại. **Nếu đạt chuẩn `PASS` (`≥ 8–9/10`, `0 Auto-Fail`) thì dừng ngay và sang Pha 7.**

2. **Nếu hết 3 vòng Chu kỳ 1 mà vẫn KHÁC / lệch rõ so với `ảnh gốc` → Reset Sạch Ngữ Cảnh (Tránh nhớ lỗi cũ):**
   - *Không xóa file hệ thống nội bộ của Antigravity*; thực hiện **xóa cache/bias an toàn** bằng 3 bước:
     1. Bỏ toàn bộ danh sách lỗi & giả định cũ của Chu kỳ 1; dọn các file ảnh tạm rác `tmp_*` (nếu có) — chỉ giữ lại bản tốt nhất làm mốc đối chiếu.
     2. **Chạy đánh giá mới tinh không mang lịch sử lỗi:** Khởi tạo một **subagent kiểm duyệt độc lập mới** (`invoke_subagent`, context sạch 100%) — **chỉ truyền đúng 3 thứ**: *(a) đường dẫn `ảnh gốc`*, *(b) đường dẫn ảnh render hiện tại*, *(c) danh sách object/asset hiện có (`get_objects_summary`)*. *(Nếu hội thoại chính quá dài, gợi ý người dùng gõ `/compact`.)*
     3. **Phân tích lại từ đầu (`reference-analysis-template.md`)** giữa **`ảnh gốc` ↔ model 3D hiện tại** để lộ ra đúng chi tiết/khối/sương/asset còn thiếu mà vòng cũ bị "mù ngữ cảnh".

3. **Chu kỳ 2 (tối đa 3 vòng lặp lại — không vượt quá 2×3):**
   - Áp dụng bản phân tích mới, lặp lại quy trình sửa & đối chiếu `ảnh gốc` tối đa **3 vòng nữa**.
   - **Điểm dừng cứng:** Khi hết Chu kỳ 2 (hoặc đạt chuẩn sớm hơn), **chọn bản output khớp & đẹp nhất** chuyển sang Pha 7 và báo cáo trung thực các điểm còn chênh lệch (nếu có).

### Pha 7 — Validate, Final Cycles 4-Pass Render + Breakdown 2×2 & Hậu Bàn Giao
- Đối chiếu toàn bộ mục trong [visual-match-checklist.md](./references/visual-match-checklist.md) (ngưỡng đạt `≥ 8/10` hạng mục `Match/Close`, không dính Auto-Fail; nếu đang chạy `/swarm` thì chạy tổ soi `@micro-inspector` trước khi chốt).
- Chuyển **Cycles GPU Max Quality** (gọi `configure_cycles_max_quality`: `use_simplify = False`, `texture_limit_render = 'OFF'`, `transparent_max_bounces >= 32`, `volume_bounces = 8–16`, `volume_biased = False`, `samples = 512+`, `OpenImageDenoise (RGB_ALBEDO_NORMAL, HIGH, ACCURATE)`, `filter_width = 1.2–1.4`), render bản chốt (`1920×804` hoặc **4K `3840×1608`**) và xuất đủ **5 file** vào `01_Projects\<tên>\renders\`:
  - `01_clay.png`
  - `02_mist.png`
  - `03_raw.png`
  - `04_comp.png` *(ảnh final chính)*
  - `00_breakdown_4pass.png` *(ảnh ghép tự động lưới 2×2 có nhãn `CLAY | MIST | RAW | COMP`)*
  *(Tùy chọn khi cần re-grade: xuất thêm `renders/passes/` gồm `clean_mist.exr`, `clean_ao.exr`, `sky_mask.exr` và `04_comp_validation.txt`.)*
- Mở xem trực tiếp `04_comp.png` và `00_breakdown_4pass.png` bằng `read_file` và báo cáo trung thực mọi điểm còn chênh lệch (nếu có).
- **Bước 7.5 — Chốt hậu bàn giao:** Dọn sạch file `.blend` chính (`purge_orphans`, lưu `relative paths`, bảo toàn `VL_CleanPasses` + `COMP_04_ATMOSPHERIC_MASTER`) và ghi ngắn gọn bài học kỹ thuật mới vào `Memory/style-lessons.md` nếu có.

---

## Ràng buộc cấm vi phạm

- **KHÔNG** bỏ qua Reference Analysis khi có ảnh tham chiếu.
- **KHÔNG** bỏ qua **Cổng duyệt #0 (`Reference Gate` — Rule #9)**, **Cổng duyệt #1 (Model Gate — Rule #1)** và **Cổng duyệt #2 (`CLAY + MIST Gate` — Rule #6)** — tuyệt đối không bỏ bước chạy thẳng sang dựng Blender hoặc sang RAW/COMP khi chưa được người dùng duyệt.
- **KHÔNG** rải chi tiết nhỏ/scatter trước khi khóa camera và silhouette chính.
- **KHÔNG** kết luận "xong" khi chưa xuất đủ 4 pass + `00_breakdown_4pass.png`, mở xem bằng `read_file` và đối chiếu `visual-match-checklist.md`.
