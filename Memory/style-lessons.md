# Nhật ký Style & Bài học tốt nhất (Style Lessons)

Ghi ngắn gọn những điểm người dùng thích nhất, những lỗi từng gặp và cách xử lý chuẩn để các scene sau càng sát gu & sát ảnh tham chiếu hơn.

---

## Tổng kết từ Scene `10_Hill_Chair_01` (2026-12-24)

### Điểm làm tốt cần giữ
- Lên kế hoạch chi tiết trước khi dựng, ưu tiên asset có sẵn trong `Model\`.
- Render kiểm tra từng bước: **bố cục thô → cây cỏ + mây → polish ánh sáng & màu**; luôn nhìn ảnh render thật bằng `read_file` trước khi báo xong.
- Giữ **khoảng trời xanh sạch ngay sau lưng Hero** để silhouette nổi bật rõ.
- Ghép **mây 3D volumetric** có biên bông cải thật thay vì chỉ dựa vào HDRI tĩnh (quay được chuyển động camera cho video).
- Đổi tông màu hoa bằng mask shader không phá hỏng texture gốc trên đĩa.

### Lỗi đã gặp & cách tránh lần sau
- **Không giả định node shader luôn có `BSDF_PRINCIPLED` ở cấp ngoài cùng:** Luôn kiểm tra cấu trúc node của asset Poly Haven (thường nằm trong Node Group) trước khi chỉnh màu.
- **Mây volumetric không được để emission quá cao:** Làm phẳng mất bóng xanh-xám dưới bụng mây; đồng thời dùng world-space noise để chi tiết biên mây đồng đều giữa các khối.
- **Không đặt mô tiền cảnh quá cao ở bước layout:** Mô tiền cảnh phải thấp đúng tỷ lệ góc ảnh tham chiếu, chỉ giữ chỗ cho hoa bokeh ở mép dưới.
- **Lưu ý quy trình mới từ người dùng (Rule #1):** Từ giờ trở đi, nếu `Model\` thiếu asset → **tìm & tải trên browser trước**; nếu không có mới tự nặn → và **luôn dừng lại gửi preview cho người dùng duyệt OK rồi mới chạy tiếp**.
- **Lưu ý render trên Blender 5.3:** `render_viewport_to_path` lưu ảnh vào thư mục temp của MCP — sau khi render final xong nhớ copy sang `01_Projects\<tên>\renders\`. Giữ chất lượng tối đa (`configure_cycles_max_quality`: `volume_bounces = 8–16`, `volume_biased = False`, `transparent_max_bounces >= 32`, `texture_limit_render = 'OFF'`).

---

## Tổng kết từ Scene `08_PJ_08_` — Con đường Trường học Hoa Anh Đào Nhật Bản (2026-12-24)

### Điểm làm tốt cần giữ
- **Bảo mật tuyệt đối khi dùng Nano Banana:** Chỉ tạo ảnh tham chiếu bối cảnh trống 100%, không đưa ảnh hay thông tin nhân vật vào tool tạo ảnh.
- **Áp dụng chuẩn Rule #1 & Gate 2:** Tải 6 model Nhật realistic high-poly (`2K–4K GLB`) từ Sketchfab sau khi người dùng đăng nhập, sắp xếp đúng phân mục `Model\`, phát hiện `japanese_high_school.glb` có `0` texture và nâng cấp ngay bộ PBR tường bê tông kem Nhật + kính phản chiếu bằng **Nano Banana**, gửi ảnh duyệt Gate 2 trước khi lắp scene.
- **Tích hợp nhân vật 2.5D PBR (6 maps) siêu sạch:** Quét kênh Alpha bằng `numpy` để xác định chính xác đáy đế giày (`0.0mm` bay chân), nối đủ Base Color + AO + Roughness + Metallic + Normal Map + micro-Displacement, và dùng **`Mix Shader(Transparent BSDF, Principled BSDF)`** để triệt tiêu 100% bóng hình chữ nhật mờ dưới chân.
- **Màu sắc trong trẻo (ghi chép cũ trước chuẩn thống nhất `v3.0`):** Clamp đỉnh nắng cháy trong HDRI để HDRI đóng vai trò **sky fill xanh lam mát**, để `SUN` góc trên-trái kiểm soát hoàn toàn bóng nắng sạch và bóng tán hoa anh đào loang trên mặt nhựa đường. *(Hiện tại mặc định toàn hệ thống dùng `reference-lighting.md v3.0`.)*

### Lỗi kỹ thuật đã gặp & cách tránh lần sau
- **Ẩn bộ sưu tập nguồn (`Assets_Source`) phải đệ quy (`hide_render` + `hide_viewport` trên mọi subcollection & object):** Ẩn mỗi collection cha có thể để lọt mesh con vào Cycles (ví dụ `Src_Mountain` hay mảnh `geo.001..005` rơi lại).
- **Khi render bị tối bất thường, dùng ngay `scene.ray_cast` bắn tia về phía đèn `SUN`:** Phát hiện tức thì vật cản trên cao (ví dụ mesh copy chưa reset `matrix_parent_inverse` hoặc núi nền đặt quá cao chắn nắng).
- **Model tòa nhà tải về thường dính tường rào / sân rộng sẵn:** Luôn kiểm tra và ẩn các mảnh rào/sân thừa để không cắt ngang lòng đường scene chính.

---

## Tổng kết kỹ thuật từ `11_Traffic_Light_Test` & `12_Jiufen_Stairway` (2026-12-24)

- **Blender 5.3 Compositor API mới:** Dùng `scene.compositing_node_group` (không phải `scene.node_tree`); node `CompositorNodeGlare` chỉnh qua socket (`inputs["Type"].default_value = 'Fog Glow' / 'Streaks'`, `Threshold`, `Strength`, `Size`, `Streaks`) và nối ra `NodeGroupOutput`.
- **Tránh đặt hướng đèn `SUN` sai bằng Euler đoán tay:** Dùng vector chuẩn pointing **từ chủ thể về phía mặt trời** rồi gọi `sun.rotation_euler = sun_dir.to_track_quat('Z', 'Y').to_euler()`, kiểm chứng ngay bằng `scene.ray_cast`.
- **Kiểm tra modifier & texture thừa khi import asset ngoài:**
  - Luôn kiểm tra modifier ẩn nặng trên asset import (ví dụ `pink_lilies_and_roses_bouquet.blend` gắn sẵn `SUBSURF + SOLIDIFY` lên mesh 33K poly — gỡ modifier thừa giúp file nhẹ từ `206 MB → 8,25 MB` và render sạch nhanh hơn nhiều).
  - Kiểm tra ảnh `4096×4096` nhúng trong `.glb` (ví dụ `a20_city_bicycle_4k.glb` mang 10 ảnh 4K = `640 MB RGBA`); vật thể ở xa/góc tối có thể tối ưu shader PBR gọn hơn hoặc chạy headless CLI `blender.exe --background`.
- **Tối ưu texture đồ họa (biển hiệu/đèn lồng/cờ vải) bằng Nano Banana:** Sinh ảnh phẳng orthographic (`sRGB`), tạo UV phẳng chuẩn, giảm `Emission Strength` vừa phải (`0.85–1.05`) để giữ sắc nét thư pháp dưới `AgX`.

---

## Tổng kết từ Scene `14_Overgrown_Library_Sanctuary` (2026-12-25)

### Điểm làm tốt cần giữ
- **Hợp nhất 2 ảnh tham chiếu dọc thành khung ngang Cine `2.39:1`** (cửa sổ vòm + quạ trái, cầu thang + Hero Mèo + màn dây leo giữa, kệ sách 2 tầng + gác lửng phải) và qua đủ Cổng duyệt #1 trước khi dựng.
- **Triển khai chuẩn Rule #4 (No Dead-End Backdrops):** Xóa sạch tường cụt/tấm sáng phẳng sau đỉnh cầu thang & hai góc bên; kéo dài hành lang cột vòm trái, kệ sách + thang gỗ phải và hành lang tầng trên sâu về phía sau.
- **Triển khai chuẩn Rule #5 (Anti-Kitbash Craftsmanship):** Gom các chi tiết tự nặn vào `COL_VFX_Organic` (dây leo quấn lan can + 84 lá, rễ cây bám trụ, 28 mảnh đá vụn, vũng nước phản chiếu, đèn lồng sắt lục giác, 14 trang sách & 18 lông quạ bay) và dùng **Nano Banana** tự vẽ texture trang sách cổ (`antique_book_pages.jpg`) map UV phẳng chuẩn.
- **2-Layer Volumetrics + Blender 5.3 Compositor `Fog Glow`:** `VOL_ScatterBox` giữ cực thấp và trong suốt sát camera 3 m để ảnh nét sâu, còn 4 khối `VOL_*Beam` có falloff xuyên tâm `Generated` mượt + noise dải dọc (`Anisotropy = 0.85`) tạo tia nắng cửa sổ & giếng trời nổi rõ (`1920×804`, 128 spp).

### Lỗi kỹ thuật đã gặp & cách tránh lần sau
- **Pack nhiều object Poly Haven (như `decorative_book_set_01`) có thể lẫn đĩa nền studio trắng:** Luôn lọc mesh theo kích thước thực tế (ví dụ `max(dim) < 0.8m`) trước khi join/instance, tránh kéo giãn đĩa nền thành vật lạ trên kệ.
- **Import `.glb` nhiều mesh (như `crow_ascend.glb`) có thể tách riêng mesh mắt nhỏ:** Chọn mesh chính theo số vertices lớn nhất (`max(meshes, key=lambda o: len(o.data.vertices))`) và nhớ **unparent + bake `matrix_world`** trước khi chuẩn hóa kích thước & grounding `0.0mm`.
- **Đèn `AREA` đặt gần cửa sổ chắn tầm nhìn camera:** Bắt buộc đặt **`visible_camera = False`** để không hiện mảng xám phẳng lấp ô cửa. `AreaLight` trong Blender 5.3 không còn `use_multiple_importance_sampling` trực tiếp trên data — luôn bọc bằng `hasattr`.
- **Cây ngoại cảnh đặt quá sát cửa sổ (`X = -5.5m`):** Thân cây sẽ chắn kín cửa & chặn luồng tia nắng `SPOT` / `SUN`. Luôn đẩy cây nhiều lớp lùi xa ngoài cửa (`> 6m`) để tán lá thoáng đẹp và tia nắng xiên sạch xuống nền.

---

## Nâng cấp Chuẩn Quy Trình 4-Pass: `CLAY → MIST → RAW → COMP` (2026-12-25)

- **Triết lý mới được người dùng chuẩn hóa (Rule #6 & `reference-4pass.md`):** Mọi scene từ nay đi qua 4 bước bắt buộc **CLAY → MIST → RAW → COMP**, trong đó **tập trung ở mức CAO NHẤT vào 2 bước CLAY và MIST** để tối đa hóa hình khối, mật độ chi tiết (Macro/Meso/Micro + Scale Cues) và chiều sâu không gian (`≥4–5` bậc xám rõ rệt).
- **Cổng duyệt #2 (`CLAY + MIST Gate`):** Bắt buộc gửi song song `01_clay.png` (AO, bảo toàn Alpha lá cây/nước) và `02_mist.png` (`Transparent Bounces ≥16`, *chuẩn hiện tại `v1.9.2`: `>= 32`*, tách nền sau Hero tối thiểu `+0.15` bậc) chờ người dùng xác nhận OK trước khi sang **RAW** và **COMP**.
- **COMP 100% Blender 3D + Compositor phi phá hủy:** Kết hợp `Mist Pass` (haze có màu khí quyển + giảm bão hòa xa) + **Fog Cards / VDB cloud wisps** (`visible_shadow = False`) + `AO` subtle punch + `Glare (Fog Glow)` + `Color Balance`, giữ trọn khả năng quay video 3D.
- **Đầu ra Final chuẩn hóa:** Xuất đủ 4 pass riêng (`01_clay.png`, `02_mist.png`, `03_raw.png`, `04_comp.png`) + tự động ghép ảnh Breakdown 2×2 **`00_breakdown_4pass.png`** vào `01_Projects\<tên>\renders\`.

---

## Bài học quan trọng từ Scene `15_Shituocheng_Ancient_City` (2026-12-25)

### Điểm làm tốt cần giữ
- **Chạy trọn vẹn quy trình 4-Pass (`CLAY → MIST → RAW → COMP`):** Thang chiều sâu MIST tách sạch 5–6 bậc xám (`Start = 3.2m`, `Depth = 235m`, `QUADRATIC`, `Transparent Bounces = 24`), sống mái cong ôm sát, Alpha rách mép cờ phướn bảo toàn trên cả CLAY & MIST, 7 Fog Cards (`visible_shadow = False`) + Blender 5.3 Compositor phi phá hủy + tự động xuất `00_breakdown_4pass.png` 2×2.

### Phản hồi trực tiếp từ người dùng & Quy tắc mới bắt buộc rút ra
1. **Tối thiểu hóa tuyệt đối việc tự nặn — ưu tiên 4 cấp (Rule #1):** Tự nặn bằng code/sculpt tốn công mà dễ thua độ sắc nét của model scan/artist thật. Từ nay **ưu tiên số 1 là tìm & tái sử dụng tối đa `Model\` → (2) tải model ngoài → (3) Kitbash ghép nhiều model sẵn có lại với nhau** để tạo ra vật thể/bối cảnh; **tự nặn chỉ là phương án cuối cùng** khi mọi cách trên đều không làm được nữa (và nếu buộc phải nặn phải đầu tư rất kỹ vào tạo hình).
2. **Cấm gán duy nhất 1 chất liệu/texture đơn điệu lên vật thể (Rule #5):** Khi một tượng, mái nhà hay tường chỉ phủ 1 loại chất liệu đồng nhất, nhìn RAW sẽ bị "tù" và thiếu chân thật. Bắt buộc tách **nhiều material slot** và **kết hợp 2–4 lớp texture PBR** qua `AO`, `Pointiness`, chiều cao `Z`/`Normal.Z`, `Object Info → Random`, đa tầng Bump & Roughness để làm nổi khối mạnh ngay từ RAW.
3. **Fallback tạo ảnh khi Nano Banana quá tải 503 (Rule #7):** Khi `image-generator` báo lỗi quá tải (`503 UNAVAILABLE`), chuyển sang mở **Antigravity Browser → Gemini Web** (`https://gemini.google.com`) dùng chế độ tạo ảnh chất lượng ổn nhất — **nhưng PHẢI dừng ngay nếu hạn mức tạo ảnh trong ngày chỉ còn ≤ 50% (một nửa)** để bảo toàn hạn mức cho người dùng.

---

## Bài học cốt lõi về CLAY & MIST từ Scene `16_Sunken_Goddess_Sanctuary` qua Swarm (2026-12-26)

### Điểm làm tốt cần chuẩn hóa thành mặc định
- **Swarm phân vai + kiểm định định lượng (`builder ↔ critic`):** Vòng phản biện độc lập đã bắt và sửa sạch trước khi lên màu: bỏ thẻ nền vuông z-fighting dưới chân Pilgrim, neo lại dây leo FG lơ lửng, nâng vòm Oculus từ 16 → 96 đoạn + gân cốp-pha, bỏ 2 cành cây đâm ngang trời, và hạ `-0.35 m` bịt kín vệt sáng đường nước ở bản final `1920×804`.
- **Kỹ thuật `VL_CleanPasses` trị dứt điểm nhiễu đốm đen Volumetric + Mist:** Khi scene có khối tia nắng `VOL_GodRay_*` (`Volume Scatter`), tia `Mist` bị chặn ngẫu nhiên tạo đốm đen nặng trên `04_comp.png` (và `AO` pass coi trời là `0.0`). Tách riêng View Layer **`VL_CleanPasses`** (`16 spp` ở bản cũ; *chuẩn hiện tại `v1.9.2`: `32–64 spp`*, loại `COL_Volumetrics`, `COL_FogCards`, `Assets_Source`) cấp `Mist` + `AO` (có sky-mask `Mist < 0.992`) vào `scene.compositing_node_group` triệt tiêu **100% speckles** mà vẫn giữ khả năng quay video 3D.
- **Hiệu chuẩn MIST cho ngoại cảnh sâu (`> 200 m`):** `INVERSE_QUADRATIC` (`start=17.5, depth=295.0`) trải mượt cả 10 dải histogram và đạt chuẩn 5 bậc xám (`FG 0.07–0.14` → `Near-MG 0.17–0.30` → `Hero 0.44–0.53` → `Far-MG 0.67` → `Far-BG 0.86+`), trong khi `QUADRATIC` gốc dồn FG–Hero về quá tối (`< 0.07`).

### Vi phạm Rule & Lỗi CLAY/MIST nghiêm trọng đã gặp — Bắt buộc nhớ vĩnh viễn
1. **Vi phạm Rule #4 — Hậu cảnh & đường chân trời kết thúc bằng nền trắng rỗng (`1.000`):**
   - Trong `02_mist.png` (`18.5%` pixel = `1.000`), phía sau vòm Oculus, khe giữa các tháp monolith và ngay mép nước sau hông tượng bị **rơi thẳng vào mảng trắng rỗng `#FFFFFF` (`1.000`)** do `great_mountain` không lộ đủ dọc suốt đường chân trời.
   - **Quy tắc khóa cứng:** Bậc 5 (`Far-BG Horizon`) **BẮT BUỘC** phải có dãy núi sương / đồi / skyline kiến trúc 3D phủ liên tục dọc đường chân trời ở dải **`0.78–0.94`** — **CẤM tuyệt đối** để hậu cảnh hoặc mép nước kết thúc bằng mảng trắng rỗng `1.000` (giá trị `1.000` chỉ nằm ở khoảng trời mở phía trên đỉnh núi/kiến trúc xa).
2. **Lỗi Kitbash cắt rời chi & Critic bỏ lọt lỗ hổng Hero (`v7b → v8c`):**
   - Khi ghép `cemetery_angel_leubner` + `veiled_lady_mia_stw`, việc cắt rời và xoay cánh tay `-30°` bằng bounding-box đã xé toạc vai/nách, tạo ra miếng vá ống rỗng + khối cầu lộ liễu — nhưng `critic` lại xem nhẹ là "khe `~4px` để Pha 5 che bằng dây leo" cho tới khi người dùng phát hiện trực tiếp!
   - **Quy tắc khóa cứng:** **KHÔNG BAO GIỜ** cắt rời chi/tay áo khỏi scan gốc rồi vá tạm; giữ liền khối gốc (nghiêng cả root hoặc uốn mềm Armature/Lattice), **bắt buộc kiểm chứng 3 góc cận cảnh Hero (chính diện, trái 3/4, phải 3/4)** kết hợp **flood-fill kiểm tra `0` pixel lọt trời (`> 0.60`) trên `02_mist.png`** trước Cổng duyệt #2 — cấm tuyệt đối đẩy lỗi hở khối sang Pha 5.
3. **Alpha-Preserving Clay bị lọt sắc nâu/xanh từ nhánh `Subsurface/Translucent`:**
   - Ở bản `01_clay.png` final, tán `big_banyan_tree_sf` vẫn còn vệt nâu nhẹ do script Clay chỉ ghi đè `Base Color` mà bỏ sót socket màu phụ (`Subsurface`/`Translucent`). Script Clay phải trung tính hóa **mọi** nhánh màu/tán xạ và chỉ giữ duy nhất socket `Alpha`/`Opacity`.
4. **Cẩn trọng `AgX - Medium High Contrast` + Vignette mạnh ở COMP:**
   - Dễ bóp đen chết vách đá FG (`p10 = 0.009`); chuyển sang **`AgX - Base Contrast`** + Vignette dịu (`0.09`) + `Lift` tinh tế giữ trọn tầng đá bazan mà vẫn có độ sâu điện ảnh.

### 10 Tiêu chuẩn Chuyên môn ArchViz & Environment Art học được từ đánh giá `16_Sunken_Goddess_Sanctuary` (2026-12-26)
1. **Chống Void Horizon / Diorama Effect:** Mặt nước tụt thẳng vào trời trắng `1.000` làm scene giống sa bàn trôi nổi → bắt buộc dựng **2–3 lớp silhouette cực mờ ở xa** (`Mist 0.80–0.95`: đồi thấp, cầu cạn đổ nát, cụm cao ốc hoang phế) mở rộng thế giới ra hàng cây số.
2. **Light Motivation & Warm/Cool Focal Pool:** God-rays chéo từ trên-trái mà nền trời âm u phẳng (overcast) là mâu thuẫn vật lý → góc trên-trái phải có **khoảng hở mây sáng gắt (`blown-out sky glow`)**, đánh Key Light ấm **`4200K–5000K`** thành **Focal Pool of Light** quét ngang tay giơ/vai/mặt Hero và vệt sáng nước quanh nhân vật (tạo rõ **rim light + core shadow**, chống Hero sáng đều phẳng lì), giữ FG/BG bóng râm lạnh **`7500K+`**.
3. **Waterline Contact (Dấu hiệu #1 lộ 3D):** Cắm thẳng tượng/cột/bậc thang/nhân vật xuống mặt nước sạch bong nhìn giả tức thì → bắt buộc **wetness gradient** thấm ngược + rêu mép nước + **vòng gợn sóng quanh chân** + **bậc thang chìm mờ dưới nước khúc xạ**, và nhân vật đứng trên **tảng bê tông vỡ/bậc đá chìm nửa nước** (không "đi trên mặt nước").
4. **Mặt nước 2 tầng micro-bump + rác hữu cơ ven bờ:** Không để gương phẳng 100% — pha sóng gió lớn + rung phản chiếu nhỏ làm gãy nhẹ bóng đổ ngang, rải lá rụng/cành khô/váng rêu sát mép đá.
5. **Bê tông quy mô lớn (Structural Integrity):** Công trình lớn không đúc liền nhẵn mịn/bevel quá sạch — cần **formwork seams** (mạch ngừng cốp pha), **expansion joints** (khe co giãn), **tie-rod holes** (lỗ ty ren), **concrete spalling lộ cốt thép gỉ (exposed rebar)** tại góc chịu lực, và sàn cao ốc đổ nát phải có tường vỡ nội thất + đống xà bần trên từng tầng.
6. **Chống Miniature Effect (Scale & Texel Density):** Lá dương xỉ FG, tán cây và dây leo đỉnh vòm quá to so với nhân vật `1.75 m` làm công trình `30–40 m` bị nhỏ lại như mô hình — luôn khóa kích thước lá theo chuẩn người thật.
7. **Foliage SSS & Biological Vines:** Lá cây thiếu `SSS/Translucency` ngược nắng sẽ bị xanh bão hòa giả nhựa; dây leo trên đỉnh vòm phải có **thân gỗ/rễ chính bám dọc vết nứt kết cấu từ dưới lên**, cấm dán cụm rời rạc (floating scatter).
8. **Tách Hero Clarity trên MIST (`0.25–0.38` vs `0.50–0.70`):** Không để Hero cùng giá trị xám (`~0.45–0.55`) với vòm bê tông & tòa nhà sau nó, tránh Compositor phủ mờ Hero y hệt hậu cảnh.
9. **Cứu Crushed Blacks ở đá FG:** Không để khối đá FG chiếm 1/5 khung thành mảng đen đặc chết — nâng nhẹ black point hoặc thêm Sky Fill / Rim Light lạnh cực nhẹ giữ nổi thớ đá.
10. **Tiểu tiết bố cục "đắt tiền":** Xử lý **Edge Tension** góc trên-trái (không cắt lửng lơ nhà hiện đại sát mép khung); gom **đàn chim thành 1–2 cụm có hướng bay rõ** dẫn mắt về Hero (tránh rải đều confetti hay dính viền vòm/ngọn cây); **dây cáp treo** phải chùng bất đối xứng + có ngàm/móc sắt gỉ ở 2 đầu neo + 1–2 sợi mảnh đứt bay gió.

---

## Bài học Thống Nhất Chuẩn Ánh Sáng `v3.0` (`_Lighting_Test_v23` fix, 2026-12-29)

- **Nguyên nhân khiến `_Lighting_Test_v23` cũ bị xám sữa phẳng lì (`p90/p10 = 3.5×` thay vì `117.5×`!):**
  1. **Double Fog:** bật `MIST_STRENGTH=0.16` đè lên 3D `VOL_Atmosphere_Box`, rửa trôi bóng râm đen sâu (`darkRGB [0.002, 0.026, 0.040] → [0.072, 0.162, 0.177]`).
  2. **World Ambient quá sáng 6×:** dùng `kelvin_to_rgb(6900) × 0.20` (`~0.19` linear xám) thay vì xanh-ngọc lục bảo sâu `(0.12, 0.20, 0.24) × 0.22` (`~0.03–0.05` linear).
  3. **Sai tỉ lệ công suất & vị trí đèn:** `LGT_Key_DappledSun` tụt từ `8800 W → 2850 W` và lùi ra sau Hero (`Y=+2.2` thay vì `-1.2`); `LGT_Back_HazeShaft` tụt `11000 W → 4200 W`; `LGT_Bounce_Cool` tăng gần 5× (`24 W → 115 W`); thêm `LGT_Rim_Crisp 420 W` làm phẳng bóng tối bên phải.
  4. **Bề dày khối & DoF:** dùng `primitive_cube_add(size=1.0)` thay vì `size=2.0` khiến dầm cầu mỏng còn một nửa; lá tiền cảnh nhỏ & `f/2.2` thay vì `f/1.6`.
  5. **Thứ tự Flare trong `COMP_04`:** chuyển 4 đốm `SCREEN` bokeh flare vào `GRP_04_ATMOSPHERIC_GLOW` (chạy **TRƯỚC** `GRP_05_COLOR_BALANCE`) để hòa vào Color Filter cuối cùng.
  6. **Bug gốc nghiêm trọng của Blender 5.3.1 (`root NodeGroupInput = 0.0`!):** Khi `COMP_04_ATMOSPHERIC_MASTER` gắn trực tiếp làm `scene.compositing_node_group`, mọi socket từ `NodeGroupInput` ở cấp root (`ENABLE_STREAKS`, `ENABLE_DIR_BLUR`, `ENABLE_FLARE`, `CONTRAST`, `COLOR_BALANCE`, `GLOW_STRENGTH`, `FLARE_STRENGTH`) **đều âm thầm trả `0.0`** thay vì `interface.default_value`! Phải bọc `COMP_04_ATMOSPHERIC_MASTER` thành node instance **`COMP_04_MASTER`** bên trong **`COMP_04_SCENE_ROOT`** và gán trực tiếp lên `master_node.inputs[k].default_value`. *(Kết quả sau khi vá: `p05=0.001, p10=0.005, p50=0.201, p90=0.498, p99=0.813, p90/p10=104.1×`, sai số RGB trung bình `≤ 0.004` so với ảnh mục tiêu!)*
- **Giải pháp chuẩn hóa vĩnh viễn:** Đóng gói **`apply_unified_backlit_lighting(scene, hero_loc=..., scene_scale=...)`** + wrapper **`COMP_04_SCENE_ROOT → COMP_04_MASTER`** vào `scripts/blender_4pass_helpers.py`, đổi mặc định `setup_comp_04_master` sang **`preset="cinematic_backlit"`** (`ENABLE_MIST=0` & `ENABLE_AO=0` khi có 3D volume box), thêm kiểm tra **`no_root_group_input_bug`** và **`no_double_fog`** vào `scripts/validate_gate.py`, và viết lại **`Memory/reference-lighting.md` → `v3.0`**.

