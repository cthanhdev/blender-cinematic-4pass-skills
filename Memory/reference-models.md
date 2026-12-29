# Chuẩn bám sát Model, Vật liệu & Thảm thực vật

> Tuân thủ **Rule #1, #3, #5, #7** trong [rules.md](rules.md): **Thứ tự ưu tiên 4 cấp bắt buộc (tối thiểu hóa tuyệt đối việc tự nặn):**
> **(1) Tái sử dụng `Model\_Asset_Catalog\` và Tìm & tải `Fab` / `Poly Haven`** (xem ảnh trực quan, tách ghép module sẵn có; tìm/tải ưu tiên chuẩn PBR cao nhất) → **(2b) Nếu (1) không có mới qua `Sketchfab`, `BlenderKit` & nguồn miễn phí không login** → **(3) Kitbashing: kết hợp nhiều model sẵn có lại với nhau** để dựng vật thể/bối cảnh → **(4) Tự nặn CHỈ là phương án CUỐI CÙNG** khi cả 3 bước trên đều không khả thi. Mọi model đều bắt buộc **nâng cấp đa lớp PBR / nhiều loại texture** (dùng Nano Banana hoặc **Antigravity Browser → Gemini Web** khi quá tải 503, dừng ngay nếu hạn mức ngày còn ≤ 50%) → render preview cập nhật `_Asset_Catalog\` → **dừng chờ duyệt OK**.

---

## Bản đồ phân loại khi tải model mới về `Model\`

Mọi file tải về phải giải nén gọn (bỏ file nén `.zip`/`.rar` thừa nếu đã giải nén sạch) và lưu đúng vào phân mục dưới `C:\Users\CThanhDev\Documents\03-Creative\Blender\Model\`:

| Loại asset | Thư mục đích |
| :--- | :--- |
| Nhân vật 3D dùng chung | `_Shared_Characters\` |
| Hoa, cây bụi, cây cảnh nhỏ | `Vegetation\Flowers_Plants\` |
| Cỏ, thảm cỏ | `Vegetation\Grass\` |
| Cây lớn, thân cây | `Vegetation\Trees_Trunks\` |
| Đường sá, vỉa hè, mặt đất đô thị | `Urban_Industrial\Roads_Ground\` |
| Lan can, cột điện, đường ray, kết cấu công nghiệp | `Urban_Industrial\Structures_Rails\` |
| Đạo cụ, nội thất, kiến trúc, tượng, núi | `Props_Architecture\` |
| Bộ texture / material PBR rời | `Materials_Textures\` |
| Bộ pack / thư viện lớn nhiều asset | `Packs_Libraries\` |
| File `.blend` cảnh hoàn chỉnh | `Scenes\` |
| Add-on Blender | `Addons\` |

---

## Thứ tự ưu tiên nguồn tải model & giấy phép

> **Bắt buộc dùng subagent `browser` (`/browser`) khi tìm & tải model trên web:** Trình duyệt đã có sẵn **phiên đăng nhập của người dùng** (`Fab`, `Sketchfab`, `BlenderKit`...). **KHÔNG** dùng HTTP API thô, `curl` hoặc script Python tải trực tiếp (vì không có session login và dễ bị chặn/thiếu file).

Chỉ tìm trên browser sau khi đã kiểm tra ảnh trong `Model\_Asset_Catalog\` mà chưa có model đạt yêu cầu:

| Tầng | Nguồn | URL | Điểm mạnh & Lưu ý giấy phép |
| :--- | :--- | :--- | :--- |
| **Tầng 1 (Ưu tiên #1)** | **Fab (Quixel Megascans & Megaplants)** | https://www.fab.com/ | Photogrammetry số 1 (môi trường, thiên nhiên, đá, rác đô thị, kiến trúc cũ, 44 loài cây Megaplants); mở miễn phí thư viện Megascans (~9.400 model 3D, 11.000 vật liệu, 2.200 decal) từ 11/2026 theo **Fab Standard** (dùng thương mại được, không bán lại asset gốc). *Lưu ý:* nếu cần login Epic thì dừng báo người dùng. |
| **Tầng 1 (Ưu tiên #1)** | **Poly Haven** | https://polyhaven.com/ | **CC0** (miễn phí hoàn toàn, không cần ghi nguồn); đồng đều 4K–8K, topology & UV cực sạch (nội thất, decor, đạo cụ phố, cây cỏ); kéo thẳng qua add-on Blender. |
| **Tầng 2 (Fallback)** | **Sketchfab** | https://sketchfab.com/ | Chỉ dùng khi Tầng 1 không có; có viewer 3D soi wireframe & texture trực tiếp trên web; rất mạnh về di tích, đồ cổ, đạo cụ Nhật/châu Á, nhân vật cách điệu. **Bắt buộc kiểm tra giấy phép từng model** (CC0, CC-BY, cá nhân). |
| **Tầng 2 (Fallback)** | **BlenderKit** | https://www.blenderkit.com/ | Chỉ dùng khi Tầng 1 không có; tiện kéo-thả trực tiếp trong Blender; ưu tiên gói free có chất lượng tốt. |
| **Tầng 2b (Free No-Login)** | **AmbientCG / Smithsonian 3D / Quaternius / Poly Pizza** | Tìm qua browser | Chuyển sang ngay khi các trang trên yêu cầu đăng nhập mà phiên đang chạy tự động (hoặc cần thêm asset/PBR CC0 miễn phí nhanh). |

> **Lưu ý Kitbashing & Đa lớp PBR hậu tải (bắt buộc — Rule #1 & Rule #5):**
> - Khi không tìm thấy 1 model đơn lẻ khớp 100%, **ưu tiên kết hợp / ghép nhiều model sẵn có lại với nhau (Kitbashing)** thay vì tự nặn từ đầu.
> - Mọi model tải về / ghép lại **tuyệt đối không gán 1 chất liệu đơn điệu**: phải nâng cấp bằng **đa material slot + kết hợp nhiều lớp texture PBR (2–4 lớp)** để nổi khối và chân thật trước khi render preview vào `Model\_Asset_Catalog\`.

---

## Quy trình Đa Lớp PBR & Tạo Texture Fallback (Nano Banana → Antigravity Browser → Gemini Web)

1. **Tiêu chuẩn chọn model khi tìm trên browser:**
   - Ưu tiên số 1: **Realistic (tả thực) & high-poly** (lưới chi tiết, cạnh sắc nét, tỷ lệ thật, UV sạch).
   - Ưu tiên định dạng: `.blend` → `.glb` / `.gltf` → `.fbx` / `.usd` kèm PBR texture (`2K–4K+`).
2. **Bắt buộc kết hợp NHIỀU loại texture PBR trên cùng vật thể (Chống nhìn "tù"/đơn điệu — Rule #5):**
   - Không dừng ở 1 bộ Albedo/Rough/Normal đơn lẻ: pha trộn ít nhất **2–4 bộ texture PBR** từ `Model\Materials_Textures\` và `Poly Haven` bằng mask vật lý:
     - **`Ambient Occlusion` mask:** Đổ rêu/bụi bẩn/muội khói vào khe hở & chân tiếp đất.
     - **`Geometry → Pointiness` mask:** Mài mòn/tróc sơn/lộ gờ sáng nhẹ dọc cạnh lồi.
     - **Height `Z` & `Normal.Z` mask:** Phân tách rõ vùng ẩm rêu/bùn gần mặt đất, vùng ướt bóng hướng trời và vùng khô/xước trên mặt đứng.
     - **Macro Noise + `Object Info → Random`:** Biến thiên sắc độ, độ cũ, mảng vá & vết loang nước giữa từng vật thể lặp lại.
     - **Đa tầng Bump/Normal + Roughness Variation:** Kết hợp lồi lõm lớn (Macro) + thớ chi tiết nhỏ (Micro) + tương phản độ bóng ướt/nhám.
3. **Luồng tạo ảnh tham chiếu & texture PBR khi cần (Rule #7):**
   - Thử `image-generator` (Nano Banana) trước.
   - **Nếu Nano Banana quá tải (`HTTP 503` / `UNAVAILABLE`):** mở **Antigravity Browser** (subagent `browser`) → truy cập **Gemini Web** (`https://gemini.google.com`) và dùng chế độ tạo ảnh ở **chất lượng ổn / cao nhất** để sinh **Base Color / Albedo phẳng orthographic** (không bóng gắt, seamless/tileable) hoặc góc tham chiếu bổ sung.
   - **Ngưỡng dừng bắt buộc (Quota ≤ 50%):** Nếu hạn mức tạo ảnh trong ngày trên Gemini Web chỉ còn **≤ 50% (một nửa)** thì **DỪNG không tạo thêm ảnh**, chuyển sang kết hợp tối đa các bộ PBR có sẵn trong `Model\`.
   - Lưu toàn bộ map vào thư mục `textures\` ngay bên trong folder model (ví dụ `Model\Props_Architecture\<tên_model>\textures\`) để tái sử dụng sạch sẽ.
   - Luôn **render preview cập nhật vào `Model\_Asset_Catalog\`** (Rule #3) và dừng chờ người dùng duyệt OK (Rule #1, Bước 5).

---

## Checklist kiểm tra model & vật liệu trước khi gắn vào scene

0. **Kiểm tra trực quan trong `Model\_Asset_Catalog\` (Bắt buộc — Rule #3):**
   - Lọc ứng viên trong `catalog.json` rồi mở **trực tiếp ảnh preview** (`read_file`) để so sánh silhouette, góc trước/sau, chất liệu, tỷ lệ `W×D×H` và số poly phù hợp với **góc máy & ảnh tham chiếu** — không đoán qua tên file.
   - Đảm bảo không có cảnh báo `MISSING_TEX`; nếu là model mới chưa có ảnh trong catalog thì render bổ sung ngay trước khi gắn vào scene.
1. **Kiểm tra cấu trúc shader của asset tải/Poly Haven:** Nhiều asset thực vật (ví dụ `flower_ursinia`, `flower_heliophila`, `grass_medium_01`) bọc `Principled BSDF` bên trong **Node Group** — luôn dump/kiểm tra node tree trước khi viết script chỉnh màu, tránh nối trượt node.
2. **Đổi màu hoa không hỏng lá/cuống:** Tách mask theo RGB/HSV trước khi nối vào input `Diffuse` của Node Group (ví dụ `R - G` cho cánh vàng/cam sang hồng pastel), vẫn giữ nguyên texture sắc độ để không mất gân cánh và nhụy hoa.
3. **Bảo vệ silhouette Hero:** Khi scatter hoa/cỏ bằng Geometry Nodes, luôn loại trừ (exclude mask) các bông hoa cao ngay sát vùng chân/mặt ghế hoặc trước mặt nhân vật để silhouette sạch và sắc.
4. **Tối ưu vùng scatter & LOD:** Chỉ phân bố mật độ dày (`density`) trong vùng nằm trước camera (giới hạn `X/Y/Z` bằng Geometry Nodes), ưu tiên `LOD0` cho Hero/tiền cảnh và `LOD1/LOD2` cho hậu cảnh để scene sạch và gọn.
5. **Tự nặn model Hero:** Luôn có bevel nhẹ ở mọi cạnh gỗ/kim loại để bắt viền nắng golden-hour thật hơn, và tạo UV box projection / smart UV sạch để vân gỗ chảy đúng hướng thanh.

---

## Nhật ký asset đã kiểm chứng & tái sử dụng tốt

| Asset | Đường dẫn / Nguồn | Ghi chú kỹ thuật |
| :--- | :--- | :--- |
| `grass_medium_01_4k.blend` (`LOD1`) | `Model\Vegetation\Grass\grass_medium_01_4k.blend\` | Cỏ mảnh đẹp, dùng `density ~145` vùng mặt đồi nhìn thấy sẽ kín mượt; nhớ lift sáng qua Node Group `Diffuse` |
| `flower_ursinia.blend` (`LOD0`) | `Model\Packs_Libraries\Poly Haven\flower_ursinia\` | Gốc màu cam vàng; tách mask `R - G` chuyển sang **hồng pastel** rất hợp làm hoa dại & bokeh tiền cảnh |
| `flower_heliophila.blend` (`LOD0`) | `Model\Packs_Libraries\Poly Haven\flower_heliophila\` | Hoa nhỏ mảnh li ti; đổi cánh trắng sang oải hương/tím nhạt làm điểm nhấn xen kẽ |
| `fine_grained_wood.blend` | `Model\Packs_Libraries\Poly Haven\fine_grained_wood\` | Vân gỗ mịn rất hợp nội thất/ghế gỗ; tăng nhẹ Saturation + Value + Coat `0.18` cho tông mật ong ấm |
| `brown_mud_02` | `Model\Packs_Libraries\Poly Haven\brown_mud_02\textures\` | Trộn theo độ dốc + noise với lớp rêu xanh để làm lộ mảng đất nâu tự nhiên trên sườn đồi |
| `DaySkyHDRI069B_16K_HDR.exr` | `Model\Packs_Libraries\Poly Haven\DaySkyHDRI069B_16K\` | Bầu trời nắng xanh dịu, rất tốt để làm ánh sáng môi trường + pha gradient trời phía sau mây 3D |
