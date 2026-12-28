---
name: asset-catalog
description: >-
  Tra cứu trực quan bằng ảnh và tự động render cập nhật thư viện preview thống nhất
  tại `Model\_Asset_Catalog\`. Sử dụng skill này bất cứ khi nào cần chọn model/vật liệu
  3D tối ưu cho một góc máy hoặc ảnh tham chiếu từ `Model\`, hoặc bất cứ khi nào
  thêm/tải/tự nặn/nâng cấp PBR cho một model mới cần render preview cất vào catalog.
---

# Asset Catalog — Tra Cứu Bằng Ảnh & Tự Động Cập Nhật

Thư mục thống nhất duy nhất: **`C:\Users\CThanhDev\Documents\03-Creative\Blender\Model\_Asset_Catalog\`**

Cấu trúc chuẩn:
- `index.html` — giao diện tra cứu offline (tìm kiếm song ngữ Việt/Anh, lọc nhóm/vai trò/format/cảnh báo lỗi, zoom ảnh, copy path)
- `catalog.json` — metadata từng asset (path gốc, nhóm, tag song ngữ Việt–Anh, gợi ý vai trò `Hero/Midground/Background/Decal/Material`, kích thước thực `W×D×H` m, poly count, material, cờ `MISSING_TEX`, đường dẫn preview)
- `previews\<nhóm>\` — ảnh preview đã render (tách biệt khỏi thư mục model gốc)
- `contact_sheets\` — ảnh lưới tổng hợp theo từng danh mục để AI & người dùng đọc lướt nhanh trước khi mở ảnh lẻ
- `scripts\` — script quét, render worker (Blender CLI), batch orchestrator (resume), và builder xuất HTML + contact sheet
- `Model\_Quarantine\` — nơi cách ly an toàn (kèm `manifest.json` hoàn tác) **chỉ** cho file hỏng/không dùng được (`.max`, thiếu `.blend`) và bản trùng chính xác theo hash/byte; giữ nguyên `LOD1/LOD2`, `.fbx`, `*_nonUE.gltf`

---

## Quy trình A — Chọn model tối ưu cho một góc máy / ảnh tham chiếu

**Cấm tuyệt đối** việc chỉ đọc tên file rồi chọn model. Thực hiện đúng 4 bước:

1. **Lọc nhanh ứng viên trong `catalog.json` (hoặc quét `contact_sheets\`):**
   - Tìm theo loại vật thể (tag tiếng Việt hoặc tiếng Anh), nhóm (`Props_Architecture`, `Vegetation`, `Urban_Industrial`, `_Shared_Characters`, `Packs_Libraries`, `Materials_Textures`, `Poly Haven`), vai trò (`Hero / Midground / Background / Decal / Material`), và kích thước phù hợp (`W×D×H`).
   - Ưu tiên loại bỏ các mục gắn cờ lỗi nặng (`UNSUPPORTED_FORMAT`, `MISSING_BLEND`, `QUARANTINED`) và chú ý cờ `MISSING_TEX`.
   - Với nhóm có nhiều model tương đồng, mở ảnh lưới `contact_sheets\<nhóm>.jpg` bằng `read_file` trước để lọc mắt nhanh top ứng viên.
2. **Xem trực tiếp ảnh preview bằng `read_file`:**
   - Mở ảnh của top 3–8 ứng viên sát nhất từ `Model\_Asset_Catalog\previews\...` (hoặc cache thumbnail Poly Haven).
   - So sánh trực quan theo **4 tiêu chí cho đúng góc máy mục tiêu**:
     1. **Silhouette & góc nhìn:** Dáng nhìn từ góc 3/4 / trước / sau có khớp ảnh tham chiếu không?
     2. **Chi tiết hình học & poly count:** Đủ sắc nét cho tiền cảnh/Hero hay nhẹ phù hợp hậu cảnh?
     3. **Chất lượng texture / PBR:** Màu sắc, độ nét, có bị mất texture hoặc alpha lá cây lỗi không?
     4. **Tỷ lệ thực (`W×D×H` m):** Đúng kích thước tương đối với scene chưa?
3. **Đề xuất lựa chọn kèm bằng chứng:**
   - Khi trình bày phương án model cho người dùng (theo cổng duyệt Rule #1), nêu rõ tên asset, đường dẫn gốc, kích thước, poly count, lý do chọn so với ứng viên khác dựa trên ảnh preview đã xem (và cảnh báo nếu cần nâng cấp PBR bằng Nano Banana).
4. **Nếu có model trong `Model\` chưa có ảnh trong catalog:**
   - Chạy **Quy trình B** cho model đó trước, sau đó quay lại bước 2 xem ảnh.

---

## Quy trình B — Mặc định render & cập nhật khi thêm model mới

Bất cứ khi nào có model/pack/bộ vật liệu mới được thêm vào `Model\` (tải từ browser, người dùng chép vào, tự nặn, hoặc vừa nâng cấp PBR):

1. **Kiểm tra phân loại & trùng lặp:**
   - Đảm bảo file nằm đúng phân mục trong `Model\` (theo `Memory/reference-models.md`).
   - Bỏ qua file không mở được (`.max`), bản trùng UE/`_nonUE`, các LOD phụ (`LOD1`/`LOD2` khi đã có `LOD0`), và `Addons\`.
2. **Chọn chuẩn ảnh preview phù hợp:**
   - **Prop / Kiến trúc / Nhân vật / Cây lẻ:** **`1024×512` (2 góc: Trước 3/4 + Sau/Bên)**.
   - **Decal / vật phẳng** (`height / max(width, depth) < 0.05`): tự nâng camera góc chéo `65°` để thấy rõ hoa văn.
   - **Scene hoàn chỉnh (`Scenes\`):** `1434×600` (tỉ lệ Cine `2.39:1` theo Rule #2).
   - **Vật liệu PBR rời (`Materials_Textures\`):** shader ball `512×512`.
   - **Poly Haven model mới/crop lỗi (`cạnh ngắn < 120px`):** render lại ở `1024×512` (2 góc).
   - **Pack nhiều object (`.blend` lớn):** inspect collections/objects trước, báo số lượng nếu pack lớn, load từng object bằng `bpy.data.libraries.load()` để tránh tràn RAM.
3. **Render an toàn trên phần cứng RTX 3050 Laptop (4 GB VRAM) / RAM 15,7 GB:**
   - Chạy qua **subprocess CLI độc lập**: `"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" --background --factory-startup --python <worker_script> -- ...` (tuyệt đối không gọi `read_factory_settings()` trong phiên Blender MCP sống).
   - Bật `scene.render.use_simplify = True`, `simplify_texture_limit = '1024'` (`'512'` khi fallback), tắt raytracing/volumetric/DOF, EEVEE `16 samples`, timeout `60s` (file `<100MB`) / `240s` (file nặng). Nếu EEVEE lỗi VRAM → fallback `Workbench` (Texture + Cavity + Shadow).
   - Lưu ảnh vào `Model\_Asset_Catalog\previews\<nhóm>\<tên_asset>.jpg` (hoặc `.webp` nếu Blender hỗ trợ ổn định).
4. **Cập nhật metadata & giao diện tra cứu:**
   - Ghi/cập nhật mục tương ứng trong `Model\_Asset_Catalog\catalog.json` (đường dẫn gốc, tag song ngữ Việt–Anh, vai trò `Hero/Midground/Background/Decal/Material`, bbox `W×D×H`, verts/tris, materials, `MISSING_TEX`, timestamp, status).
   - Tái tạo `Model\_Asset_Catalog\index.html` và ảnh lưới `contact_sheets\` của nhóm vừa thay đổi để tra cứu tức thì bằng cả trình duyệt lẫn `read_file`.
5. **Xác minh trực quan:**
   - Mở ảnh vừa render bằng `read_file` kiểm tra auto-framing (không bị cắt góc, không quá bé), ánh sáng trung tính rõ khối, không bị lỗi alpha hay texture hồng. Nếu có lỗi, sửa framing/alpha hoặc gắn cờ cảnh báo rõ ràng trong `catalog.json`.

---

## Quy trình C — Khi không tìm thấy 1 model đơn lẻ khớp ngay trong `_Asset_Catalog\`

Tuân thủ tuyệt đối **thứ tự 4 cấp (Rule #1) — Tối thiểu hóa việc tự nặn nhất có thể** (chi tiết xem `Memory/reference-models.md`):

1. **Ưu tiên #1 — Tái sử dụng `Model\` và Tìm & tải `Fab` / `Poly Haven` (bắt buộc qua subagent `browser` / `/browser`):**
   - Kiểm tra & tái sử dụng tối đa từ `Model\_Asset_Catalog\` (kể cả tách mái, cột, đá, thân cây, đèn, tường từ các pack `.blend`/`.glb` có sẵn).
   - Đồng thời ưu tiên tìm & tải model chuẩn PBR cao nhất tại **`Fab` (Quixel Megascans & Megaplants)** (`https://www.fab.com/`) & **`Poly Haven`** (`https://polyhaven.com/`).
   - **Luôn delegate cho subagent `browser` (`/browser`) thay vì gọi API/`curl`/script HTTP**, vì trình duyệt đã **đăng nhập sẵn tài khoản người dùng** (API không có session login).
2. **Bước 2b — Fallback (`Sketchfab` / `BlenderKit` — CHỈ khi Bước 1 không có):**
   - Chỉ chuyển sang **Sketchfab** (`https://sketchfab.com/`), **BlenderKit** (`https://www.blenderkit.com/`), và các nguồn CC0/miễn phí không login khác (`AmbientCG`, `Smithsonian 3D`, `Quaternius`, `Poly Pizza`) khi `Model\`, `Fab` và `Poly Haven` đều không có model phù hợp (hoặc bị chặn đăng nhập ở chế độ tự động).
   - **Cổng an toàn web:** Nếu trang yêu cầu đăng nhập, trả phí hoặc CAPTCHA → ở chế độ bình thường **dừng báo người dùng**; ở chế độ tự động **chuyển ngay sang nguồn miễn phí không yêu cầu login**.
3. **Kitbashing — Kết hợp nhiều model sẵn có lại với nhau (BẮT BUỘC thử trước khi nghĩ đến tự nặn!):**
   - Nếu không tìm được 1 model nguyên chiếc khớp 100%, **ghép nhiều model có sẵn lại với nhau** để tạo ra vật thể hoặc bối cảnh mong muốn, kết hợp `COL_VFX_Organic` và đa lớp texture PBR để hòa khớp liền mạch.
   - **Tự nặn là phương án CUỐI CÙNG — tránh tối đa nhất có thể**, chỉ dùng khi cả tái sử dụng, tải ngoài và kitbash ghép nhiều model đều không thể thực hiện; nếu buộc phải nặn phải đầu tư tạo hình sắc nét chi tiết cao.
4. **Bắt buộc nâng cấp Đa Lớp PBR / Nhiều Texture hậu tải (Rule #5 & Rule #7):**
   - Mở xem model trong Blender; **cấm để 1 chất liệu đơn điệu nhìn "tù"** — phải tách đa material slot và **kết hợp 2–4 bộ texture PBR** (pha theo `AO` khe bẩn/rêu, `Pointiness` mòn cạnh, chiều cao `Z`/`Normal.Z` ẩm mốc, `Object Info → Random`, đa tầng Bump & Roughness).
   - Nếu cần tạo thêm texture PBR phẳng orthographic hoặc ảnh tham chiếu góc nhìn → thử `image-generator` (Nano Banana) trước; **nếu bị quá tải (`HTTP 503` / `UNAVAILABLE`) → mở Antigravity Browser (subagent `browser`) vào Gemini Web (`https://gemini.google.com`) dùng chế độ tạo ảnh chất lượng ổn nhất**, và **TUYỆT ĐỐI DỪNG tạo thêm khi hạn mức tạo ảnh trong ngày chỉ còn ≤ 50% (một nửa)**!
5. **Bàn giao vào Catalog & chờ duyệt:** Chạy **Quy trình B** để render preview cập nhật vào `Model\_Asset_Catalog\` rồi **dừng gửi ảnh cho người dùng duyệt OK** (Rule #1 Bước 5).

---

## Khi `scripts\` chưa tồn tại

Nếu người dùng thêm model mới mà bộ script trong `Model\_Asset_Catalog\scripts\` chưa được tạo, hãy thông báo ngắn gọn và đề xuất khởi tạo hệ thống `_Asset_Catalog\` (Phase 0–3) trước.
