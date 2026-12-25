# Chuẩn bám sát ánh sáng & màu sắc — Max Hay Transcript Master Playbook

> **Nguồn huấn luyện trực tiếp:** Đọc đầy đủ **phụ đề / transcript gốc** (không chỉ tóm tắt) của **10 video lighting & color cốt lõi** trên kênh YouTube **Max Hay (`@maxhayart`)** (ngày 2026-12-24). Mọi thông số, node và quy tắc bên dưới đều có dẫn chứng `[MM:SS]` trực tiếp từ lời giảng thực tế.

---

## 0. Gu Ánh Sáng Mặc Định Của Người Dùng — High-Contrast Soft Luminous & Crystal Clarity (Rule #9)

> **Áp dụng ưu tiên trên toàn bộ scene** (trừ khi người dùng yêu cầu riêng mood khác): Kết hợp nền tảng kỹ thuật của Max Hay Playbook bên dưới với gu thẩm mỹ **trong trẻo, mềm mại, tương phản chiều sâu cao — KHÔNG theo kiểu ảnh phim (No Film-Look)**.

- **5 Trụ cột kỹ thuật trong Blender (Cycles + Compositor):**
  1. **Tương phản cao giữa các vật thể tạo chiều sâu (High Inter-Object Depth Contrast):**
     - Không làm phẳng khung hình bằng fill light đều; giữ chênh lệch sáng–tối rõ giữa từng lớp (`FG` râm mát có chi tiết ↔ `Hero` đón sáng nổi khối ↔ `BG` tách tầng nhẹ) bằng **Off-Camera Shadow Blockers** và hướng nắng chéo hông / sau-bên.
  2. **Ánh sáng mềm mại, không gắt (Soft Key, Zero Harshness):**
     - Tăng nhẹ độ mềm nguồn sáng chính (`SUN Angle ~1.8°–3.5°` thay vì `0.5°` sắc cắt, hoặc `AREA/SPOT` bán kính lớn hơn) để mép bóng đổ và vùng chuyển sáng–tối (terminator) mượt mà, không gắt cháy.
     - Giữ `AgX - Base Contrast` / `Medium High Contrast` nhẹ — **tuyệt đối không bóp bệt đen (no crushed blacks)**, vùng tối luôn sạch và có sắc xanh/lạnh dịu.
  3. **Relight & Rim Separation rõ ràng:**
     - Kết hợp **Key Light** chính với **Relight / Rim Light** mềm (có `Light Falloff` + `Map Range Ease`) và **Fake Bounce** trong trẻo để vẽ viền sáng mảnh tách sạch silhouette từng vật thể khỏi lớp phía sau.
  4. **Độ trong suốt & Độ bóng trong veo (Crystal Clarity, Translucency & Clean Specular):**
     - Tán lá, cánh hoa, vải mỏng, mây bắt buộc có **`Subsurface` / `Translucent BSDF`** để ánh sáng đi xuyên qua rực rỡ, mềm mại (chất Japanese / Chinese aesthetic).
     - Mặt nước, kính, đá ướt, gốm sứ giữ phản xạ specular **trong trẻo, sạch và sắc nét** (tránh nhám đục hoặc bụi bẩn quá mức che mất độ trong).
     - Sương khí quyển (`Mist` + `Fog Cards`) dùng **tint sáng trong nhẹ** (xanh trời trong, vàng nắng dịu, tím thanh) — không làm đục khung hình.
  5. **Tránh tuyệt đối phong cách "Ảnh Phim" (No Film-Look):**
     - **KHÔNG** thêm film grain / noise giả cổ, **KHÔNG** ám LUT vintage đục vàng/xanh bẩn, **KHÔNG** vignette đen nặng bốn góc, và **KHÔNG** để `Glare` bloom quá dày làm bệt nét.

---

## 1. Quy trình nền tảng bất biến (Core Workflow)

1. **Bắt đầu từ ĐEN TUYỆT ĐỐI (`Pitch Black`)** (`c3FnWQTMo9s [1:03], [1:28]`):
   - Default World `Background (Strength 1.0)` của Blender chiếu sáng xám đều 360°, giết sạch bóng đổ và làm ảnh phẳng lì.
   - Luôn ngắt World + tắt toàn bộ đèn về đen hoàn toàn rồi mới dựng ánh sáng.
2. **Làm từng đèn một (Sequential Rule)** (`c3FnWQTMo9s [20:52]`):
   - Đặt **1 đèn Key Light** (gánh **80–99%** toàn bộ ánh sáng — `FYJb10NIMH8 [1:09]`, `qxNzfllPSJc [1:29]`), tinh chỉnh góc/độ mềm/cường độ tới khi ổn hẳn rồi mới thêm đèn thứ 2 xử lý vùng tối còn sót. Không thêm 3 đèn cùng lúc gây xung đột bóng.
3. **Thử nghiệm không phá hủy bằng Collections** (`c3FnWQTMo9s [14:48]`):
   - Gom bộ đèn vào Collection theo mood (`Sunny`, `GoldenHour`, `Dramatic`) bằng phím `M` — ẩn/hiện để so sánh nhiều phương án mà không mất setup cũ.
4. **Mẹo xoay góc đèn siêu nhanh quanh tâm scene** (`dCfUSEIZI1M [5:58]`, `qxNzfllPSJc [2:43]`):
   - Đặt `3D Cursor` vào tâm chủ thể (`Shift+Right-Click`), chuyển `Transform Pivot Point → 3D Cursor`, nhìn qua Camera ở chế độ Rendered và xoay đèn vòng quanh để chọn góc tạo khối đẹp nhất.
5. **Quy tắc Góc Mặt Trời (Sun Angle Rule)** (`c3FnWQTMo9s [2:55], [4:13]`, `FYJb10NIMH8 [11:18]`):
   - **TUYỆT ĐỐI KHÔNG đặt mặt trời sau lưng camera** — bóng sẽ đổ trốn ra sau vật thể làm phẳng và bệt toàn cảnh.
   - Đặt mặt trời **từ bên hông (side)** hoặc **chéo trước-bên / sau-bên (side-back)** để tạo rõ vùng sáng, bóng đổ kéo dài, viền rim-light tách lớp Tiền cảnh / Trung cảnh / Hậu cảnh.
6. **Không bóp nát vùng tối bằng AgX/Filmic `Very High Contrast` / `Punchy` & Cứu chi tiết đá tiền cảnh** (`7Q-Fa44TfQM [23:27–25:49]`):
   - Một bức render đẹp rất ít khi có màu đen chết tuyệt đối; `Punchy` / `Very High Contrast` dễ bóp khối đá/vách tiền cảnh (chiếm 15–20% khung) thành mảng đen đặc chết ("bít" khung hình). Ưu tiên **`AgX - Base Contrast`** hoặc **`Medium High Contrast`** nhẹ, kết hợp nâng nhẹ black point hoặc thêm **Sky Fill / Rim Light lạnh cực nhẹ** để lộ bề mặt gồ ghề của đá FG.
7. **Tính hợp lý nguồn sáng (Light Motivation) & Focal Pool of Light (Nóng–Lạnh rõ rệt):**
   - **Cấm mâu thuẫn giữa God-Rays và Bầu trời:** Nếu đánh tia god-rays chéo mạnh từ trên-trái, bầu trời góc trên-trái **bắt buộc có khoảng hở mây sáng gắt (`blown-out sky glow`)** hợp lý hóa nguồn sáng — không để nền trời âm u phẳng đều (overcast) mà lại có tia nắng cắt gắt!
   - **Focal Pool of Light & Tách khối Hero:** Thay vì để Hero sáng đều phẳng lì, đánh Key Light (`Sun/Spot`) **tông ấm (`4200K–5000K`)** quét tập trung vào vùng trọng tâm (tay giơ, vai/mặt Hero, vệt sáng trên mặt nước quanh nhân vật) để tạo rõ **rim light + core shadow**, đồng thời giữ đá tiền cảnh và hậu cảnh trong **bóng râm lạnh (`7500K+`)** kéo mắt người xem dính chặt vào chủ thể.

---

## 2. Bộ kỹ thuật chữ ký chuẩn xác từng Node & Thông số

### A. Off-Camera Shadow Blockers & 3D Vignette (Cực quan trọng cho ngoại cảnh sáng!)
- **Nguồn:** `c3FnWQTMo9s [5:22–7:23]`, `7Q-Fa44TfQM [19:34–23:24]`
- **Vấn đề:** Đường/tiền cảnh ngoài trời quá sáng đều làm mắt người xem bị phân tán, không tập trung vào nhân vật.
- **Cách làm:** Nhân bản 1 cây, mảng tường, hoặc đặt tấm chắn (**light blocker / gobo**) **ngoài khung hình camera** để đổ bóng râm mềm che bớt góc trái/phải/mép dưới tiền cảnh → tạo **vignette 3D tự nhiên** dẫn mắt thẳng vào chủ thể đang đón nắng!
- **Chiêu "Black-Box Blocker" (Sweeper3D)** cho cảnh overcast/dịu (`c3FnWQTMo9s [23:54–25:49]`): Đặt khối hộp đen (hoặc mở mặt trước) bao sau/quanh camera ngoài khung hình để hút bớt bounce sáng phẳng từ phía trước, lập tức tăng độ sâu tương phản.

### B. Bounding-Box Volumetrics (Dùng trong ~99% render)
- **Nguồn:** `V4JN57cTOJQ [0:44–3:55]`, `c3FnWQTMo9s [7:23–10:36]`, `dCfUSEIZI1M [8:22–10:06]`
- **Setup:** Tạo 1 `Cube` bao trùm cảnh chính (chuyển *Viewport Display → Display As:* **`Bounds`** để không che tầm nhìn; kéo đủ cao để **không tạo vạch cắt ngang đường chân trời** `[10:36]`).
- **Shader:** Xóa `Principled BSDF`, cắm thẳng **`Volume Scatter`** vào `Volume` output (sáng trong hơn `Principled Volume` vốn có absorption dễ làm đục trời).
- **Thông số gốc:**
  - `Density`: Bắt đầu từ `0.01`, nếu dày chia đôi (`0.005` → `0.0025`). **Riêng ngày nắng trong trẻo phải để cực thấp** (`~0.0005–0.0018`) để tránh cảm giác `"Wildfire smoke"` (`c3FnWQTMo9s [7:45]`).
  - `Anisotropy`: **`~0.65–0.70`** (`V4JN57cTOJQ [2:21]`) để tán xạ sáng rực quanh hướng nguồn sáng / tia nắng.
  - **Cycles `Volume Bounces`:** Đặt **`2`** (`dCfUSEIZI1M [9:19]` — *"2 trông giống hệt 32, còn để 0 sẽ tối gắt ngoài chùm tia"*). Giữ `volume_step_rate >= 2.0`, `volume_max_steps <= 64` cho GPU RTX 3050.
  - **Kết hợp chuẩn với quy trình 4-Pass (`RAW → COMP`, xem `reference-4pass.md`):** Với ngoại cảnh rộng/nhiều tầng núi cần chiều sâu cực đại mà vẫn nhẹ GPU RTX 3050 4 GB, **không dùng `Volume Scatter` dày đặc bao toàn bộ chân trời ở bước RAW** — chỉ giữ 3D Volumetric cục bộ cho **tia nắng god-rays (`VOL_*Beam`)**, còn toàn bộ sương chiều sâu quy mô lớn giao cho **`Mist Pass` (Blender 5.3 Compositor) + `Fog Cards / VDB cloud wisps` (`visible_shadow = False`)** đặt xen kẽ đúng khe tách tầng ở bước **COMP**!

### C. Image-Plane Sky (Bầu trời độ phân giải cao + Khớp hướng nắng)
- **Nguồn:** `4mmBK6Hakoo [1:22–7:01]`, `c3FnWQTMo9s [10:52–13:45]`, `FYJb10NIMH8 [12:14–13:16]`
- **Setup:** Giữ HDRI hoặc `Sky Texture` trong World để chiếu sáng, dùng 1 `Plane` ảnh trời thật (Unsplash/Pexels) xa hậu cảnh (copy rotation & parent vào Camera).
- **Shader chuẩn:** Cắm ảnh trời vào **CẢ `Emission Color` VÀ `Base Color`** của `Principled BSDF` (`4mmBK6Hakoo [3:02]`) để màu trắng mặc định của Base Color không phản chiếu ánh sáng môi trường làm bạc ảnh trời; UV nhanh bằng `Cube Projection`.
- **2 Luật bắt buộc:**
  1. **Bắt buộc tắt `Ray Visibility → Shadow`** trên plane trời (`[6:38]`, `FYJb10NIMH8 [12:53]`) để không chắn đèn `SUN`.
  2. **Hướng nắng trong ảnh trời PHẢI khớp 100% hướng đèn `SUN` 3D** (`c3FnWQTMo9s [13:03]` — *"lệch hướng là lộ ngay là 3D"*). Nếu ngược bên, lật ngang bằng **`S → X → -1`** (`[5:27]`).

### D. Fake Bounce Lighting (Tạo chiều sâu bóng râm không cháy giả)
- **Nguồn:** `zFNarA1KAxo [2:18–12:35]`, `qQgK7gYbvco [17:23–22:10]`, `7Q-Fa44TfQM [13:33–16:38]`
- **Nguyên tắc vật lý:** Chỉ đặt đèn bounce (`Area` có `Spread`, hoặc `Point` bán kính **`Radius >= 1m`**) **ngay tại vùng mặt sàn/tường đang nhận nắng trực tiếp**, hướng hắt lên/ra ngoài như tấm hắt sáng trắng của nhiếp ảnh gia — tuyệt đối không đặt giữa khoảng tối vô căn cứ.
- **Cường độ cực tinh tế:** Ví dụ `50–160 W` (`zFNarA1KAxo [4:10]` — *"160W đã là khá mạnh"*), pha màu khớp vật liệu sàn/tường đang hắt sáng (tránh tăng 10 lần làm giả).
- **3 Công tắc tắt lỗi bắt buộc trên đèn bounce & đèn rim:**
  1. Tắt **`Multiple Importance`** (tránh đốm sáng gắt)
  2. Tắt **`Ray Visibility → Volume Scatter`** (tránh tạo quầng sương phát sáng lơ lửng)
  3. Tắt **`Ray Visibility → Glossy`** (tránh hiện hình chữ nhật/quả cầu đèn trong kính, gương, vũng nước, giày bóng)

### E. Gobos, Image-Texture Lights, God Rays & Light Falloff Nodes
- **Nguồn:** `qQgK7gYbvco [0:48–27:59]`, `dCfUSEIZI1M [10:06–12:03]`, `FYJb10NIMH8 [3:45–6:58]`
- **Gobos (`[7:33–14:31]`):** Đặt `Plane` chắn đường sáng → `Noise Texture` (Detail/Roughness cao) hoặc ảnh lá cây → `Color Ramp` tăng tương phản → `Alpha` (hoặc `Transparent BSDF` mix). Parent gobo vào đèn (`Ctrl+P → Keep Transform`).
- **God Rays chắc chắn ra (`[14:39–17:23]`):** Bắt buộc đủ 2 điều kiện: (1) vật chắn tương phản cao (cây / gobo) + (2) **đèn cứng = `Radius` nhỏ** (không để `0` quá gắt, chỉ cần nhỏ — `[17:15]`: *"không thấy tia sáng thì giảm Radius xuống"*).
- **Image Texture trong đèn (`[0:48–7:33]`):** Bật `Use Nodes` trên `Spot`/`Area` → ảnh vào `Emission Color` (và qua `Color Ramp` vào `Emission Strength`). Lưu ý `Power` ở Light Data và `Strength` ở Emission **nhân chồng nhau** nên giữ màu trắng một bên. Với `Area` dùng `Spread = 0` để chiếu nét ảnh/caustics.
- **Light Falloff Gradient & Rim Accent (`qQgK7gYbvco [24:15]`, `FYJb10NIMH8 [5:39]`):**
  - `Light Falloff` mặc định `Strength = 100` là **không dùng được** → hạ về **`~0.1`** → `Color Ramp` (bắt buộc chế độ **`RGB`**, không dùng `HSV` gây cầu vồng giả) → `Emission Color` (hoặc `Map Range Ease` cho đèn rim chỉ đánh vào vùng chọn).

### F. Quy tắc Phối màu & Tỷ lệ Màu sắc (Color Mastery)
- **Nguồn:** `jucYjbPVvjY [0:53–19:52]`, `qxNzfllPSJc [9:01–9:50]`
- **Tỷ lệ vàng 70–80% / ≤25% (`[5:32]`):** Tuyệt đối tránh chia 50/50 hai màu bổ túc mạnh. Để **1 màu chủ đạo chiếm 70–80%+** khung hình (ví dụ: tông xanh lam xuân + bê tông/nhựa đường trung tính sáng), **màu điểm nhấn bổ túc chỉ chiếm ≤25%** (ví dụ: đồng phục hồng pastel + hoa anh đào + máy bán hàng đỏ).
- **Hệ phân cấp nguồn sáng màu (Neon/Accent):** Nguồn phụ yếu hơn nguồn chính ~`10 lần` (`66` vs `6.6`, `qxNzfllPSJc [9:01]`) để không đánh nhau.
- **Render giữ dư địa màu (Desaturated slightly in Blender):** Saturation trong Blender có tính phi tuyến/hàm mũ gần `1.0` (`0.8–0.95` vẫn tự nhiên); giữ texture có sắc độ phong phú (tránh xám phẳng đơn điệu) và luôn thêm sắc **xanh mát vào vùng bóng (Shadows)** đối lập với highlight nắng ấm nhẹ.
- **Reflective Dark Zones (`7Q-Fa44TfQM [16:46–19:34]`):** Đặt vũng nước (weight-paint `Attribute "Group"` lái `Roughness`/`Bump`) hoặc bề mặt phản chiếu (gương cầu lồi, kính cửa sổ trường học, kim loại) trong vùng râm để hứng ánh sáng trời làm ảnh sâu và sống động.

---

## 3. Bảng chọn công thức nhanh theo ảnh tham chiếu

| Mood ảnh tham chiếu | Công thức Max Hay tối ưu | Điểm cần đặc biệt lưu ý |
| :--- | :--- | :--- |
| **Sunny Day / Trong trẻo Nhật Bản** | HDRI/Sky Texture (clamp đỉnh nắng làm sky fill xanh mát) + `SUN` chiếu **chéo hông/trên-trái** (`Angle 0.8°–1.4°`) + **Off-camera Shadow Blocker** che mép tiền cảnh tạo 3D vignette + `Volume Scatter` density siêu thấp (`0.0004–0.0012`, `Anisotropy 0.7`, `Volume Bounces 2`) + Fake Bounce nhẹ (`Ray Vis: no Vol/Glossy`) | Không đặt nắng sau lưng camera; giữ tỷ lệ màu **70–80% xanh/trung tính sáng : ≤25% hồng/đỏ nhấn**; hướng nắng khớp 100% ảnh mây |
| **Golden Hour** | `SUN` góc thấp sát chân trời (ấm cam/vàng, `Strength ~8–12`) + `Volume Scatter` nhẹ (`Anisotropy 0.65–0.75`) + Sky Image Plane khớp hướng nắng (`S X -1` nếu ngược) + sky fill xanh mát | Xuyên sáng (`Translucent/Subsurface`) cho cỏ/hoa/lá ngược sáng; kéo Volume Cube đủ cao tránh cắt đường chân trời |
| **Dramatic Spotlight / Interior** | World = `0` + 1 `SPOT` chính (`80%` sáng, chỉnh `Radius` + `Blend` tránh vòng sân khấu) + `Area` fill đỉnh đầu rất nhẹ + `Spot` phụ cùng hướng + Fake Bounce (tắt `Multiple Importance`, `Volume`, `Glossy`) | Dùng `3D Cursor` làm tâm xoay thử góc; đặt vật chắn / Gobo tạo god rays (giảm `Radius` nếu chưa thấy tia) |
| **Overcast / Moody** | Overcast Sky Plane + `Volume Scatter` density cao hơn + `Volume Bounces = 2` + `Area` đỉnh đầu lớn dịu + **Black-Box Blocker** quanh/sau camera | Không dùng `AgX Punchy` làm bệt đen; tạo điểm nhấn bằng phản chiếu kính/nước |
| **Dark / Neon Sci-Fi** | World gần `0` + sàn ướt `Noise → Color Ramp → Roughness` + biển `Emission` (extrude dày tránh viền đen, tỷ lệ chính:phụ `10:1`) + `Volume Scatter` (`Density 0.005–0.01`, `Anisotropy 0.7`) + Viewport Compositor `Glare (Bloom)` | Hạn chế số đèn sáng gắt; giấu vùng yếu chi tiết vào bóng tối |

---

## 4. Danh sách 10 video nguồn đã đọc đầy đủ phụ đề (`@maxhayart`)

| # | Video (URL) | Trọng tâm học được trực tiếp từ phụ đề |
| :-: | :--- | :--- |
| 1 | [How to get good lighting in blender](https://www.youtube.com/watch?v=c3FnWQTMo9s) | Pitch-black reset, Collection M, 4 setup (Sunny/Golden/Spotlight/Overcast), **off-camera shadow blockers**, **Sweeper3D black-box**, sky direction match |
| 2 | [5 Lighting SECRETS in Blender](https://www.youtube.com/watch?v=qQgK7gYbvco) | Image texture trên đèn, fake caustics, **Gobos (`Ctrl+P`)**, **God rays (`Radius` nhỏ)**, **Fake Bounce (`no MI / no Vol`)**, **Light Falloff RGB gradient** |
| 3 | [How to Create Beautiful Skies in Blender](https://www.youtube.com/watch?v=4mmBK6Hakoo) | Sky Image Plane (`Emission + Base Color`), `Copy Rotation`, `S X -1` khớp nắng, **tắt `Shadow`** |
| 4 | [How I Make Any Environment Instantly Look Better With Volumetrics](https://www.youtube.com/watch?v=V4JN57cTOJQ) | `Volume Scatter` Cube (`Display As: Bounds`), `Density 0.01 → 0.005 → 0.0025`, **`Anisotropy 0.7`** |
| 5 | [How To Use Lighting In Your Renders](https://www.youtube.com/watch?v=qxNzfllPSJc) | 1 đèn chính gánh 99%, xoay quanh `3D Cursor`, `Sky Texture`, **tỷ lệ neon 10:1 (`66` vs `6.6`)** |
| 6 | [3 Easy Lighting Setups](https://www.youtube.com/watch?v=FYJb10NIMH8) | Main Spot 80%, `Light Falloff (0.1) → flipped Ramp → Map Range (Ease)` cho Rim, cấm nắng sau lưng camera, Glare Bloom |
| 7 | [Easy Method For Epic Lighting In Blender](https://www.youtube.com/watch?v=dCfUSEIZI1M) | `Spot` vs `Point/Area`, `Radius` & `Blend` tránh đèn sân khấu, **Cycles `Volume Bounces = 2`**, 4D Noise Gobo |
| 8 | [How to Make DARK Environments in Blender](https://www.youtube.com/watch?v=7Q-Fa44TfQM) | Quy trình 5 bước, 3 lớp Key/Supporting/Bounce, **tránh AgX Punchy bóp đen**, weight-painted puddles, 3D vignette, phone check |
| 9 | [Get Better Lighting in Blender With This Easy Trick](https://www.youtube.com/watch?v=zFNarA1KAxo) | Fake Bounce `Area`/`Point` (`Radius >= 1m`, `≤160W`) đặt đúng vùng đón nắng, tắt **`Volume Scatter`, `Glossy`, `Multiple Importance`** |
| 10 | [How to get nice colors in your renders](https://www.youtube.com/watch?v=jucYjbPVvjY) | **Tỷ lệ màu 70–80% / ≤25%**, Blender saturation phi tuyến, texture đa sắc + đèn màu, cool blue shadows |
