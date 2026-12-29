# Quy tắc bắt buộc (Memory Rules)

---

## Rule #1 — Quy trình 4 cấp (Tái sử dụng `Model\` & Tìm/tải `Fab`/`Poly Haven` → `2b` `Sketchfab`/`BlenderKit` → Kitbash → Tự nặn cuối cùng) & Cổng duyệt #1

Áp dụng cho **mọi model / asset** cần cho scene tham chiếu từ ảnh — **ưu tiên #1 là tái sử dụng `Model\` và tìm/tải từ `Fab` & `Poly Haven`; chỉ khi KHÔNG có mới sang `2b` (`Sketchfab` / `BlenderKit`), tránh tối đa nhất có thể việc tự nặn**:

### Bước 1 (Ưu tiên #1 — CAO NHẤT): Tái sử dụng `Model\_Asset_Catalog\` **và** Tìm & tải ưu tiên `Fab` / `Poly Haven`
- **A. Kiểm tra & tái sử dụng tối đa thư viện `Model\_Asset_Catalog\`:**
  - **KHÔNG chỉ đọc tên file để đoán model.** Bắt buộc tra cứu trong **`C:\Users\CThanhDev\Documents\03-Creative\Blender\Model\_Asset_Catalog\`** (`catalog.json` + `contact_sheets\` + ảnh trong `previews\` hoặc `index.html`):
    - Lọc ứng viên theo từ khóa / danh mục / kích thước / poly count trong `catalog.json`.
    - Dùng `read_file` **mở xem trực tiếp ảnh preview** để so sánh dáng (silhouette), chất lượng bề mặt/PBR, hướng mặt trước/sau và độ phù hợp với **góc máy & ảnh tham chiếu**.
    - **Tận dụng tối đa tái sử dụng:** Không chỉ dùng nguyên bộ model mà chủ động tách lấy các bộ phận/module chất lượng cao từ các pack `.blend`/`.glb` có sẵn (mái ngói, cột, lan can, đá tảng, thân cây, đèn, đạo cụ) để tái dùng triệt để.
    - Đảm bảo không chọn nhầm asset gắn cờ **`SKIP_MISSING_TEX`** (`tex_audit_status = UNRESOLVED_MISSING_TEX`, ví dụ 20 model `Rare_Coral_Pack_20` thiếu toàn bộ texture trên đĩa); với nhóm `RECOVERABLE_TEX` (`VEG_Meadow_And_Pine`, `flower_gazania`, `leipoldtia_schultzei`, `crow_animated_ostapenko`), relink texture có sẵn trong `Model\` trước khi dùng.
    - Kiểm tra cờ cảnh báo (`MISSING_TEX`, `SKIP_MISSING_TEX`, lỗi tỷ lệ, trùng lặp LOD) trước khi quyết định lấy model.
  - *(Nếu `_Asset_Catalog\` chưa được khởi tạo cho một model cũ/mới, bắt buộc render preview theo **Rule #3** trước khi đưa vào scene.)*
- **B. Song song ưu tiên #1 khi cần tìm & tải model mới (chuẩn PBR cao nhất — BẮT BUỘC dùng subagent `browser` / `/browser`):**
  - **Cấm dùng API thô / `curl` / script Python HTTP để tìm hoặc tải model trên web:** phải luôn delegate cho **subagent `browser` (`/browser`)** vì **phiên trình duyệt của người dùng đã đăng nhập sẵn** (`Fab`, `Sketchfab`, `BlenderKit`, `Poly Haven`), còn gọi API sẽ không có session đăng nhập.
  1. **[Fab — Quixel Megascans & Megaplants](https://www.fab.com/)** (photogrammetry tả thực, cây Megaplants, decal/môi trường; giấy phép Fab Standard).
  2. **[Poly Haven](https://polyhaven.com/)** (CC0 100%, texture đồng đều 4K–8K, topology & UV sạch).

### Bước 2b (Fallback — CHỈ khi Bước 1 không có `Model\` lẫn `Fab`/`Poly Haven`, hoặc bị chặn login khi chạy tự động)
- Mở **subagent `browser` (`/browser`, tận dụng phiên đã login sẵn — không gọi API thô)** để tìm & tải tại (xem chi tiết ưu điểm & giấy phép tại [reference-models.md](reference-models.md)):
  3. **[Sketchfab](https://sketchfab.com/)** (mạnh về di tích, đồ cổ, đạo cụ Nhật/châu Á, nhân vật cách điệu; xoay soi wireframe & texture trước khi tải; kiểm tra giấy phép CC0/CC-BY/cá nhân).
  4. **[BlenderKit](https://www.blenderkit.com/)** (tiện kéo-thả qua add-on, ưu tiên asset gói free chất lượng tốt).
  5. **Nguồn miễn phí/CC0 trực tiếp khác không yêu cầu đăng nhập** (ví dụ `AmbientCG`, `Smithsonian 3D`, `Quaternius`, `Poly Pizza`, `CGTrader Free` không login...) khi các trang trên yêu cầu đăng nhập trong chế độ tự động.
- **Tiêu chí chọn chất lượng:** **Realistic nhất, high-poly nhất, silhouette & UV sạch**, ưu tiên định dạng `.blend`, `.glb`, `.gltf`, `.fbx` kèm texture PBR (2K–4K+).
- **Quy tắc tải & dừng an toàn:**
  - Nếu trang web **tải trực tiếp miễn phí** (không đăng nhập / paywall / CAPTCHA) → tải về, giải nén gọn gàng, **sắp xếp đúng phân mục trong `Model\`** (xem bảng phân loại trong [reference-models.md](reference-models.md)).
  - Nếu gặp trang web **yêu cầu đăng nhập, trả phí, CAPTCHA hoặc bị chặn** → ở chế độ bình thường **dừng lại báo người dùng**; ở chế độ tự động thì **chuyển sang nguồn miễn phí không yêu cầu login khác**, tuyệt đối không vượt cổng đăng nhập/CAPTCHA.
- **Bắt buộc nâng cấp Đa Lớp PBR / Texture sau khi tải (tránh nhìn đơn điệu/tù — xem Rule #5 & Rule #7):**
  - Sau khi tải về, **không gắn thô nguyên bản 1 chất liệu đơn điệu**: phải xem trực quan, **kết hợp nhiều lớp texture PBR** (pha thêm bẩn khe AO, mòn cạnh Pointiness, rêu/ẩm theo chiều cao, biến thiên Roughness/Bump) cho nổi khối và ăn nhập mood dự án.
  - Nếu cần sinh/nâng cấp map PBR hoặc góc nhìn tham chiếu → dùng `image-generator` (Nano Banana), hoặc **Fallback qua Antigravity Browser → Gemini Web** (theo **Rule #7**, giữ hạn mức ngày > 50%).
  - Hoàn tất tải & tinh chỉnh PBR → **mặc định render ảnh preview lưu vào `Model\_Asset_Catalog\` + cập nhật `catalog.json` / `index.html`** (xem **Rule #3**).

### Bước 3 (Ưu tiên #3 — BẮT BUỘC THỬ TRƯỚC KHI NGHĨ ĐẾN TỰ NẶN): Kitbashing & Kết Hợp / Mix Model Thành Lớp Bề Mặt Thống Nhất
- **Hiểu đúng bản chất "Kết hợp / Mix model" (`scripts/blender_model_mixer.py`):**
  - Khi có nhiều file model `.blend`/`.glb` (ví dụ: **hoa + cỏ + lá rụng + rêu + đá sỏi**), **"mix/kết hợp"** KHÔNG phải là đặt từng cụm rời cạnh nhau, mà là **trộn đan xen chúng thành MỘT lớp phủ bề mặt 3D đa tầng (`NG_Composite_Surface_Mix`)**: **Tầng nền (60–70% cỏ/rêu/đá chính) + Tầng đan xen cụm theo Noise/Slope (20–30% hoa/dương xỉ/bụi trung) + Tầng chuyển tiếp vi mô (10–15% lá rụng/cánh hoa/đá dăm quanh chân vật thể)**.
  - Với công trình/Hero không có model đơn lẻ khớp 100%, bắt buộc **tổ hợp 2–5 model/module sẵn có** (thân đá + tượng + cột + mái ngói + rễ cây) và hòa khớp khe nối bằng `Geometry Proximity` (`mask_seam`) + đa lớp texture PBR + `COL_VFX_Organic`.
- **Không chỉ xoay cứng theo trục X/Y/Z (`scripts/blender_model_articulation.py`):** Với thân cây/cành, rễ, dây leo, cờ, cầu, tường cong, tượng/thú cần tạo dáng đa góc, bắt buộc dùng **thêm khớp xương chuỗi (`Armature` nhiều đốt + smooth weights)**, **lồng uốn mềm (`Lattice` FFD)**, **uốn theo đường cong (`Curve`)** hoặc **biến hình vi mô (`World Displace`)** thay vì chỉ xoay cứng cả khối quanh X/Y/Z.
- **Độ sai lệch tự nhiên (`Organic Variance`):** Mọi yếu tố bối cảnh (đá, bậc thang, cột cổ, thực vật) phải có **cao–thấp, chôn chân địa hình (`ray_cast`), nghiêng đa hướng và nhịp cụm Big–Med–Small** (`apply_organic_variance`) để tạo chiều sâu thay vì sắp đều tăm tắp.

### Bước 4 (Ưu tiên #4 — PHƯƠNG ÁN CUỐI CÙNG, TRÁNH DÙNG TỐI ĐA): Tự nặn / build 3D
- **Giảm thiểu tối đa, tránh tự nặn nhất có thể.** Chỉ được phép chuyển sang tự nặn (sculpt / box-model / procedural) khi **TẤT CẢ 3 bước trên** (1. Tái sử dụng `Model\` → 2. Tìm & tải nguồn ngoài → 3. Kitbash ghép nhiều model) đều **không thực hiện được nữa**.
- Khi bất đắc dĩ phải tự nặn, phải đầu tư cực kỹ vào **tạo hình & chi tiết sắc nét** (silhouette chuẩn ảnh gốc, tỷ lệ thật, độ dày/bevel, cấu trúc khối phụ rõ ràng — cấm khối thô sơ) và **bắt buộc gán đa tầng chất liệu/texture PBR (Rule #5)** để không bị nhìn tù/đơn điệu.

### Bước 5: Cổng duyệt #1 bắt buộc (Model Gate) — KHÔNG được chạy liên tục khi chưa duyệt
- Sau khi:
  - chọn & tái sử dụng model từ `Model\_Asset_Catalog\`, **hoặc**
  - tải được model từ browser / ghép kitbash nhiều model thành tổ hợp hoàn chỉnh, **hoặc**
  - nâng cấp xong đa lớp PBR cho model, **hoặc**
  - bất đắc dĩ tự nặn xong model mới trong Blender,
  **BẮT BUỘC DỪNG LẠI**, chụp screenshot / render preview rõ dáng & chất liệu (đối chiếu với ảnh tham chiếu) và **chờ người dùng review & xác nhận OK** *(trừ khi người dùng ủy quyền tự động duyệt rõ ràng trong phiên đó)*.
- **Chỉ khi người dùng đồng ý ("OK" / "duyệt" / "tiếp tục") mới được làm các bước tiếp theo.**

---

## Rule #2 — Định dạng đầu ra mặc định: Tỉ lệ điện ảnh Cine (`2.39:1`)
- **Mặc định cho mọi scene & render đầu ra:** Luôn cấu hình khung hình **điện ảnh ngang (CinemaScope / Cine `2.39:1`)**, ví dụ:
  - Preview / duyệt nhanh: `1434 × 600` (`2.39:1`)
  - Render chất lượng cao: **`1920 × 804`** (`2.39:1`)
  - Render 4K xuất bản cuối: **`3840 × 1608`** (`2.39:1`)
- Dùng `sensor_fit = 'HORIZONTAL'`, `sensor_width = 36.0` (full-frame ngang) để bố cục 3 phần (Trái / Giữa / Phải) rộng thoáng điện ảnh.
- **Không render khổ dọc** trừ khi người dùng yêu cầu rõ bằng lời trong từng phiên cụ thể.

---

## Rule #3 — Thư viện Preview Thống Nhất (`Model\_Asset_Catalog\`) & Tự Động Cập Nhật
- **Một nơi tra cứu ảnh duy nhất:** Toàn bộ ảnh nhận diện model, metadata kỹ thuật (`W×D×H`, số poly, material, cảnh báo thiếu texture) và giao diện tra cứu offline được gom tập trung tại **`C:\Users\CThanhDev\Documents\03-Creative\Blender\Model\_Asset_Catalog\`** (`index.html`, `catalog.json`, `previews\`). Không rải rác ảnh preview tự do trong các thư mục con của `Model\`.
- **Bắt buộc xem ảnh trước khi chọn:** Trước mọi lần chọn asset cho scene hoặc góc máy cụ thể, agent **PHẢI** mở ảnh preview trong `Model\_Asset_Catalog\` bằng `read_file` để kiểm tra hình dáng, chi tiết, mặt trước/sau và chất lượng thực tế — **cấm chọn model chỉ dựa trên tên file**.
- **Mặc định tự động render khi thêm model mới:** Bất cứ khi nào có model/pack/bộ vật liệu mới được thêm vào `Model\` (tải từ web, do người dùng thả vào, tự nặn, hoặc vừa nâng cấp PBR):
  1. Render ảnh preview chuẩn (model lẻ: **`1024×512`** 2 góc Trước 3/4 + Sau/Bên hoặc `1536×512` 3 góc; scene: **`1434×600`** `2.39:1`; vật liệu PBR rời: shader ball **`512×512`**; decal/mặt đất phẳng: góc chéo **`65°`**).
  2. Lưu vào đúng nhóm dưới `Model\_Asset_Catalog\previews\<nhóm>\`.
  3. Cập nhật `catalog.json` (đường dẫn gốc, kích thước mét, poly count, vật liệu, cờ `MISSING_TEX` nếu có) và tái tạo `index.html`.
  4. Dùng quy trình chi tiết trong skill `.agents\skills\asset-catalog\SKILL.md`.

---

## Rule #4 — Không Kết Thúc Chiều Sâu Bằng Tấm Chắn Phẳng Hoặc Nền Trắng Rỗng (No Dead-End / White-Void Backdrops)
- **Cấm tấm chắn cắt cụt chiều sâu & cấm hậu cảnh kết thúc bằng mảng trắng rỗng (`#FFFFFF` / `Mist = 1.000`):** Khi góc máy có trục nhìn sâu (hành lang, hai góc bên cột/cầu thang, ô cửa sổ, cổng vòm, đường chân trời mặt nước), **TUYỆT ĐỐI KHÔNG** kết thúc đột ngột bằng bức tường phẳng, tấm phát sáng trống, hay **khoảng trắng rỗng cắt ngang đường chân trời / khe sau lưng Hero** (lỗi kinh điển khi mặt nước/sàn dừng đột ngột trước nền trời trắng `1.000` mà thiếu dãy núi/địa hình/kiến trúc viễn cảnh!).
- **Bắt buộc tiếp nối không gian tự nhiên đến tận chân trời:** Phải tạo chiều sâu bằng một hoặc kết hợp các cách sau:
  1. **Lặp kiến trúc (Architectural Repetition):** Kéo dài dãy cột, vòm cửa, kệ sách, khung gỗ hoặc lan can sâu vào vùng bóng tối/sương mù.
  2. **Không gian nối tiếp (Connected Depth):** Dựng phòng/hành lang tầng trên phía sau cửa hoặc đỉnh cầu thang thay vì dán tấm sáng phẳng.
  3. **Cảnh quan & Đường chân trời nhiều tầng (Layered Exterior & Horizon Silhouette):** Đặt **2–3 lớp silhouette cực mờ ở xa** (dãy đồi thấp, núi sương, cầu cạn đổ nát hoặc cụm cao ốc hoang phế chỉ còn bóng xám nhạt **`Mist ~0.80–0.95`**) phủ kín **suốt dải đường chân trời** phía sau khe hở & mặt nước — **tuyệt đối không để đường nước/sàn rơi thẳng vào khoảng trắng `1.000`** (tránh hiệu ứng "sa bàn/diorama trôi nổi"); sắc `1.000` chỉ được phép xuất hiện ở vùng trời mở phía trên đỉnh núi/kiến trúc xa (và phải có mây/gradient dịu trong RAW/COMP, không trắng bệt mất chi tiết).
- **Ánh sáng qua cửa sổ / giếng trời:** Ưu tiên **sương/khói không khí không đồng nhất (procedural noise/mist cục bộ) + hạt bụi + tia nắng xiên chéo xuống nền (god-rays)** thay vì lớp sương dày đồng nhất làm mờ đục và mất tương phản chiều sâu giữa các vật thể.
- **Ngoại lệ Isometric / Diorama cô lập:** Với dự án dạng sa bàn/isometric đặt trong không gian studio trống (không phải ngoại cảnh đường chân trời, ví dụ `18_YinYang_Demon_Arena_Diorama`), mảng nền trắng `1.000` bao quanh khối diorama trên `02_mist.png` là hợp lệ.

---

## Rule #5 — Phá Cảm Giác Lắp Ghép & Bắt Buộc Đa Tầng Chất Liệu (Multi-Material / Multi-Texture Layering)
- **CẤM dùng 1 chất liệu/texture đơn điệu hoặc kéo giãn 1 UV duy nhất (`scripts/blender_multi_uv_shader.py`):**
  - Mọi vật thể quan trọng, công trình kiến trúc và địa hình **không được chỉ kéo giãn 1 UV map đơn lẻ hay phủ 1 texture phẳng đều** (luôn `Apply Scale (1,1,1)` bằng Data API trước khi gán shader/modifier).
  - Bắt buộc kết hợp **Multi-UV (Dual-Space: `UVMap` gốc giữ chi tiết bake/hoa văn + `World-Space BOX` Triplanar hoặc `UV_Detail` chống giãn 0%)** VÀ **pha trộn 3–4 tầng texture PBR (`NG_MultiUV_Layered_Master`)** qua các lớp mask vật lý:
    1. **`Named Attribute` (`mask_seam` / `mask_moss` / `mask_dirt`) & `Ambient Occlusion`:** Đổ bụi bẩn, rêu mốc, muội khói ngay tại khe nối giữa 2 model (`Geometry Proximity`) và khe hở tiếp xúc.
    2. **`Geometry → Pointiness` & Độ dốc `Normal.Z` / Chiều cao `World Z`:** Tạo mài mòn cạnh, phủ rêu/cỏ theo độ dốc kết hợp Noise phá biên thẳng, và bùn/ẩm bóng ở `Low Zone` (chân tường / mép nước).
    3. **Macro + Micro Noise & `Object Info → Random`:** Biến thiên sắc độ, độ cũ, chống lặp tile khi nhìn xa mà vẫn sắc nét khi nhìn gần.
    4. **Đa tầng Bump/Normal + Roughness biến thiên:** Map dữ liệu (`Roughness`/`Normal`/`AO`) bắt buộc `Non-Color`, trộn nhiều Normal Map bằng **Vector Normalize sau `ShaderNodeNormalMap`** (cấm trộn thô 2 ảnh normal khác hệ UV).
- **Tự nặn lớp hữu cơ kết nối (`COL_VFX_Organic`) & Tiếp xúc mặt nước (Waterline Contact):**
  - Không dừng lại ở việc ghép khối thẳng và đặt asset sẵn; luôn bổ sung các chi tiết cầu nối hữu cơ có **liên kết sinh học thật**: dây leo/rễ cây trên cao **bắt buộc có thân gỗ/rễ chính bám dọc vết nứt kết cấu từ dưới lên** (cấm dán cụm lá rời rạc kiểu floating scatter); đá vụn/xà bần đổ nát trên từng tầng sàn; dây cáp treo phải có độ chùng bất đối xứng + ngàm/móc sắt gỉ ở 2 đầu neo + 1–2 sợi mảnh đứt bay gió.
  - **Chống "Waterline Contact sạch bong" (dấu hiệu số 1 làm lộ ảnh 3D):** Mọi vật thể cắm xuống nước (tượng, cột, monolith, bậc thang, nhân vật) **bắt buộc** có: (1) **wetness gradient** thấm ngược (sẫm màu + giảm Roughness dọc mép nước), (2) rêu mốc bám vạch nước, (3) **gợn sóng nhỏ quanh chân** (và bậc thang/đá chìm mờ dưới làn nước khúc xạ), (4) nhân vật đứng trên nước phải có **tảng bê tông vỡ/bậc đá chìm nửa nước + 1–2 vòng gợn sóng mảnh** dưới chân (không đứng trần trên mặt gương như "đi trên nước").
  - **Mặt nước tự nhiên:** Không phẳng tuyệt đối 100% như gương kính — pha 2 tầng micro-bump (sóng gió lớn + rung phản chiếu nhỏ làm gãy nhẹ bóng đổ ngang) và rải vài mảnh lá rụng/cành khô/váng rêu sát mép đá.
- **Chủ động vẽ texture phẳng orthographic (theo Rule #7):** Với bề mặt có họa tiết hoặc đồ họa đặc thù (trang sách mở có chữ & minh họa, biển hiệu, giấy tờ, hoa văn cổ), sinh ảnh **phẳng orthographic đều sáng** (không bóng gắt, không viền nền) rồi map UV phẳng chuẩn kèm bump/roughness thay vì để màu trơn.
- **Hiệu ứng khí quyển & tia sáng có lớp (`COL_Volumetrics` + Compositor):** Giữ `Volume Scatter` nền toàn phòng cực thấp (có vùng đệm trong suốt 2–3 m sát camera để foreground luôn sắc nét), dựng **khối tia sáng cục bộ (`VOL_*Beam`, `visible_shadow = False`)** với falloff xuyên tâm mượt + noise dải dọc (`Anisotropy ~0.80–0.85`), kết hợp vật bay dọc luồng sáng (bụi nắng, trang giấy, lông chim, cánh hoa) và `Glare (Fog Glow)` dịu trong Compositor.

---

## Rule #6 — Quy Trình 4-Pass Chiều Sâu Tối Đa (`CLAY → MIST → RAW → COMP`) & Cổng Duyệt #2 (`CLAY + MIST Gate`)

Áp dụng cho **mọi scene dựng mới hoặc nâng cấp chiều sâu/bố cục** (xem hướng dẫn kỹ thuật chi tiết tại [reference-4pass.md](reference-4pass.md) và skill `.agents\skills\blender-clay-mist\SKILL.md`):

### 1. Tập trung ở mức CAO NHẤT vào 2 bước CLAY & MIST (Trước khi sang RAW & COMP)
- **Bước 1 — CLAY (Tổ Hợp Kiến Trúc, Xếp Chồng Đa Lớp, Liền Mạch Kitbash & Mật Độ Chi Tiết):**
  - **Bước 4A — Compound Architecture Kitbashing & Multi-Layer Depth Orchestration (Cấm "Single-Asset Placement"):** Khi đã có đủ model từ Pha 2, **KHÔNG chỉ đặt model đơn lẻ rồi sắp chỗ** (dễ đơn điệu, mỏng khối). Bắt buộc **kết hợp 2–5 model/module lại với nhau** để tạo ra công trình/kiến trúc mới độc bản có nhịp điệu & độ dày khối, đồng thời **xếp chồng nhiều sub-layer so le trái–phải, cao–thấp (framing-within-framing)** và chừa khe không gian vật lý rõ giữa các tầng để tối đa hóa chiều sâu.
  - Toàn bộ scene phải đọc thuyết phục **100% ở trạng thái trắng xám không màu/texture**: đủ 3 tầng chi tiết **Macro (địa hình/khối lớn) → Meso (công trình tổ hợp/bậc thang/thân cây) → Micro & Scale Cues (bụi cây, đá vụn, thuyền, chim bay, bậc thang, đèn lồng)**, tiếp đất `0.0mm`, dẫn mắt rõ tới Hero.
  - **Cấm cắt rời chi/vai khi Kitbash tượng/Hero & Cấm vá chắp:** Khi ghép nhiều scan thật (Rule #1), giữ nguyên cấu trúc chi/tay áo liền khối của scan gốc (nghiêng cả khối gốc hoặc uốn mềm bằng Armature/Lattice — cấm cắt rời bằng bounding-box rồi vá bằng thẻ/khối cầu hở). **Bắt buộc chụp kiểm chứng 3 góc cận cảnh Hero (Chính diện + Nghiêng trái 3/4 + Nghiêng phải 3/4)** trước Cổng duyệt #2 — **tuyệt đối không đẩy lỗi hở lưới/mất mảng sang Pha 5 để che bằng rêu hay dây leo**.
  - Render `01_clay.png` bằng shader trung tính kèm **Ambient Occlusion (AO)** nổi khe khối, **bắt buộc bảo toàn Alpha lá cây/cỏ/chim** (cấm dùng `Material Override` thô biến tán cây thành khối hộp vuông), đồng thời **ghi đè sạch mọi nhánh màu phụ (`Subsurface` / `Translucent`) sang xám trung tính** để tán cây không bị loang màu nâu/xanh trên CLAY, và đọc rõ mặt nước/kính.
- **Bước 2 — MIST (Kiến trúc Chiều sâu 4–5 Bậc & Chống Nền Trắng Rỗng):**
  - Bật `Mist Pass` (`use_pass_mist = True`, `camera.show_mist = True`, khóa `clip_start/clip_end` gọn sát scene, Cycles **`transparent_max_bounces >= 32`** để giữ sắc nét tuyệt đối tán lá dày & chim bay). Với ngoại cảnh sâu (`> 200 m`), ưu tiên kiểm chứng **`INVERSE_QUADRATIC`** bên cạnh `QUADRATIC` (vì `QUADRATIC` gốc dễ nén FG–Hero về tối bệt `0.00–0.07`).
  - Ảnh `02_mist.png` bắt buộc phân tách rõ **tối thiểu 4–5 bậc xám tách sạch độ trong (clarity) cho Hero**: **`FG 0.00–0.15`** (đen tuyền) → **`Near-MG / Hero-MG (Nhân vật & Tượng chính) 0.20–0.38`** → **`MG-Back (Vòm/Kiến trúc ngay sau Hero) 0.50–0.70`** (tách rõ khỏi Hero để sương Compositor **không phủ mờ Hero y hệt hậu cảnh**!) → **`Far-BG Horizon 0.80–0.95`** (2–3 lớp đồi thấp/cầu cạn/skyline phủ kín đường chân trời, **cấm mảng trắng rỗng `1.000`** cắt cụt sau lưng Hero hay mép nước theo Rule #4!).
  - **Kiểm định định lượng bắt buộc trước Cổng duyệt #2:** (1) Chạy flood-fill trên `02_mist.png` xác nhận **`0` pixel lọt trời (`> 0.60`)** bên trong silhouette Hero; (2) Đo giá trị trung vị từng tầng & histogram 10 dải; nếu dính lớp hoặc hở nền trắng `1.000` sau chân trời → **phải sửa hình học 3D thực tế** chứ không chỉ kéo Color Ramp chữa cháy.
- **CỔNG DUYỆT #2 (`CLAY + MIST Gate` — BẮT BUỘC DỪNG):**
  - Sau khi tự kiểm định đạt chuẩn cả CLAY (kèm cận cảnh Hero) lẫn MIST (`0` lỗi hở khối, `0` nền trắng rỗng vi phạm Rule #4), **bắt buộc dừng lại**, gửi song song **`01_clay.png` và `02_mist.png`** cho người dùng review hình khối, chi tiết và độ sâu từng lớp.
  - **Chỉ khi người dùng xác nhận OK** mới được chuyển sang bước **RAW** (vật liệu PBR + ánh sáng) và **COMP** (hậu kỳ).

### 2. Bước 3 (RAW) & Bước 4 (`COMP_04_ATMOSPHERIC_MASTER` — 100% Blender 3D + Compositor Phi Phá Hủy)
- **Bước 3 — RAW (`03_raw.png`):** Khôi phục toàn bộ PBR đã duyệt + dựng ánh sáng thống nhất **`Memory/reference-lighting.md v3.0`** (`apply_unified_backlit_lighting` + `configure_cycles_max_quality`: World xanh-ngọc sâu, Split `Key SPOT` vs `Back Haze + GOBO`, `LGT_Bounce_Cool` `0.273%` Key, `VOL_Atmosphere_Box` unbiased), tự đứng vững 85–90% ngay từ render thô. Bật đủ Render Passes (`Combined`, `Mist`, `AO`, `Emit`).
- **Bước 4 — COMP (`04_comp.png` — `COMP_04_ATMOSPHERIC_MASTER`, 100% Blender 3D Non-destructive):**
  - **View Layer dữ liệu sạch (`VL_CleanPasses`):** Tạo View Layer phụ `VL_CleanPasses` (`32–64 spp`, loại trừ `COL_Volumetrics`, `COL_FogCards`, `Assets_Source`) cấp `Mist` + `AO` + **Sky Mask độc lập** (không dùng Mist đơn thuần làm Sky Mask — dùng `Alpha` invert khi bật `film_transparent` hoặc `Environment` pass kèm `SKY_MASK_FEATHER`) triệt tiêu 100% speckles đốm đen.
  - **Atmospheric Elements (`COL_FogCards`):** Đặt **Fog Cards / VDB cloud wisps** (`visible_shadow = False`, density thấp, không lộ mặt phẳng) vào đúng **2–4 khe tách tầng** nhìn thấy trên `02_mist.png` (Gap 01 FG, Gap 02 Hero/MG, Gap 03 BG layers, Gap 04 Far atmo).
  - **Kiến trúc 6 Module Compositor Blender 5.3 (`scene.compositing_node_group`):** Đóng gói qua `scripts/blender_4pass_helpers.py` (`setup_comp_04_master(scene)` mặc định **`preset="cinematic_backlit"`**) thành 6 Node Group (`GRP_01_MIST_GRADING` → `GRP_06_VIGNETTE_OUTPUT`) với **19 tham số điều khiển thật tập trung** (gồm 7 công tắc `ENABLE_MIST / ENABLE_AO / ENABLE_GLOW / ENABLE_STREAKS / ENABLE_DIR_BLUR / ENABLE_FLARE / ENABLE_VIGNETTE`, cấm socket giả): **tắt `ENABLE_MIST = 0` (`MIST_STRENGTH = 0.0`) và `ENABLE_AO = 0` khi scene có 3D `VOL_Atmosphere_Box`** *(tránh double fog rửa trôi bóng tối!)*; `GRP_04` chạy `Streaks` (`Streaks Angle=-0.35`) → `Fog Glow` (`Quality='High'`) → `Sun-Wash Blur` → `SCREEN` bokeh lens flare mờ (TRƯỚC Color Filter); `GRP_05` Color Filter `Bright/Contrast + Lift/Gamma/Gain` sạch; **`ENABLE_VIGNETTE = 0` mặc định** (ưu tiên lá tối `DoF f/1.6` / 3D shadow blocker) — **KHÔNG film grain, KHÔNG LUT vintage, KHÔNG chromatic aberration**. Bảo toàn **100% khả năng quay video 3D**.

### 3. Đầu ra bắt buộc cuối mỗi dự án (4 Pass + Breakdown 2×2 + Dọn File)
- Khi chốt bản Final, bắt buộc lưu đủ **5 file** vào `01_Projects\<tên_dự_án>\renders\`:
  1. `01_clay.png`
  2. `02_mist.png`
  3. `03_raw.png`
  4. `04_comp.png` *(bản Final chính thức)*
  5. `00_breakdown_4pass.png` *(ảnh ghép lưới 2×2 gắn nhãn `CLAY | MIST | RAW | COMP`)*
- *(Tùy chọn khi làm dự án production cần re-grade)*: Xuất thêm `renders/passes/` (`clean_mist.exr`, `clean_ao.exr`, `sky_mask.exr` dạng EXR float) + `04_comp_validation.txt`.
- **Chốt hậu bàn giao (Cuối Pha 7):** Dọn sạch file `.blend` chính (`purge_orphans`, lưu `relative paths`, giữ nguyên `VL_CleanPasses` + `COMP_04_ATMOSPHERIC_MASTER`) và ghi ngắn gọn bài học kỹ thuật mới vào `Memory/style-lessons.md` nếu có.

---

## Rule #7 — Chiến Lược Tạo Ảnh Tham Chiếu & Texture PBR Fallback Qua Antigravity Browser → Gemini Web (Giới Hạn Quota Ngày ≤ 50%)

Áp dụng mỗi khi cần sinh ảnh tham chiếu góc nhìn bổ sung, texture PBR phẳng orthographic, decal, cờ phướn hoặc Fog Card alpha:

1. **Thử `image-generator` (Nano Banana) trước** nếu server khả dụng.
2. **Fallback bắt buộc khi `image-generator` quá tải (`HTTP 503` / `UNAVAILABLE` / lỗi capacity):**
   - Mở **Antigravity Browser** (delegate cho subagent `browser`) → truy cập **Gemini Web** (`https://gemini.google.com`).
   - Chọn chế độ **tạo ảnh ở chất lượng ổn / cao nhất** để sinh đúng texture phẳng orthographic hoặc ảnh tham chiếu góc độ cần thiết, sau đó tải về lưu vào `textures\` của dự án hoặc `Model\`.
   - *(Nếu Gemini Web yêu cầu đăng nhập hoặc gặp CAPTCHA thì dừng báo người dùng thao tác trực tiếp.)*
3. **Giới hạn an toàn hạn mức trong ngày (Daily Quota Guardrail — Bảo toàn ≥ 50% cho người dùng):**
   - Phải ước lượng / theo dõi số lượt tạo ảnh trong ngày trên Gemini Web.
   - **TUYỆT ĐỐI DỪNG tạo thêm ảnh ngay khi hạn mức tạo ảnh trong ngày chỉ còn ≤ 50% (một nửa)** (ví dụ đã dùng hết khoảng một nửa hạn mức ngày hoặc giao diện báo gần chạm giới hạn) để dành tối thiểu 50% hạn mức còn lại cho người dùng sử dụng trực tiếp.
   - Khi đã chạm ngưỡng 50%, chuyển sang ưu tiên **kết hợp đa tầng texture PBR thực sẵn có trong `Model\` (`Poly Haven` / `Materials_Textures`)** để hoàn thiện chất liệu.

---

## Rule #8 — Đồng Bộ & Đóng Gói Skill Lên GitHub (`cthanhdev/blender-cinematic-4pass-skills`)

Mọi thay đổi liên quan đến **`Memory/`**, **`.agents/skills/`** hoặc **`AGENTS.md`** tại workspace này phải được đồng bộ lên repo GitHub công khai **`https://github.com/cthanhdev/blender-cinematic-4pass-skills`** (checkout tách riêng tại `C:\Users\CThanhDev\Documents\03-Creative\blender-cinematic-4pass-skills`):

1. **Tạo nhánh feature rõ nghĩa** cho mỗi đợt thay đổi (vd: `docs/update-rule-6`, `feat/clay-mist-skill`, `chore/lighting-lessons`).
2. **Đồng bộ file thay đổi** từ `03-Creative\Blender\` sang repo `blender-cinematic-4pass-skills\`, **KHÔNG** đưa dữ liệu nặng (`01_Projects/`, `Model/`, `_Preserved_Media/`, `02_Workflows_AI/`).
3. **Cập nhật bắt buộc tài liệu thay đổi:** Luôn ghi rõ vào **`CHANGELOG.md`** (và `README.md` nếu đổi cấu trúc/rule chính) những gì đã thêm/sửa/xóa và lý do.
4. **Commit theo Conventional Commits** (`feat:`, `docs:`, `fix:`, `chore:`) với mô tả súc tích, rõ ràng.
5. **Tạo Pull Request (PR)** theo mẫu `.github/pull_request_template.md`, nêu đầy đủ **Tóm tắt thay đổi**, **Danh sách file ảnh hưởng** (`Memory` / `Skill` / `Rule`) và **Tác động / Lý do**, để người dùng xem lại lịch sử PR biết chính xác đã merge những gì.
6. **Merge PR bằng `Squash & merge`** (`gh pr merge <số> --squash --delete-branch`) và gửi lại link PR cho người dùng.

---

## Rule #9 — Pha 0: Chuẩn Hóa / Mix Ảnh Tham Chiếu (`Reference Gate`) & Gu Ánh Sáng Mặc Định (High-Contrast Soft Luminous)

### 1. Chuẩn hóa & Mix ảnh tham chiếu trước khi phân tích (Pha 0 — Bắt buộc)
Mỗi khi người dùng gửi ảnh tham chiếu để dựng scene 3D:
- **Trường hợp gửi 1 ảnh tham chiếu:**
  - Tự động **chuẩn hóa (optimize/re-frame)** ảnh đó thành **Master Reference** đáp ứng đủ 6 tiêu chuẩn đầu vào cho workflow 4-Pass:
    1. Tỉ lệ rộng điện ảnh **Cine `2.39:1`** (mở rộng tự nhiên hai bên nếu ảnh gốc vuông/dọc, khóa đường chân trời & góc máy rõ).
    2. Tách rõ **4–5 tầng chiều sâu (`FG → Near-MG → Hero-MG → Far-MG → Far-BG Horizon`)**, loại bỏ tường cụt / nền trắng rỗng `#FFFFFF` (Rule #4).
    3. Rõ silhouette Hero, điểm tiếp đất/mặt nước (**Grounding / Waterline**) và **Scale Cues** (bậc thang, người, thuyền, cửa, chim bay…).
    4. Đủ mật độ 3 tầng hình khối **Macro / Meso / Micro** và phân tách rõ đa chất liệu (Rule #5).
    5. Rõ hướng ánh sáng chính, relight/rim tách khối, độ trong suốt & bảng màu tỷ lệ `70–80% : ≤25%`.
    6. Loại bỏ lỗi cấu trúc/artifact/filter đục mờ.
- **Trường hợp gửi nhiều ảnh tham chiếu:**
  - Tự động **mix / tổng hợp** các ảnh (bố cục, kiến trúc/Hero, chất liệu, không khí) thành **1 ảnh Master Reference thống nhất, hợp lý về không gian & tỷ lệ** (không chắp vá phi logic).
  - Định hướng thẩm mỹ khi mix: **trong trẻo, mềm mại, tương phản chiều sâu rõ ràng**, thiên về phong cách **Japanese style / Chinese style / Eastern luminous aesthetic** (hoặc linh hoạt theo chủ đề ảnh gửi kèm nhưng luôn giữ độ trong và sự tinh tế).
- **Công cụ sinh ảnh:** Dùng `image-generator` (Nano Banana); nếu `HTTP 503` quá tải → **Fallback Antigravity Browser → Gemini Web** theo **Rule #7** (dừng khi hạn mức ngày còn ≤ 50%).
- **CỔNG DUYỆT #0 (`Reference Gate` — BẮT BUỘC DỪNG):**
  - Ngay sau khi chuẩn hóa hoặc mix xong ảnh Master Reference, **BẮT BUỘC DỪNG LẠI**, gửi ảnh đó cho người dùng xem và xác nhận đã ổn chưa.
  - **Chỉ khi người dùng xác nhận OK** mới bước sang **Pha 1 (Reference Analysis)** và các pha dựng Blender tiếp theo *(trừ khi người dùng bỏ qua rõ ràng trong phiên đó)*.

### 2. Gu Ánh Sáng Mặc Định: High-Contrast Soft Luminous & Crystal Clarity (KHÔNG kiểu ảnh phim)
Trừ khi người dùng yêu cầu riêng mood khác, mọi ảnh Master Reference và khâu Lookdev (**RAW + COMP**) đều bám theo chữ ký ánh sáng sau:
- **Tương phản cao giữa các vật thể để tạo chiều sâu (High Inter-Object Depth Contrast):** Tách bật rõ sáng–tối giữa từng lớp `FG / MG / Hero / BG` và giữa từng khối vật thể với nhau, tạo cảm giác không gian sâu hút.
- **Ánh sáng mềm mại, không gắt (Soft & Gentle Transitions):** Chuyển sắc sáng–tối mượt mà, không gắt cháy cứng, không bệt đen (crushed blacks).
- **Trong trẻo, độ trong suốt & phản chiếu rõ ràng (Crystal Clarity, Translucency & Clean Specular):** Ưu tiên độ xuyên sáng (`Subsurface` / `Translucent` cho tán lá, cánh hoa, nước, mây), mặt nước & bề mặt bóng có phản xạ trong veo rõ nét, sương khí quyển trong nhẹ chứ không đục mờ.
- **Relight / Rim Light tách khối tinh tế:** Chủ động dùng rim light, back-scatter và bounce light mềm để vẽ viền sáng rõ ràng, tách sạch chủ thể và các lớp kiến trúc khỏi nền.
- **KHÔNG đi theo kiểu ảnh phim (No Film-Look):** Tránh hạt film grain nhiễu, tránh ám màu vintage đục/bẩn, tránh vignette tối 4 góc bằng hậu kỳ. Chuẩn ánh sáng mặc định thống nhất toàn hệ thống là **`Cinematic Backlit Dappled-Sun + Optical FX` (`Memory/reference-lighting.md v3.0`)**: bóng râm xanh-ngọc lục bảo sâu sạch, Key ấm-ngà tập trung Hero (`SPOT 38°`, không gobo), Back Haze god-rays (`GOBO` riêng), lá tối tiền cảnh `DoF f/1.6`, và `COMP_04 preset="cinematic_backlit"` (`Streaks`, `Fog Glow`, `Sun-Wash Blur`, `SCREEN` bokeh flare mờ, **`ENABLE_MIST=0` khi có 3D volume box**, **`ENABLE_VIGNETTE=0`**).

---

## Rule #10 — Tận Dụng Bộ Extension Miễn Phí & Thư Viện Python `scripts/` Chuẩn Blender 5.3.1 Theo Đúng Pha

Workspace có sẵn **11 extension Blender 5.3.1** và **4 module Python chuẩn (`scripts/`)** chạy 100% Data API (không phụ thuộc thao tác chuột UI qua MCP). Khi chạy qua MCP headless, **ưu tiên gọi trực tiếp 4 module `scripts/`** kết hợp extension phù hợp theo đúng pha *(vẫn tuân thủ Rule #1 ưu tiên model scan thật từ `Model\_Asset_Catalog\` / Fab / Poly Haven trước)*:

| Pha / Skill kích hoạt | Module `scripts/` (Ưu tiên qua MCP) & Extension | Khi nào bắt buộc tận dụng |
| :--- | :--- | :--- |
| **Pha 3 — CLAY Blockout** (`blender-cinematography` + `blender-clay-mist`) | **`scripts/blender_model_mixer.py`** (`apply_scale_all_visible`, `ground_object_raycast`, `apply_organic_variance`) + `A.N.T.Landscape`, `Archimesh`, `Extra Mesh Objects` | Dựng địa hình & dãy núi Horizon Bậc 4–5; tiếp đất chuẩn `0.0mm` bằng `ray_cast`; áp dụng độ sai lệch cao–thấp–nghiêng cho đá/bối cảnh; `Apply Scale (1,1,1)` sạch. |
| **Pha 4 — Model Mixing, Articulation, CLAY & MIST** (`blender-clay-mist` + `scene-director`) | **`scripts/blender_model_mixer.py`** (`mix_models_as_surface_layer`, `add_proximity_seam_mask`), **`scripts/blender_model_articulation.py`** (`add_joint_chain_rig`, `add_lattice_deform`, `deform_along_curve`, `add_rock_shape_variation`), **`scripts/blender_4pass_helpers.py`** + `Bagapie`, `Sapling Tree Gen` | Trộn nhiều model `.blend`/`.glb` (hoa + cỏ + lá rụng + đá vụn) thành **1 lớp phủ bề mặt 3D**; gắn khớp xương/Lattice/Curve để bẻ model đa góc thay vì chỉ xoay X/Y/Z; ghi `mask_seam` tại khe nối; xuất CLAY (bảo toàn Alpha) & MIST 4–5 bậc. |
| **Pha 5 — RAW Lighting, Multi-UV PBR & COMP** (`blender-lookdev` + `blender-clay-mist`) | **`scripts/blender_multi_uv_shader.py`** (`NG_MultiUV_Layered_Master`, `ensure_secondary_uv_channel`, `create_foliage_translucent_material`), **`scripts/blender_4pass_helpers.py`** (`setup_comp_04_master`, `compose_breakdown_2x2`) + `Sun Position`, `Node Wrangler` | Dựng Multi-UV (`UVMap` + `World BOX` 0% giãn) & 4 lớp texture PBR đọc `mask_seam`; giữ nguyên ánh sáng chuẩn `Memory/reference-lighting.md` (đồng bộ `Sun Position`); dựng `VL_CleanPasses` + `COMP_04_ATMOSPHERIC_MASTER` chuẩn API Blender 5.3.1 và ghép `00_breakdown_4pass.png`. |

---

## Nguyên tắc chung bổ sung & Chế độ chạy (Standard vs Fast-Track)
- Luôn **lập plan ngắn gọn trước khi dựng scene** từ ảnh tham chiếu.
- Khi scene cần chỉnh sửa lớn hoặc xuất ảnh final, luôn **render/chụp màn hình kiểm tra trực quan** trước khi kết luận hoàn thành.
- **3 Chế độ vận hành Cổng duyệt linh hoạt:**
  - **Chuẩn (Mặc định cho dự án mới):** Dừng đủ 3 Cổng duyệt (**#0 `Reference Gate` → #1 `Model Gate` → #2 `CLAY + MIST Gate`**).
  - **Sửa nhẹ / Nâng cấp `.blend` cũ (Fast-Track):** Nếu người dùng chỉ yêu cầu chỉnh ánh sáng, camera hoặc vật liệu trên scene đã có, được phép đi thẳng vào Pha 1 (chụp baseline) → pha cần chỉnh, bỏ qua Pha 0 & Pha 2 nếu không cần thêm model mới.
  - **Chạy tự động / Rảnh tay:** Chỉ được tự duyệt qua Cổng #0, #1 hoặc #2 khi người dùng ủy quyền rõ ràng trong phiên đó (ví dụ: *"bỏ qua Cổng #0"*, *"tự duyệt Cổng #1, chỉ dừng ở CLAY+MIST"*).
