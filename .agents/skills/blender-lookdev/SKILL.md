---
name: blender-lookdev
description: >-
  Thiết lập máy quay, ánh sáng, vật liệu PBR, render (EEVEE/Cycles) và compositing trong Blender
  qua `blender_blender` MCP. Hợp nhất `Memory/reference-lighting.md` với quy trình Lookdev và
  quản lý màu AgX / Khronos PBR Neutral. Kích hoạt khi chỉnh shader/PBR, dựng đèn, volumetrics,
  bầu trời, render test hoặc xuất final.
---

# Blender Lookdev — Ánh Sáng, Vật Liệu, Render & Compositing

> **Chuẩn ánh sáng & 4-Pass tối cao:** Luôn bám sát **Gu ánh sáng mặc định Rule #9 (`Memory/reference-lighting.md v2.3`)** và **Rule #6 / `Memory/reference-4pass.md`** (`RAW → COMP`). Chỉ bắt đầu Pha 5 (**RAW & COMP**) **sau khi người dùng đã xác nhận OK tại Cổng duyệt #2 (`CLAY + MIST Gate`)**. Skill này tích hợp quy trình Lookdev + PBR + Render + Compositing phi phá hủy cho **Blender 5.3**.

---

## 1. Ánh Sáng & Không Khí (High-Contrast Soft Luminous & Backlit Optical FX — `v2.3`)

0. **Chữ ký ánh sáng mặc định (Rule #9 — ưu tiên cao nhất trừ khi được yêu cầu khác):**
   - **Tương phản cao giữa các vật thể để tạo chiều sâu**, nhưng **ánh sáng phải mềm mại, không gắt** (`SUN Angle ~1.8°–3.5°` hoặc đèn chính bản rộng dịu, không cắt bóng cứng gắt, không bệt đen).
   - **Trong trẻo & độ trong suốt rõ ràng:** Bật `Subsurface` / `Translucent BSDF` cho lá cây, cánh hoa, mây, nước; giữ độ bóng/phản chiếu specular trong veo sắc nét; dùng **Relight / Rim Light** mềm tách viền khối tinh tế.
   - **Không kiểu ảnh phim:** Cấm film grain, cấm LUT vintage đục/bẩn, cấm vignette đen nặng hoặc bloom đục bệt.

1. **Pitch-Black Reset:** Luôn ngắt World mặc định (`Strength = 0`) và tắt đèn cũ về đen hoàn toàn trước khi dựng đèn để tránh ánh sáng xám phẳng.
2. **Sequential 1 Key Light (`80–99%`), Light Motivation & Warm/Cool Focal Pool of Light:**
   - Dựng 1 đèn chính (`SUN` / `SPOT` / `AREA`) gánh gần như toàn bộ ánh sáng. **TUYỆT ĐỐI KHÔNG đặt mặt trời sau lưng camera** — luôn đặt chéo bên hông hoặc sau-bên để tạo **rim light + core shadow** tách khối (chống Hero sáng đều phẳng lì!).
   - **Light Motivation bắt buộc cho God-Rays:** Nếu có tia god-rays chéo mạnh từ trên-trái, bầu trời góc trên-trái **phải có khoảng hở mây sáng gắt (`blown-out sky glow`)** hợp lý hóa nguồn sáng (không để trời âm u phẳng lì mà lại có tia nắng cắt gắt!).
   - **Focal Pool of Light & Tương phản Nóng–Lạnh:** Đánh Key Light **tông ấm (`4200K–5000K`)** quét tập trung vào vùng trọng tâm (tay giơ/vai/mặt Hero và vệt sáng trên mặt nước quanh nhân vật), giữ đá FG và hậu cảnh trong **bóng râm lạnh (`7500K+`)**.
3. **Tổ chức `COL_Lights` & Cứu Crushed Blacks FG:** Đặt tên `LGT_Key_*`, `LGT_Rim_*`, `LGT_Bounce_*`, `LGT_Blocker_*`; gom mood thử nghiệm vào sub-collection. Không để khối đá FG bị bóp thành mảng đen đặc chết ("bít" khung) — giữ `AgX - Base Contrast` và thêm Sky Fill / Rim Light lạnh cực nhẹ để lộ bề mặt gồ ghề của đá FG.
4. **Off-Camera Shadow Blockers & 3D Vignette:** Đặt cây/tấm chắn ngoài khung hình đổ bóng mềm vào mép tiền cảnh để dẫn mắt vào Hero (hoặc Black-Box Blocker quanh camera cho cảnh overcast).
5. **Bounding-Box Volumetrics, God-Rays Cục Bộ & Phối Hợp MIST + Fog Cards:**
   - **Nguyên tắc phân việc `RAW` vs `COMP`:** Trong bước **RAW (`03_raw.png`)**, tránh bật `Volume Scatter` dày đặc bao toàn bộ chân trời làm đục khung hình và tăng nhiễu. Giữ 3D Volumetrics cục bộ cho **god-rays thật**; còn chiều sâu sương xa giao cho **`Mist Pass` (Compositor) + `Fog Cards / VDB cloud wisps`** ở bước **COMP (`04_comp.png`)**!
   - **Lớp nền (`VOL_ScatterBox`, chỉ dùng khi cần):** 1 `Cube` (`Display As: Bounds`, đủ cao để không cắt đường chân trời) trong `COL_Volumetrics`, shader **`Volume Scatter`** mật độ cực thấp (`0.0004–0.0018` cho ngày nắng/nội thất rõ nét), kèm vùng đệm **trong suốt 2–3 m sát camera**, `Anisotropy = 0.65–0.75`, Cycles **`Volume Bounces = 8–16`**, **`volume_biased = False`** (unbiased null scattering).
   - **Lớp tia sáng cục bộ (`VOL_*Beam`, Rule #5):** Với cửa sổ / giếng trời cần vệt nắng rõ, dựng cone/prism thể tích nghiêng theo hướng nắng (`display_type = 'WIRE'`, **`visible_shadow = False`**), falloff xuyên tâm theo `Generated` (về `0` trước mép `0.17–0.20`) nhân 3D `Noise` kéo dọc (`Anisotropy = 0.80–0.85`).
   - **Lớp `COL_FogCards` (Bước COMP):** Đặt tấm sương/mây alpha (vẽ bằng Nano Banana hoặc procedural noise + falloff tròn mượt, **`visible_shadow = False`**) vào đúng khe tách tầng nhìn thấy trên `02_mist.png` (sau lưng Hero, lưng chừng thung lũng, mặt nước).
   - **Lưu ý Blender 5.3:** Bắt buộc đặt **`visible_camera = False`** cho mọi `AREA` light đặt gần cửa sổ/khung hình để tránh khung xám chắn góc nhìn.
6. **Image-Plane Sky, HDRI & `Sun Position` (Rule #10 & `reference-lighting.md v2.3`):**
   - **Ưu tiên dùng extension `Sun Position`** (đã cài sẵn) để khóa chính xác góc `azimuth / elevation` và **đồng bộ xoay đèn `SUN` khớp 100% với hướng nắng trên HDRI World** (triệt tiêu lệch bóng).
   - Ngoại cảnh ưu tiên **HDRI `puresky` từ Poly Haven** (`Model\Packs_Libraries\Poly Haven\` có sẵn cả 6 slug bản `1k` để test nhanh; tải `4K`/`8K` khi cần bản final). Clamp đỉnh nắng (`Vector Math → Minimum (5, 5, 5)`) để HDRI làm **sky fill**, `SUN` làm Key mềm (`Angle ~2°`).
   - Nếu dùng Image-Plane Sky: dùng shader **`Emission` thuần** (**không** cắm vào `Base Color`), **tắt `Shadow` + `Diffuse` Ray Visibility** (giữ `Glossy`/`Transmission` bật nếu muốn nước/kính phản chiếu trời), và **hướng nắng trên ảnh PHẢI khớp 100% hướng đèn `SUN`** (lật `S X -1` nếu ngược).
7. **Fake Bounce Lighting:** Chỉ đặt ở vùng sàn/tường đang đón nắng trực tiếp (`Area` hoặc `Point` `Radius >= 1m`, công suất tinh tế `50–160 W`). Mặc định tắt `Ray Visibility → Volume Scatter` và `Ray Visibility → Glossy`; chỉ tắt `Multiple Importance` khi thấy đốm sáng lỗi (luôn kiểm tra `hasattr` trên Blender 5.3).
8. **Chẩn đoán bóng tối bất thường:** Dùng `scene.ray_cast` bắn tia về phía đèn `SUN` để tìm vật cản vô tình chắn nắng (như núi nền quá cao hoặc mesh nguồn chưa ẩn).

---

## 2. Vật Liệu PBR Đa Tầng (Bắt Buộc Multi-Material & Multi-Texture Layering — Rule #5, #7 & #10)

- **Tận dụng `Ucupaint` + `Node Wrangler` đã cài sẵn (Rule #10):** Với Hero/kiến trúc lớn cần xếp nhiều lớp chất liệu phức tạp (rêu, wetness gradient mép nước, bẩn khe AO, tróc cạnh Pointiness), ưu tiên dùng **`Ucupaint`** (layer-based phi phá hủy) và **`Node Wrangler`** để dựng & quản lý shader sạch, nhanh, dễ chỉnh sửa.

- **CẤM phủ duy nhất 1 chất liệu/texture đơn điệu lên vật thể lớn hoặc Hero (chống nhìn "tù" & giả):**
  - Mọi công trình, tượng Hero và địa hình phải **tách nhiều material slot** theo đúng cấu tạo vật liệu thực (đá gốc, gỗ mục, ngói ẩm, rêu, kim loại gỉ, vải sờn...).
  - Trong từng vật liệu chính, bắt buộc **kết hợp 2–4 bộ texture PBR** (từ `Model\Materials_Textures\` và `Poly Haven`) qua các lớp mask vật lý:
    1. **`Ambient Occlusion` mask:** Đổ bụi bẩn, rêu mốc, muội khói sâu vào khe hở & chân tiếp đất.
    2. **`Geometry → Pointiness` mask:** Mài mòn, tróc sơn hoặc lộ gờ sáng nhẹ dọc cạnh lồi.
    3. **Chiều cao `Z` & `Normal.Z` mask:** Tách rõ vùng ẩm/bùn rêu chân tường & mặt ngửa lên trời với mặt đứng khô/xước.
    4. **Macro Noise + `Object Info → Random`:** Biến thiên sắc độ, độ cũ, mảng vá & vết loang mưa giữa từng vật thể lặp lại.
    5. **Đa tầng Bump/Normal + Roughness Variation:** Kết hợp Macro bump + Micro normal + tương phản rõ giữa vùng ẩm bóng và vùng bụi nhám để vật thể nổi khối mạnh ngay từ **RAW**.
- **Tỷ lệ màu vàng:** **70–80% màu chủ đạo** (trung tính/bầu trời) : **≤25% màu điểm nhấn** — không chia 50/50. Giữ bóng râm có sắc **xanh mát nhẹ** đối lập nắng ấm.
- **Đặt tên & tái sử dụng:** `MAT_[Surface]_[Descriptor]`.
- **Kiểm tra Node Tree trước khi sửa:** Nhiều asset Poly Haven bọc `Principled BSDF` bên trong **Node Group** — luôn inspect node tree trước khi viết script đổi màu. Đổi màu hoa bằng mask RGB/HSV (ví dụ `R - G`) để không hỏng lá/cuống.
- **Ngưỡng PBR thực tế tham khảo:**
  - Kim loại đánh bóng / xước: `Metallic = 1.0`, `Roughness = 0.1–0.3` / `0.4–0.6`
  - Nhựa / sơn / gỗ thô / bê tông: `Metallic = 0.0`, `Roughness = 0.35–0.55` / `0.5–0.7` / `0.8–0.95`
  - **Lá cây / cánh hoa ngược sáng (Chống xanh nhựa/over-saturated):** Luôn tiết chế độ bão hòa (muted natural greens) và bắt buộc thêm **`Subsurface` / `Translucent BSDF`** để ánh nắng xiên đi xuyên qua tán lá; kiểm tra `Alpha` tránh ô vuông đen.
  - **Waterline Contact & Mặt nước tự nhiên (Chống lộ 3D):** Mọi vật thể tiếp xúc mặt nước bắt buộc có **wetness gradient** thấm ngược theo `Z` (sẫm màu + giảm Roughness) + rêu mốc mép nước + gợn sóng quanh chân + phần chìm khúc xạ mờ dưới nước (bậc thang/chân đá). Mặt nước dùng **2 tầng micro-bump** (`Noise/Wave` lớn cho sóng gió + nhỏ cho độ rung làm gãy nhẹ bóng phản chiếu ngang), kèm lá rụng/cành khô/váng rêu sát mép đá.
- **Nhân vật 2.5D có kênh Alpha:** dùng `Mix Shader(Transparent BSDF, Principled BSDF)` để triệt tiêu bóng hình chữ nhật mờ.
- **Texture đồ họa tự vẽ (Rule #5 & Rule #7):** Với bề mặt cần chi tiết kể chuyện (trang sách cổ, biển hiệu, cờ phướn, giấy tờ, hoa văn), ưu tiên `image-generator` (Nano Banana); **nếu quá tải `HTTP 503` → mở Antigravity Browser vào Gemini Web (`https://gemini.google.com`) dùng chế độ tạo ảnh chất lượng ổn nhất, và DỪNG ngay khi hạn mức ngày chỉ còn ≤ 50%**. Sinh ảnh **flat top-down orthographic albedo** (không bóng gắt, không viền nền) rồi map UV phẳng chuẩn kèm bump/roughness dịu.
- **Cấm:** Tuyệt đối không animate/gán `Emission Strength` vào vật liệu kết cấu dùng chung (chỉ tạo `MAT_LightInst_*` riêng cho từng đèn/vật phát sáng).
- **Quy tắc vòng lặp Lookdev:** Mỗi vòng chỉ thay đổi **1 biến chính** (vật liệu HOẶC đèn) rồi chụp đối chiếu bằng `render_viewport_to_path` + `read_file`.

---

## 3. Render & Compositing (Chuẩn Blender 5.3)

### Thiết lập Engine (Chất lượng TỐI ĐA — Không Giới Hạn)
| Chế độ | Engine | Độ phân giải (`2.39:1`) | Thiết lập khuyến nghị (`configure_cycles_max_quality`) |
| :--- | :--- | :---: | :--- |
| **Preview / Layout / Compare Loop** | **EEVEE** | `1434 × 600` | `taa_samples = 64`, `shadow_pool_size = '2048'`, `gl_texture_limit = 'CLAMP_OFF'`, `use_simplify = False`, tắt Motion Blur |
| **Test Ánh sáng / Vật liệu** | **Cycles GPU** | `1434 × 600` | `samples = 128`, `OpenImageDenoise (RGB_ALBEDO_NORMAL, HIGH, ACCURATE)`, `volume_bounces = 8`, `volume_biased = False`, `texture_limit_render = 'OFF'` |
| **Final Xuất Bản** | **Cycles GPU** | `1920 × 804` *(hoặc **4K `3840 × 1608`**)* | `samples = 512–1024` (Adaptive `0.008`), `OpenImageDenoise (RGB_ALBEDO_NORMAL, HIGH, ACCURATE)`, `filter_width = 1.2–1.4`, `max_bounces = 16`, `volume_bounces = 8–16` (`volume_biased = False`), `transparent_max_bounces >= 32`, `texture_limit_render = 'OFF'`, HDRI **8K** |

### Color Management & 4-Pass Compositor Stack (100% Blender 5.3 Phi Phá Hủy)
- **Color Management (`reference-lighting.md v2.3`):** `use_white_balance = True` (`6500K`, `tint = 0.0`). Mốc an toàn: **`AgX` + `AgX - Base Contrast`**; so A/B với **`AgX - Medium High Contrast`** hoặc **`Khronos PBR Neutral`** trước khi khóa đèn (**tránh `Very High Contrast` / `Punchy`**).
- **Preset Backlit Dappled-Sun (`reference-lighting.md` mục 4F):** Với cảnh rừng phế tích/nắng ngược xiên kiểu *NieR*: hạ World lạnh `0.22–0.28`, **tách đôi `LGT_Key_DappledSun` (ấm `5000K`, `SPOT 35°–42°`, KHÔNG gobo chắn Hero) và `LGT_Back_HazeShaft` + `GOBO_Canopy_Shafts` riêng** (cắt god-rays sau hậu cảnh rối), `LGT_Bounce_Cool` (`visible_glossy=False`, `visible_volume_scatter=False`), `Volume Scatter` (`Anisotropy 0.78–0.82`, **`volume_bounces = 8–16`**, **`volume_biased = False`** unbiased), lá tối tiền cảnh + `DoF f/1.6–2.4`.
- **Render Passes bắt buộc (bật 1 lần trong View Layer):** `Combined` (ra `03_raw.png`), `Mist` (ra `02_mist.png` và cấp cho COMP), `AO`, `Emit` (+ `Cryptomatte` nếu cần chỉnh cục bộ), Cycles **`transparent_max_bounces >= 32`**.
- **Beauty COMP Stack (`COMP_04_ATMOSPHERIC_MASTER` — `scripts/blender_4pass_helpers.py`):**
  1. Tạo `VL_CleanPasses` (`32–64 spp`, loại `COL_Volumetrics`/`COL_FogCards`/`Assets_Source`) cấp `Mist`, `AO` và **Sky Mask độc lập** (không dùng Mist làm Sky Mask).
  2. Dựng 6 Node Group (`GRP_01..GRP_06`, **19 socket thật**) với **2 preset**:
     - **`preset="clean"` *(mặc định)*:** sạch trong veo, `Fog Glow` nhẹ (`Threshold >= 1.25`), tắt `Streaks / DirBlur / Flare / Vignette`.
     - **`preset="cinematic_backlit"`:** bật **`Streaks`** (`Streaks Angle = -0.35` — API Blender 5.3.1), **Anisotropic Sun-Wash Blur** có mask góc đón nắng (giữ Hero nét), **`SCREEN` bokeh lens flare mờ** (`opacity <= 0.065`), Color Filter `Bright/Contrast + Lift/Gamma/Gain` sạch — **vẫn `ENABLE_VIGNETTE = 0`, 0 grain/LUT/chromatic aberration**.
  *(Lưu ý: `AreaLight` trong Blender 5.3 không còn `use_multiple_importance_sampling` trực tiếp trên data — luôn kiểm tra `hasattr` trước khi gán.)*
- **Chốt chặn kiểm định tự động trước khi giao:** Chạy **`scripts/validate_gate.py`** (`gate="final"`, đạt `0 FAIL`) + đối chiếu checklist mục 8 của `reference-lighting.md` → xuất đủ **`01_clay.png`, `02_mist.png`, `03_raw.png`, `04_comp.png`, `00_breakdown_4pass.png`** vào `01_Projects\<tên_dự_án>\renders\` và mở kiểm tra bằng `read_file`.
