---
description: Quy tắc làm việc bắt buộc & Auto-Router 7 pha tích hợp quy trình 4-Pass (CLAY → MIST → RAW → COMP) cho workspace Blender (tự động điều phối Memory rules và 5 skill trong .agents/skills/ mà không cần gõ slash command)
---

# Quy Tắc Workspace Blender & Auto-Router

## 1. Thứ tự ưu tiên khi có xung đột (Precedence)
1. **`Memory/rules.md`** *(Rule #1 tái sử dụng → tải → kitbash nhiều model → tự nặn là phương án CUỐI CÙNG + Cổng duyệt #1 Model; Rule #2 mặc định Cine `2.39:1`; Rule #3 thư viện preview thống nhất `Model\_Asset_Catalog\`; Rule #4 cấm tấm chắn cụt chiều sâu / ưu tiên god-rays cục bộ; Rule #5 phá cảm giác lắp ghép + BẮT BUỘC Multi-Material & Multi-Texture Layering chống vật thể đơn điệu/tù; Rule #6 quy trình 4-Pass `CLAY → MIST → RAW → COMP` tập trung tối đa CLAY & MIST + Cổng duyệt #2 `CLAY + MIST Gate` & Breakdown 2×2; Rule #7 Fallback tạo ảnh qua Antigravity Browser → Gemini Web khi Nano Banana quá tải với giới hạn giữ lại ≥50% hạn mức ngày; Rule #8 đồng bộ mọi thay đổi Memory/Skill/Rule lên repo GitHub `cthanhdev/blender-cinematic-4pass-skills` qua nhánh → `CHANGELOG.md` → PR → Squash & merge; Rule #9 Pha 0 chuẩn hóa/mix ảnh tham chiếu + Cổng duyệt #0 `Reference Gate` & gu ánh sáng mặc định High-Contrast Soft Luminous / Crystal Clarity, không kiểu ảnh phim; Rule #10 tận dụng đúng 11 Blender 5.3.1 extensions đã cài sẵn theo từng pha)* — **cao nhất, không được vi phạm.**
2. **`Memory/reference-4pass.md`**, **`Memory/reference-lighting.md` (Max Hay Playbook)**, **`Memory/reference-structure.md`**, **`Memory/reference-models.md`**, **`Memory/style-lessons.md`**.
3. **Các skill trong `.agents/skills/`** *(bổ trợ chuyên môn theo pha, hoạt động bên trong kế hoạch của Antigravity — không đè lên `update_steps` hay các Cổng duyệt)*.

Luôn dùng đúng tool của **Blender Lab MCP chính chủ (`blender_blender`)** (`get_objects_summary`, `get_screenshot_of_area_as_image`, `render_viewport_to_path`, `execute_blender_code`) và **KHÔNG bao giờ gọi `read_factory_settings()`**.

---

## 2. Auto-Flow tự động khi dựng / chỉnh Scene 3D từ ảnh tham chiếu (Không cần gõ `/`)

Bất cứ khi nào người dùng gửi **ảnh tham chiếu** hoặc yêu cầu **dựng / nâng cấp bố cục, ánh sáng, chiều sâu scene 3D**, tự động kích hoạt đúng chuỗi **5 skill** theo **7 pha tích hợp quy trình 4-Pass (`CLAY → MIST → RAW → COMP`)** sau *(ưu tiên mức CAO NHẤT vào 2 bước **CLAY** & **MIST**)*:

| Pha | Skill tự động kích hoạt | Bước 4-Pass | Công việc cốt lõi |
| :-: | :--- | :---: | :--- |
| **0** | **`scene-director`** | *Chuẩn hóa Ref* | **Rule #9:** Nếu gửi **1 ảnh** → chuẩn hóa tối ưu đủ 6 tiêu chí (Cine `2.39:1`, 4–5 bậc chiều sâu, rõ silhouette/grounding/scale/chất liệu/ánh sáng). Nếu gửi **nhiều ảnh** → mix hợp lý theo gu **trong trẻo, mềm mại, tương phản cao giữa các vật thể, Japanese/Chinese style** (dùng Nano Banana hoặc Fallback Rule #7). **DỪNG CHỜ DUYỆT OK (Cổng duyệt #0 — `Reference Gate`)** trước khi vào Pha 1. |
| **1** | **`scene-director`** | *Chuẩn bị* | Phân tích ảnh Master Reference trước khi đụng Blender (`references/reference-analysis-template.md`, gồm **Depth Ladder 4–5 bậc** & kế hoạch CLAY/MIST); chụp baseline nếu sửa `.blend` cũ. |
| **2** | **`asset-catalog`** | *Asset* | **Thứ tự 4 cấp (Rule #1):** (1) Tra ảnh & tái sử dụng tối đa `Model\_Asset_Catalog\` → (2) Tải ngoài **Tầng 1 (`Fab` & `Poly Haven`)** → **Tầng 2 (`Sketchfab`, `BlenderKit` & nguồn miễn phí không login)** → (3) **Kitbash ghép nhiều model sẵn có** → (4) Tự nặn **CHỈ là phương án cuối cùng** → nâng cấp đa lớp PBR (Nano Banana hoặc **Antigravity Browser → Gemini Web** nếu 503, dừng khi quota ngày còn ≤50%) → render preview cập nhật catalog → **DỪNG CHỜ DUYỆT OK (Cổng duyệt #1)**. |
| **3** | **`blender-cinematography` + `blender-clay-mist`** | **1. CLAY** *(Blockout)* | Khóa `CAM_*` + `EMPTY_CamTarget_*` ở tỉ lệ Cine **`2.39:1`**, đúng tiêu cự, khóa **Depth Ladder 4–5 tầng**, dựng khối chính Macro/Meso + grounding `0.0mm` (tận dụng **`A.N.T.Landscape`**, **`Archimesh`**, **`Extra Mesh Objects`** — Rule #10) → chụp `preview_01_layout.png`. |
| **4** | **`scene-director` + `blender-clay-mist`** | **1. CLAY & 2. MIST** *(TRỌNG TÂM TỐI ĐA)* | Lắp model đã duyệt đủ 3 tầng **Macro → Meso → Micro** + **Scale Cues** + `COL_VFX_Organic` (Rule #5; tận dụng **`Bagapie`**, **`Sapling Tree Gen`**, **`Bool Tool`**, **`LoopTools`**, **`EdgeFlow`** — Rule #10), ẩn đệ quy `Assets_Source`. Tinh chỉnh hình học phân tầng độ sâu thực tế → xuất song song **`01_clay.png`** (AO, bảo toàn Alpha lá cây/nước) & **`02_mist.png`** (`≥4–5` bậc xám tách bạch, `Transparent Bounces ≥16`) → tự kiểm định đạt chuẩn → **DỪNG CHỜ DUYỆT OK (Cổng duyệt #2 — `CLAY + MIST Gate`, Rule #6)**. |
| **5** | **`blender-lookdev` + `blender-clay-mist`** | **3. RAW → 4. COMP** | **RAW:** Bật full PBR đa tầng (tận dụng **`Ucupaint`**, **`Node Wrangler`**) + ánh sáng **High-Contrast Soft Luminous** & **Max Hay Playbook** (tận dụng **`Sun Position`** đồng bộ HDRI/SUN, Pitch-black reset, 1 Key Light mềm, Shadow Blockers, Relight/Rim, Fake Bounce tắt MI/Vol/Glossy, AgX, chống tràn VRAM RTX 3050 4 GB) → xuất **`03_raw.png`** sạch + đủ passes (`Combined`, `Mist`, `AO`). **COMP (100% Blender 3D + Compositor phi phá hủy):** Đặt **Fog Cards / VDB cloud wisps** vào khe tách tầng theo MIST + xây dựng **Blender 5.3 Compositor** (`Mist` depth haze/desat + `AO` subtle punch + `Glare Fog Glow` + `Color Balance` + optical vignette nhẹ) → xuất **`04_comp.png`**. |
| **6** | **`scene-director`** | *Kiểm định* | **VLM Compare Loop (tối đa 2 chu kỳ × 3 vòng):** Luôn đối chiếu trực tiếp **`ảnh gốc`** (+ concept mở rộng nếu có) cùng độ sạch của `CLAY/MIST/RAW/COMP`. Nếu hết 3 vòng vẫn lệch → **reset sạch ngữ cảnh** (bỏ giả định cũ, dọn `tmp_*`, gọi subagent đánh giá độc lập context sạch — gợi ý `/compact`, KHÔNG xóa file nội bộ Antigravity), phân tích lại ảnh gốc ↔ model hiện tại rồi chạy Chu kỳ 2 (3 vòng). Hết 2×3 thì lấy output cuối tốt nhất. |
| **7** | **`scene-director` + `blender-lookdev` + `blender-clay-mist`** | *Xuất 4-Pass* | Đối chiếu `references/visual-match-checklist.md` (≥8/10, 0 Auto-Fail) → render final Cycles đủ **4 pass riêng (`01_clay`, `02_mist`, `03_raw`, `04_comp`)** + tự động ghép ảnh **`00_breakdown_4pass.png` (2×2)** vào `01_Projects\<tên>\renders\` → mở kiểm tra bằng `read_file`. |

---

## 3. Quy tắc cốt lõi luôn áp dụng (kể cả ngoài luồng ảnh tham chiếu)

1. **Không đoán model qua tên file — bắt buộc xem ảnh trong `Model\_Asset_Catalog\`:**
   - Lọc ứng viên trong `catalog.json` / `contact_sheets\` và dùng `read_file` mở xem trực tiếp ảnh preview để đánh giá dáng, PBR, kích thước `W×D×H`, số poly và cảnh báo `MISSING_TEX`.
2. **Thứ tự ưu tiên Asset 4 cấp — Tối thiểu hóa tuyệt đối việc tự nặn (Rule #1):**
   - **Cấp 1 (Ưu tiên cao nhất):** Tái sử dụng tối đa tài nguyên sẵn có trong `Model\_Asset_Catalog\` (xem ảnh trực quan, tách ghép module sạch từ pack có sẵn).
   - **Cấp 2:** Tìm & tải model có sẵn trên web (**Tầng 1:** `Fab` & `Poly Haven` → **Tầng 2:** `Sketchfab`, `BlenderKit` & nguồn miễn phí khác; gặp login/paywall/CAPTCHA thì báo người dùng hoặc đổi nguồn miễn phí không cần login).
   - **Cấp 3 (Bắt buộc thử trước khi nghĩ đến nặn):** **Kitbashing — kết hợp / ghép nhiều model sẵn có lại với nhau** để dựng ra vật thể hoặc bối cảnh mong muốn.
   - **Cấp 4 (Phương án CUỐI CÙNG — tránh tối đa nhất có thể):** Chỉ tự nặn khi cả 3 bước trên đều không làm được nữa, và phải chú trọng tạo hình sắc nét.
   - Sau khi lấy/ghép model, **luôn tinh chỉnh đa lớp PBR/texture** (nhiều chất liệu + pha trộn nhiều texture) cho nổi khối & hợp mood dự án.
3. **Tự động render preview mỗi khi có model mới vào `Model\`:**
   - Mọi model/pack/vật liệu mới thêm vào `Model\` mặc định render preview cất vào `Model\_Asset_Catalog\previews\<nhóm>\` và cập nhật `catalog.json`, `index.html`, `contact_sheets\`.
4. **Ba Cổng duyệt bắt buộc (Approval Gates):**
   - **Cổng duyệt #0 (`Reference Gate` — Rule #9):** Sau khi chuẩn hóa (từ 1 ảnh) hoặc mix (từ nhiều ảnh) thành ảnh Master Reference, **bắt buộc dừng gửi ảnh chờ người dùng xác nhận OK** trước khi vào Pha 1 phân tích & dựng Blender.
   - **Cổng duyệt #1 (Model Gate — Rule #1):** Sau khi chọn/tải/nâng cấp PBR/tự nặn model, **bắt buộc dừng gửi preview chờ người dùng xác nhận OK** trước khi dựng scene.
   - **Cổng duyệt #2 (`CLAY + MIST Gate` — Rule #6):** Sau khi hoàn thiện hình khối 3 tầng (Macro/Meso/Micro) & thang chiều sâu 4–5 bậc, **bắt buộc dừng gửi song song `01_clay.png` và `02_mist.png` chờ người dùng duyệt OK** trước khi bước sang **RAW** & **COMP**.
5. **Không kết thúc chiều sâu bằng tấm chắn phẳng hay nền trắng rỗng (Rule #4):**
   - Hành lang, hai góc bên, mép nước và ô cửa trước camera phải kết thúc bằng lặp kiến trúc (cột/vòm/kệ sách), không gian nối tiếp hoặc **cảnh quan & đường chân trời nhiều tầng (`Mist ~0.78–0.94`)** — cấm tường phẳng, tấm phát sáng trống hoặc **mảng trắng rỗng `#FFFFFF` (`1.000`) cắt cụt sau lưng Hero/mép nước**; ưu tiên khói/bụi procedural & tia nắng god-rays xiên nền thay vì sương mù đồng nhất làm mờ đục.
6. **Phá cảm giác lắp ghép & Bắt buộc Multi-Material / Multi-Texture Layering (Rule #5):**
   - **Cấm gán duy nhất 1 chất liệu/texture đơn điệu** lên vật thể Hero, công trình lớn hay địa hình (dễ bị nhìn "tù", giả nhựa). Bắt buộc tách đa material slot + **kết hợp nhiều bộ texture PBR (2–4 lớp)** qua mask vật lý (`Ambient Occlusion` khe bẩn/rêu, `Pointiness` mòn cạnh, `Normal.Z`/chiều cao ẩm mốc, `Object Info → Random` biến thiên sắc độ, đa tầng Bump/Roughness) để vật thể nổi khối sâu ngay từ bước **RAW**.
   - Bổ sung lớp kết nối hữu cơ trong `COL_VFX_Organic` (rễ/dây leo ôm lan can–cột, đá vụn, vũng nước phản chiếu, prop kể chuyện), chủ động vẽ texture phẳng orthographic cho bề mặt đồ họa đặc thù, và kết hợp khối tia sáng cục bộ (`VOL_*Beam`) + hạt bay + Compositor `Fog Glow` dịu.
7. **Quy trình 4-Pass chiều sâu tối đa (`CLAY → MIST → RAW → COMP`) & xuất Breakdown 2×2 (Rule #6):**
   - **CLAY & MIST là trọng tâm cao nhất:** Ưu tiên lưới chi tiết từ model thật / kitbash **liền khối (cấm cắt rời chi/vai rồi vá tạm, kiểm tra 3 góc cận cảnh Hero + `0` pixel lọt trời flood-fill trên MIST, cấm đẩy lỗi lưới sang Pha 5)**; CLAY phải bảo toàn Alpha lá cây/kính (ghi đè sạch nhánh màu `Subsurface`/`Translucent` sang xám trung tính), có AO khe hở, đủ 3 tầng Macro/Meso/Micro & Scale Cues; MIST phải đạt `≥4–5` bậc xám tách bạch (ưu tiên kiểm chứng `INVERSE_QUADRATIC` cho ngoại cảnh sâu `>150 m`, **cấm nền trắng rỗng `1.000` cắt cụt đường chân trời**).
   - **COMP 100% Blender 3D + Compositor phi phá hủy:** Dùng View Layer phụ **`VL_CleanPasses`** (loại `COL_Volumetrics`/`COL_FogCards`) cấp `Mist` + `AO` sạch không đốm đen (speckles) + **Fog Cards / VDB cloud wisps** (`visible_shadow = False`) + `Glare` + `Color Balance`, bảo toàn 100% khả năng quay video 3D.
   - **Đầu ra bắt buộc:** Luôn xuất đủ `01_clay.png`, `02_mist.png`, `03_raw.png`, `04_comp.png` và tự động ghép `00_breakdown_4pass.png` (2×2) vào `01_Projects\<tên>\renders\`.
8. **Fallback tạo ảnh qua Antigravity Browser → Gemini Web & Giới hạn Quota ≤ 50% (Rule #7):**
   - Khi `image-generator` (Nano Banana) bị quá tải (`HTTP 503` / `UNAVAILABLE`), chuyển sang mở **Antigravity Browser** (subagent `browser`) → truy cập **Gemini Web** (`https://gemini.google.com`) dùng chế độ tạo ảnh ở **chất lượng ổn/cao nhất** để sinh ảnh tham chiếu góc độ bổ sung hoặc texture PBR.
   - **Cấm tạo thêm khi hạn mức trong ngày chỉ còn ≤ 50% (một nửa):** Phải dừng tạo ảnh trên Gemini Web ngay khi chạm ngưỡng sử dụng 50% hạn mức ngày để chừa phần còn lại cho người dùng, chuyển sang tận dụng kho PBR local trong `Model\`.
