# Chuẩn Quy Trình 4-Pass Chiều Sâu Tối Đa: CLAY → MIST → RAW → COMP

> **Triết lý cốt lõi:** Chất lượng hình khối và chiều sâu không gian phải đạt **100% sự thuyết phục trước khi tô màu hay bật hậu kỳ**. Hai bước **CLAY** và **MIST** là trọng tâm ưu tiên ở mức **CAO NHẤT** (có **Cổng duyệt #2 — CLAY + MIST Gate** bắt buộc trước khi sang **RAW** và **COMP**).

---

## Tổng quan 4 bước & Vai trò từng Pass

| Bước | Pass | Mục tiêu cốt lõi | Trọng tâm kiểm định | Đầu ra (`01_Projects\<tên>\renders\`) |
| :-: | :--- | :--- | :--- | :--- |
| **1** | **CLAY** *(Ưu tiên CAO NHẤT)* | Định hình khối thuần túy, mật độ chi tiết 3 tầng (Macro/Meso/Micro), tỷ lệ thật & cấu trúc sáng–tối không bị texture đánh lừa | Silhouette sắc nét, đường dẫn mắt, Scale Cues, AO khe hở, grounding `0.0mm` | `01_clay.png` |
| **2** | **MIST** *(Ưu tiên CAO NHẤT)* | Xây dựng & kiểm chứng **thang chiều sâu 4–5 bậc** tách bạch hoàn toàn từng lớp không gian | Phân tách `0.0` (đen) → xám nhiều tầng → `1.0` (trắng), không dính lớp, không tường cụt | `02_mist.png` |
| **3** | **RAW** | Render thô PBR + Ánh sáng Max Hay sạch, tự đứng vững 85–90% trước khi hậu kỳ | Vật liệu tả thực, ánh sáng 1 Key Light có bóng đổ sạch, tách đủ Render Passes | `03_raw.png` |
| **4** | **COMP** | Hoàn thiện khí quyển, mây/sương cục bộ, ánh sáng & màu sắc điện ảnh **100% phi phá hủy trong Blender** | Mist-driven haze & desaturation, Fog Cards/VDB wisps, Glare/Bloom, Color Grading, giữ khả năng quay video 3D | `04_comp.png` + `00_breakdown_4pass.png` (2×2) |

---

## Bước 1 — CLAY Mastery (Định hình khối & Mật độ chi tiết tối đa)

### 1.1. Tại sao CLAY phải đạt điểm tối đa trước khi tô màu?
- Khi bỏ toàn bộ màu sắc và texture, mắt người và AI không còn bị đánh lừa bởi màu đẹp hay hiệu ứng glow — mọi lỗi về **khối thô (primitive), tỷ lệ sai, bố cục phẳng, đường chân trời gãy, khoảng trống vô nghĩa, hay silhouette dính chùm** lập tức hiện nguyên hình.
- Một bức CLAY xuất sắc tự nó đã trông như một tác phẩm điêu khắc điện ảnh rõ xa–gần, rõ ánh sáng và đầy sức sống.

### 1.2. Nguồn hình học ưu tiên & Chuẩn 3 tầng chi tiết (Macro → Meso → Micro)
- **Ưu tiên nguồn lưới trước khi nghĩ tới tự nặn (Rule #1):** Để ảnh CLAY sắc nét, giàu tạo hình thực tế và không bị khối thô, luôn ưu tiên **tái sử dụng model high-poly trong `Model\` → tải model ngoài → kitbash ghép nhiều model sẵn có lại với nhau**; tự nặn chỉ là phương án cuối cùng bất đắc dĩ (và nếu buộc phải nặn, phải đầu tư cao độ vào tạo hình giải phẫu/kiến trúc sắc nét, không khối thô sơ).
1. **Macro (Khối lớn — 60–70% ấn tượng đầu tiên):**
   - Địa hình chính (vách núi, hẻm sông, đồi, khối kiến trúc lớn) phải có hình khối bất đối xứng tự nhiên, góc gãy sắc nét, phân bố nặng–nhẹ theo quy tắc 1/3 hoặc đối xứng động (leading corridor).
   - Cấm để khối hộp/mặt phẳng lớn trơn tru thiếu biến dạng.
2. **Meso (Cấu trúc trung bình — 20–30%, Chuẩn ArchViz & Structural Integrity):**
   - Công trình Hero (đình, nhà, cầu, cổng, vòm bê tông), bậc thang uốn lượn bám địa hình (và **bậc thang chìm mờ dưới làn nước khúc xạ** khi đi xuống hồ/sông), đá tảng xếp tầng, cụm thân cây/tán chính, lan can, thuyền lớn.
   - **Tính hợp lý kết cấu bê tông quy mô lớn:** Bê tông cỡ lớn ngoài đời không đúc liền nhẵn mịn — bắt buộc có **formwork seams** (mạch ngừng cốp pha), **expansion joints** (khe co giãn), **tie-rod holes** (lỗ ty ren); công trình bỏ hoang bắt buộc có **concrete spalling** (vỡ lở mảng góc chịu lực lộ cốt thép gỉ — **exposed rebar**), và các tầng sàn nhà đổ nát phải có tường vỡ nội thất + đống xà bần/debris chất đống.
   - Mọi vật thể tiếp đất chuẩn **`0.0mm`** (grounding), có bevel/gờ cạnh để bắt ánh sáng rõ trên CLAY.
3. **Micro, Anti-Miniature Scale & Biological Continuity (10–15% tạo cảm giác "thật như ảnh"):**
   - **Scale Cues & Chống hiệu ứng thu nhỏ (Anti-Miniature Effect):** Luôn đối chiếu trực tiếp kích thước lá dương xỉ, tán cây, lá dây leo và texel density với **chiều cao nhân vật `1.75 m`** — lá/dây leo quá to sẽ lập tức biến công trình `30–40 m` thành sa bàn thu nhỏ!
   - **Liên kết sinh học & Tiểu tiết "đắt tiền" (`COL_VFX_Organic` — Rule #5):** Dây leo trên đỉnh vòm phải có thân gỗ/rễ chính leo dọc vết nứt kết cấu từ dưới lên (cấm dán cụm lá rời rạc); nhân vật đứng trên nước phải có tảng đá/bê tông vỡ chìm nửa nước + 1–2 vòng gợn sóng mảnh; dây cáp treo có độ chùng bất đối xứng + ngàm móc sắt gỉ 2 đầu + sợi mảnh đứt bay gió; đàn chim gom thành **1–2 cụm có hướng bay rõ** dẫn mắt về Hero (cấm rải đều kiểu confetti hay dính viền vòm/ngọn cây).

### 1.3. Kỹ thuật render CLAY chuẩn Cycles (BẢO TOÀN Alpha lá cây & Kính/Nước)
- **Bẫy kinh điển cần tránh:** Dùng `view_layer.material_override = MAT_Clay` thẳng lên toàn scene sẽ **phá hủy Alpha của lá cây/cỏ** (biến mọi tán cây thành cục hộp vuông xám đặc) và biến kính/nước thành bê tông đục!
- **Giải pháp chuẩn (Non-destructive Alpha-Preserving Clay):**
  - Tạo shader `MAT_Clay_Neutral`: `Principled BSDF` màu xám sáng trung tính (`#B8B8B8` / Linear `~0.48–0.55`), `Roughness = 0.65`, `Specular IOR Level = 0.35`, cắm node **`Ambient Occlusion`** (`Samples = 16`, `Distance = 1.5–4.0m` tùy quy mô cảnh, qua `Color Ramp` nhẹ) nhân `Multiply` vào `Base Color` để làm nổi bật tức thì mọi khe đá, bậc thang và kẽ tán cây.
  - Khi xuất `01_clay.png`, dùng script Python hoán đổi tạm phi phá hủy (và khôi phục ngay sau khi render):
    - Vật liệu **đặc (opaque)** → thay bề mặt bằng `MAT_Clay_Neutral` (giữ nguyên `Normal/Bump` nếu là đá/gỗ có chi tiết bề mặt quan trọng).
    - Vật liệu **có Alpha/Cutout (lá cây, cỏ, hoa, cánh chim, nhân vật 2.5D)** → thay phần màu bằng `MAT_Clay_Neutral` **nhưng GIỮ NGUYÊN nhánh `Alpha` / `Transparent BSDF`** để từng chiếc lá cắt sắc nét. **Lưu ý quan trọng:** Phải ghi đè cả nhánh **`Subsurface` / `Translucent BSDF` / `Emission`** phụ sang xám trung tính để tán cây không bị lọt vết nâu/xanh trên `01_clay.png`!
    - Vật liệu **mặt nước / kính** → giữ phẳng mịn (Clay bóng nhẹ `Roughness 0.15–0.25` hoặc trong suốt) để vẫn đọc rõ dòng sông/cửa sổ trên ảnh CLAY.
  - Bật 1 Key Light chéo (theo Max Hay) + Sky fill mềm để đánh giá đồng thời **Value Structure** (cấu trúc sáng–tối) ngay trên ảnh CLAY.

### 1.4. Tiêu chí nghiệm thu CLAY & Kỷ luật Kitbash Hero (Phải đạt trước Cổng duyệt #2)
- [ ] Nhìn thumbnail nhỏ vẫn đọc rõ ngay **Hero**, **đường dẫn mắt (Leading Lines)** và **khối FG / MG / BG**.
- [ ] Đủ 3 tầng chi tiết **Macro / Meso / Micro**, không vùng trống phẳng hay cảm giác lắp ghép thô.
- [ ] **Kỷ luật Kitbash liền khối (Zero-Tear Rule):** Không cắt rời chi/vai/tay áo của scan gốc bằng bounding-box rồi vá bằng thẻ phẳng hay khối cầu hở (giữ liền khối gốc, chỉ nghiêng cả root hoặc uốn mềm Armature/Lattice). **Bắt buộc soi 3 góc cận cảnh Hero (Chính diện + Nghiêng trái 3/4 + Nghiêng phải 3/4)** và **tuyệt đối không để lỗi hở lưới cho Pha 5 che bằng rêu/dây leo**.
- [ ] Có **Scale Cues** thuyết phục (bậc thang, cửa, thuyền, chim, lan can...).
- [ ] Tán cây giữ sắc nét từng cụm lá trên CLAY (không khối vuông lỗi alpha, không loang màu nâu/xanh từ nhánh `Translucent`/`Subsurface`).
- [ ] AO khe đá/tiếp đất rõ nét, không vật nào bay lơ lửng (`0.0mm`), không còn thẻ nền vuông thừa (z-fighting quad) dưới chân nhân vật hay dây leo/cành cây lơ lửng giữa trời.

---

## Bước 2 — MIST Mastery (Kiến trúc Chiều sâu & Thang Độ Sâu 4–5 Bậc)

### 2.1. Mục tiêu tối thượng của bước MIST
- Ảnh `02_mist.png` **không chỉ là một pass phụ kỹ thuật** — nó là **bản chụp X-quang chiều sâu của toàn bộ scene**.
- Nếu ảnh MIST chỉ có 2–3 mảng màu bệt (hoặc cả cảnh đen thui / trắng xóa), cảnh 3D chắc chắn bị **phẳng** và **KHÔNG ĐƯỢC PHÉP** sang bước RAW — bắt buộc phải điều chỉnh **hình học 3D thực tế** (kéo giãn khoảng cách lớp, thêm lớp núi/kiến trúc đệm, bố trí chồng lấn trái–phải) rồi mới tinh chỉnh thông số Mist.

### 2.2. Thang Độ Sâu Chuẩn 5 Bậc (5-Tier Depth Ladder)
Phấn đấu để ảnh `02_mist.png` đọc rõ **tối thiểu 4–5 bậc xám tách bạch** (giống tranh cắt giấy/thủy mặc):

| Bậc | Lớp không gian | Dải giá trị Mist (`0.0 → 1.0`) | Vai trò thị giác bắt buộc |
| :-: | :--- | :---: | :--- |
| **1** | **FG Framing** *(Tiền cảnh ôm khung)* | **`0.00 – 0.15`** *(Đen tuyền / đen sâu)* | Khối đá, tán cây, lan can, vòm cửa ôm 2 góc bên/đáy khung tạo cửa sổ nhìn vào sâu; không che Hero, không tạo mảng cạnh cắt lửng (edge tangent) |
| **2** | **Near-MG** *(Đường dẫn & Scale Cue)* | **`0.16 – 0.28`** *(Xám rất đậm)* | Đường dẫn (cầu thang, lối đá, tảng bê tông vỡ dưới chân nhân vật, mảnh đá nước gần) |
| **3** | **Hero-MG** *(Tầng chủ thể chính — Ưu tiên Clarity)* | **`0.25 – 0.38`** *(Xám đậm rõ nét)* | Chủ thể Hero + khối đỡ Hero. **Luật vàng Clarity:** Hero phải giữ đủ trong (KHÔNG bị đẩy lên `0.45–0.55` ngang bằng vòm/kiến trúc sau nó!) để khi Compositor pha sương, **Hero sắc nét hơn hẳn hậu cảnh tối thiểu `+0.15` đến `+0.25` bậc**! |
| **4** | **MG-Back / Far-MG** *(Vòm phụ & Hậu cảnh trung)* | **`0.50 – 0.72`** *(Xám trung → xám sáng)* | Vòm bao, tòa nhà phế tích, các dãy núi/kiến trúc **chồng lấn đan xen trái–phải (overlapping planes)**, tách rõ khỏi Hero |
| **5** | **Far-BG / Horizon** *(Chân trời nhiều tầng)* | **`0.80 – 0.95`** *(Xám rất sáng — KHÔNG trắng rỗng `1.000`!)* | **Bắt buộc có 2–3 lớp silhouette cực mờ ở xa** (đồi thấp, cầu cạn đổ nát, cụm cao ốc hoang phế) phủ kín đường chân trời sau mặt nước & các khe hở (**chống Void Horizon / hiệu ứng sa bàn trôi nổi** theo Rule #4!). Giá trị `1.000` chỉ xuất hiện ở phần trời mở phía trên đỉnh núi/kiến trúc xa. |

> **Mẹo tăng chiều sâu cực mạnh từ cộng đồng 3D Artist:**
> - **Silhouette Punctuation:** Đặt các chi tiết nhỏ sắc nét (đàn chim bay, cành cây nhô ra, đèn lồng treo, cột mốc) **cắt ngang khoảng trống sáng** giữa hai lớp MIST để mắt định vị ngay khoảng không gian ở giữa.
> - **Overlapping Stagger (Xếp sole trái–phải):** Thay vì xếp 2 vách song song thẳng đuột, hãy đẩy các mũi đá/cột/nhà nhô ra so le (trái gần → phải trung → trái xa → phải rất xa) để tạo đường zic-zac chiều sâu hút mắt.

### 2.3. Kỹ thuật cấu hình MIST Pass chuẩn trong Blender Cycles
1. **Bật Pass & Hiển thị trực quan:**
   - `view_layer.use_pass_mist = True`
   - `camera.data.show_mist = True` (để đo đúng điểm bắt đầu và kết thúc Mist trên viewport 3D).
2. **Khóa Camera Clip gọn sát Scene:**
   - Không để mặc định `0.01m – 10000m` thừa thãi; đặt `clip_start` / `clip_end` ôm sát phạm vi cảnh thực tế để giữ độ mượt tối đa cho bản đồ độ sâu.
3. **Tinh chỉnh `world.mist_settings`:**
   - **`start`**: Đặt ngay mép hoặc ngay sau lớp FG gần nhất để FG giữ màu đen tuyền (`0.00–0.15`), không bị bạc sương.
   - **`depth`**: Bằng đúng khoảng cách từ `start` tới lớp kiến trúc/núi xa nhất (trước bầu trời) để dải xám trải trọn `0.0 → 1.0`.
   - **`falloff`**:
     - **`INVERSE_QUADRATIC`** *(rất hiệu quả cho ngoại cảnh sâu `> 150–250 m`)*: công thức $\sqrt{u}$ trải đều cả 5 bậc (`FG 0.00–0.15` → `Near-MG 0.18–0.35` → `Hero 0.35–0.55` → `Far-MG 0.58–0.80` → `Far-BG 0.80–0.94`) trên toàn bộ 10 dải histogram thay vì dồn tối vùng gần–Hero.
     - **`QUADRATIC`**: công thức $u^2$ cho độ trong cực cao ở vùng gần, nhưng dễ nén FG–Hero xuống `0.00–0.07` nếu `depth` lớn (`> 200 m`) — luôn đo histogram kiểm chứng thực tế!
     - **`LINEAR`**: dùng cho nội thất, hành lang hẹp hoặc khi cần chuyển bậc đều nhau giữa các lớp gần.
4. **Bảo toàn Alpha & Kiểm định định lượng `02_mist.png` (Bắt buộc trước Cổng duyệt #2):**
   - Đặt Cycles `max_bounces` → **`transparent_max_bounces = 16`** (hoặc `24–32` với rừng tán dày) để tia Mist đi xuyên chính xác qua các lớp lá Alpha-cutout, không tạo mảng đen hay khung chữ nhật rác.
   - Chạy kiểm tra định lượng nhanh trên `02_mist.png`: (a) **Flood-fill kiểm tra `0` pixel lọt trời (`> 0.60`)** bên trong silhouette Hero (bắt mọi lỗ hở kitbash tức thì); (b) Kiểm tra **tỉ lệ pixel `1.000` trắng rỗng** và đường chân trời sau mặt nước/khe hở đảm bảo có lớp núi/kiến trúc `0.78–0.94` (không vi phạm Rule #4); (c) Xác nhận đủ 5 bậc xám tách bạch và mở xem trực tiếp bằng `read_file`.

---

## Bước 3 — RAW Mastery (Render thô PBR + Max Hay Lighting sạch)

Chỉ bắt đầu sau khi người dùng đã xác nhận **OK tại Cổng duyệt #2 (`CLAY + MIST Gate`)**.

1. **Vật liệu PBR Đa Tầng đạt chuẩn cảm nhận (Cấm 1 chất liệu đơn điệu — Rule #5):**
   - Khôi phục toàn bộ PBR đã duyệt và **tuyệt đối không phủ 1 chất liệu đồng nhất lên vật thể lớn hoặc Hero** (nhìn sẽ bị "tù", đơn điệu).
   - Bắt buộc tách đa material slot theo cấu trúc thật VÀ **pha trộn 2–4 bộ texture PBR** trên từng vật liệu chính qua các mask thực tế (`Ambient Occlusion` bụi/rêu khe, `Pointiness` mòn cạnh lồi, chiều cao `Z`/`Normal.Z` ẩm mốc chân tường & mặt trên, `Object Info → Random` biến thiên độ cũ giữa các công trình, đa tầng Macro+Micro Bump & tương phản Roughness ướt/nhám).
   - Giữ tỷ lệ màu vàng **`70–80% chủ đạo : ≤25% điểm nhấn`**. Nếu cần sinh thêm texture PBR khi Nano Banana quá tải (503) → chuyển qua **Antigravity Browser → Gemini Web** (Rule #7, dừng nếu quota ngày còn ≤ 50%).
2. **Ánh sáng theo Max Hay Playbook (`Memory/reference-lighting.md`):**
   - Pitch-black reset → 1 Key Light chéo tạo khối (cấm đặt sau lưng camera) → Shadow Blockers / 3D Vignette → Fake Bounce (tắt `MI / Volume / Glossy`) → Sky/HDRI khớp 100% hướng nắng.
   - **Tối ưu GPU RTX 3050 4 GB:** Trong bước RAW, **không bật `Volume Scatter` dày đặc toàn thế giới** (vừa chậm vừa nhiễu nặng). Chỉ giữ 3D Volumetrics cục bộ khi cần **god-rays** xuyên khe nắng thật (`VOL_*Beam`, `Volume Bounces = 2`), còn toàn bộ sương chiều sâu quy mô lớn giao cho **Mist Pass + Fog Cards/VDB** ở bước COMP!
3. **Bật đủ Render Passes trong 1 lần render Cycles:**
   - Bật `Combined`, `Mist`, `AO`, `Emit` (và `Cryptomatte Object/Material` khi cần chỉnh cục bộ từng nhóm cây/Hero).
   - Lưu `03_raw.png` là ảnh **Combined thuần** (AgX, OpenImageDenoise, chưa bật các lớp COMP tăng cường) để làm mốc kiểm chứng ánh sáng & vật liệu gốc.

---

## Bước 4 — COMP Mastery (100% Blender 3D + Compositor Phi Phá Hủy)

Biến bản RAW thành ảnh điện ảnh hoàn chỉnh mà **giữ nguyên 100% khả năng quay video / di chuyển camera 3D**:

### 4.1. Lớp 3D Atmospheric Wisps (Fog Cards & VDB Cloud Wisps)
- Đặt các **Fog Cards** (tấm plane mỏng hướng camera mang ảnh mây/sương alpha vẽ bằng **Nano Banana** hoặc procedural noise có falloff biên tròn mượt về `0`) hoặc khối **VDB Cloud Wisps** nhẹ vào **đúng các khe tách tầng đã nhìn thấy trên ảnh MIST**:
  - Đặc biệt đặt 1 dải sương/mây mỏng **ngay sau lưng Hero** (tách hoàn toàn Hero khỏi vách núi/hậu cảnh phía sau) và vài dải sương thấp là là trên mặt nước/hẻm núi.
  - **Bắt buộc tắt `visible_shadow = False`** trên mọi Fog Card để không đổ bóng đen giả xuống cảnh!

### 4.2. Mạng Node Compositor Chuẩn Blender 5.3 (`scene.compositing_node_group`)
> **Quy tắc tách View Layer `VL_CleanPasses` (Bắt buộc khi scene có `COL_Volumetrics` / God-Rays):** Trong Cycles, các khối `Volume Scatter` cục bộ sẽ chặn ngẫu nhiên tia `Mist` gây **đốm nhiễu đen (speckles)** lên toàn bộ vùng tia nắng trong `04_comp.png`, còn pass `AO` trả `0.0` ở nền trời. Luôn tạo một View Layer phụ **`VL_CleanPasses`** (`samples = 16`, tắt `COL_Volumetrics`, `COL_FogCards`, `Assets_Source`) chỉ để xuất `Mist` + `AO` sạch 100% (kèm sky-mask `Mist < 0.992` và blur nhẹ `1.5 px` cho AO) nối vào `scene.compositing_node_group` — giữ trọn **100% khả năng quay video 3D**!

Xây dựng chuỗi xử lý sạch, phi phá hủy từ `CompositorNodeRLayers` (Combined chính) + `VL_CleanPasses` (`Mist`, `AO`):

1. **Atmospheric Perspective từ `Mist` Pass (Linh hồn chiều sâu):**
   - `Mist` → `Color Ramp` (khóa điểm đen để FG trong veo không đục, kéo điểm trắng kiểm soát cường độ mờ xa).
   - **Tách màu & Giảm bão hòa theo chiều sâu:**
     - Dùng `Mist (đã qua Ramp)` làm `Factor` của nhánh **Desaturation** (`Hue/Saturation/Value` giảm Saturation nhẹ `0.65–0.85` ở xa) + **Mist Color Tint** (`Mix` chế độ `Mix` hoặc `Screen` nhẹ ở `Fac 0.25–0.55` với màu khí quyển thật: xanh lam/cyan mát cho ban ngày, vàng cam dịu cho golden hour — **cấm dùng màu trắng thuần `#FFFFFF`**).
   - *(Lưu ý Skybox)* Nếu dùng HDRI trời có mây đẹp, loại trừ vùng nền trống (`Mist >= 0.995` hoặc mask `Alpha`) để sương Mist không làm bạc bầu trời.
2. **AO Subtle Contact Punch (Tùy chọn `8–15%`):**
   - `AO` pass → `Mix (Multiply, Fac = 0.08–0.15)` giúp ghim chặt bóng tiếp xúc ở khe đá, chân cột, tán cây mà không làm tối đục ảnh.
3. **Lighting Glow & Specular Bloom:**
   - `CompositorNodeGlare` (`Type = 'Fog Glow'`, `Threshold = 1.0–1.3`, `Strength = 0.20–0.35`, `Size = 7–8`) tạo quầng sáng nắng mượt trên mặt nước lấp lánh, đỉnh mái/viền rim-light và khe mây nắng.
4. **Cinematic Color Grading (`Color Balance` Lift/Gamma/Gain):**
   - Thêm sắc xanh/teal rất nhẹ vào vùng bóng (**Lift**), giữ trung tính sạch (**Gamma**), nâng ấm nắng tinh tế ở vùng sáng (**Gain**) — luôn kiểm soát dưới **`AgX - Base Contrast` / `Medium High Contrast`**, không bệt đen vùng tối.
5. **Optical Finishing tinh tế:**
   - Vignette mềm (`Ellipse Mask → Blur → Mix Multiply` rất nhẹ ở 4 góc, không làm tối quá tay).
   - `Lens Distortion` siêu nhẹ (`Dispersion = 0.002–0.004`) tạo cảm giác ống kính điện ảnh thật.

### 4.3. Tự động xuất đủ 4 Pass + Ảnh Breakdown 2×2
Mỗi khi hoàn tất scene, xuất đầy đủ vào `01_Projects\<tên>\renders\`:
1. `01_clay.png`
2. `02_mist.png`
3. `03_raw.png`
4. `04_comp.png` *(ảnh final chính thức)*
5. `00_breakdown_4pass.png` *(lưới 2×2: trên-trái `CLAY`, trên-phải `MIST`, dưới-trái `RAW`, dưới-phải `COMP`, kèm nhãn sạch ở góc dưới-trái từng ô để đối chiếu toàn trình & làm portfolio)*.
