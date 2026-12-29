# Chuẩn Quy Trình 4-Pass Chiều Sâu Tối Đa: CLAY → MIST → RAW → COMP

> **Triết lý cốt lõi:** Chất lượng hình khối và chiều sâu không gian phải đạt **100% sự thuyết phục trước khi tô màu hay bật hậu kỳ**. Hai bước **CLAY** và **MIST** là trọng tâm ưu tiên ở mức **CAO NHẤT** (có **Cổng duyệt #2 — CLAY + MIST Gate** bắt buộc trước khi sang **RAW** và **COMP**).

---

## Tổng quan 4 bước & Vai trò từng Pass

| Bước | Pass | Mục tiêu cốt lõi | Trọng tâm kiểm định | Đầu ra (`01_Projects\<tên>\renders\`) |
| :-: | :--- | :--- | :--- | :--- |
| **1** | **CLAY** *(Ưu tiên CAO NHẤT)* | Định hình khối thuần túy, mật độ chi tiết 3 tầng (Macro/Meso/Micro), tỷ lệ thật & cấu trúc sáng–tối không bị texture đánh lừa | Silhouette sắc nét, đường dẫn mắt, Scale Cues, AO khe hở, grounding `0.0mm` | `01_clay.png` |
| **2** | **MIST** *(Ưu tiên CAO NHẤT)* | Xây dựng & kiểm chứng **thang chiều sâu 4–5 bậc** tách bạch hoàn toàn từng lớp không gian | Phân tách `0.0` (đen) → xám nhiều tầng → `1.0` (trắng), không dính lớp, không tường cụt | `02_mist.png` |
| **3** | **RAW** | Render thô PBR + Ánh sáng thống nhất `v3.0` (`apply_unified_backlit_lighting`), tự đứng vững 85–90% trước khi hậu kỳ | Vật liệu tả thực, World xanh-ngọc sâu, Split `Key SPOT` vs `Back Haze + GOBO` + 3D `VOL_Atmosphere_Box`, tách đủ Render Passes | `03_raw.png` |
| **4** | **COMP** | Hoàn thiện khí quyển, mây/sương cục bộ, ánh sáng & màu sắc điện ảnh **100% phi phá hủy trong Blender** | Mist-driven haze & desaturation, Fog Cards/VDB wisps, Glare/Bloom, Color Grading, giữ khả năng quay video 3D | `04_comp.png` + `00_breakdown_4pass.png` (2×2) |

---

## Bước 1 — CLAY Mastery (Định hình khối & Mật độ chi tiết tối đa)

### 1.1. Tại sao CLAY phải đạt điểm tối đa trước khi tô màu?
- Khi bỏ toàn bộ màu sắc và texture, mắt người và AI không còn bị đánh lừa bởi màu đẹp hay hiệu ứng glow — mọi lỗi về **khối thô (primitive), tỷ lệ sai, bố cục phẳng, đường chân trời gãy, khoảng trống vô nghĩa, hay silhouette dính chùm** lập tức hiện nguyên hình.
- Một bức CLAY xuất sắc tự nó đã trông như một tác phẩm điêu khắc điện ảnh rõ xa–gần, rõ ánh sáng và đầy sức sống.

### 1.2. Tổ Hợp Kiến Trúc (Compound Assembly), Xếp Chồng Đa Lớp & Chuẩn 3 Tầng Chi Tiết (Macro → Meso → Micro)
- **Ưu tiên nguồn lưới trước khi nghĩ tới tự nặn (Rule #1):** Để ảnh CLAY sắc nét, giàu tạo hình thực tế và không bị khối thô, luôn ưu tiên **tái sử dụng model high-poly trong `Model\` → tải model ngoài → kitbash ghép nhiều model sẵn có lại với nhau**; tự nặn chỉ là phương án cuối cùng bất đắc dĩ (và nếu buộc phải nặn, phải đầu tư cao độ vào tạo hình giải phẫu/kiến trúc sắc nét, không khối thô sơ).
- **Bước 4A Bắt Buộc — Compound Architecture Kitbashing & Multi-Layer Depth Orchestration (Cấm "Single-Asset Placement"):**
  - **Tổ hợp kiến trúc đa model:** Không lấy 1 model đơn lẻ đặt thẳng vào scene cho khối Hero/MG chính (rất dễ đơn điệu, mỏng khối). Bắt buộc kết hợp **2–5 model/module khác nhau** (bệ đá + cột/vòm + cầu thang + mái + tường vỡ + tượng) để định hình nên kiến trúc/landmark mới độc bản, có nhịp điệu, hốc sáng tối (negative space) và chiều dày thực.
  - **Xếp chồng đa lớp & Điều phối khe sâu:** Trong mỗi tầng (đặc biệt MG & BG), xếp chồng **2–3 sub-layer so le trái–phải, cao–thấp** và **lồng khung trong khung (framing-within-framing)**, chủ động chừa khe không gian vật lý rõ giữa các tầng để `02_mist.png` tách bậc `≥ +0.15` và đặt vừa **2–4 Fog Cards** ở bước COMP.
  - **Tỷ lệ nhịp điệu khối (Big / Medium / Small Shapes):** Cân đối ~60% khối lớn định bố cục, ~30% khối trung tạo kiến trúc, ~10% chi tiết nhỏ/Scale Cues tạo sức sống.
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
  - Bật 1 Key Light chéo (cấm sau lưng camera) + Sky fill mềm để đánh giá đồng thời **Value Structure** (cấu trúc sáng–tối) ngay trên ảnh CLAY.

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
   - Đặt Cycles `max_bounces` → **`transparent_max_bounces >= 32`** (mức max quality) để tia Mist đi xuyên chính xác qua mọi tầng lá Alpha-cutout dày đặc, không tạo mảng đen hay khung chữ nhật rác.
   - Chạy kiểm tra định lượng nhanh trên `02_mist.png`: (a) **Flood-fill kiểm tra `0` pixel lọt trời (`> 0.60`)** bên trong silhouette Hero (bắt mọi lỗ hở kitbash tức thì); (b) Kiểm tra **tỉ lệ pixel `1.000` trắng rỗng** và đường chân trời sau mặt nước/khe hở đảm bảo có lớp núi/kiến trúc `0.78–0.94` (không vi phạm Rule #4); (c) Xác nhận đủ 5 bậc xám tách bạch và mở xem trực tiếp bằng `read_file`.

---

## Bước 3 — RAW Mastery (Render thô PBR + Ánh sáng thống nhất `v3.0`)

Chỉ bắt đầu sau khi người dùng đã xác nhận **OK tại Cổng duyệt #2 (`CLAY + MIST Gate`)**.

1. **Vật liệu PBR Đa Tầng đạt chuẩn cảm nhận (Cấm 1 chất liệu đơn điệu — Rule #5):**
   - Khôi phục toàn bộ PBR đã duyệt và **tuyệt đối không phủ 1 chất liệu đồng nhất lên vật thể lớn hoặc Hero** (nhìn sẽ bị "tù", đơn điệu).
   - Bắt buộc tách đa material slot theo cấu trúc thật VÀ **pha trộn 2–4 bộ texture PBR** trên từng vật liệu chính qua các mask thực tế (`Ambient Occlusion` bụi/rêu khe, `Pointiness` mòn cạnh lồi, chiều cao `Z`/`Normal.Z` ẩm mốc chân tường & mặt trên, `Object Info → Random` biến thiên độ cũ giữa các công trình, đa tầng Macro+Micro Bump & tương phản Roughness ướt/nhám).
   - Giữ tỷ lệ màu vàng **`70–80% chủ đạo : ≤25% điểm nhấn`**. Nếu cần sinh thêm texture PBR khi Nano Banana quá tải (503) → chuyển qua **Antigravity Browser → Gemini Web** (Rule #7, dừng nếu quota ngày còn ≤ 50%).
2. **Ánh sáng theo chuẩn thống nhất mới nhất (`Memory/reference-lighting.md v3.0`):**
   - Gọi **`apply_unified_backlit_lighting(scene, hero_loc=..., scene_scale=...)`** xóa đèn cũ và dựng đúng rig: World xanh-ngọc sâu `(0.12, 0.20, 0.24)×0.22` → `LGT_Key_DappledSun` (`SPOT 38°`, ấm-ngà, KHÔNG gobo) → `LGT_Back_HazeShaft` (`1.25×` Key + `GOBO_Canopy_Shafts` riêng) → `LGT_Bounce_Cool` (`0.273%` Key, tắt `Volume Scatter` / `Glossy`) → `VOL_Atmosphere_Box` (`Anisotropy 0.80`, `Volume Bounces = 8–16`, `volume_biased = False`) → lá tối tiền cảnh `DoF f/1.6` + `configure_cycles_max_quality`.
   - **Chống sương kép (`No Double Fog`):** Khi scene đang dùng `VOL_Atmosphere_Box` 3D cho god-rays & chiều sâu, **tắt `ENABLE_MIST = 0` (`MIST_STRENGTH = 0.0`)** ở `COMP_04` để bóng tối giữ độ sâu xanh-ngọc lục bảo (`p90/p10 ~80×–130×`). Chỉ bật `ENABLE_MIST = 1` cho ngoại cảnh rộng không dùng 3D volume box.
3. **Bật đủ Render Passes trong 1 lần render Cycles:**
   - Bật `Combined`, `Mist`, `AO`, `Emit` (và `Cryptomatte Object/Material` khi cần chỉnh cục bộ từng nhóm cây/Hero).
   - Lưu `03_raw.png` là ảnh **Combined thuần** (AgX, OpenImageDenoise, chưa bật các lớp COMP tăng cường) để làm mốc kiểm chứng ánh sáng & vật liệu gốc.

---

## Bước 4 — COMP Mastery (`COMP_04_ATMOSPHERIC_MASTER` — 100% Blender 3D + Compositor Phi Phá Hủy)

Biến bản RAW thành ảnh điện ảnh hoàn chỉnh mà **giữ nguyên 100% khả năng quay video / di chuyển camera 3D**, không dùng hậu kỳ ngoài Blender và **không dùng Compositor để che giấu lỗi 3D Render**:

### 4.1. View Layer Dữ Liệu Sạch (`VL_CleanPasses`)
Bắt buộc tạo View Layer phụ đặt tên chính xác **`VL_CleanPasses`** độc lập với Volumetrics của Main View Layer:
- **Samples:** `32–64 spp` (kiểm tra denoising riêng từng pass, cực sắc nét không rung viền lá).
- **Passes bắt buộc:** `Mist Pass` (`use_pass_mist = True`), `AO Pass` (`use_pass_ambient_occlusion = True`) và **Sky Mask độc lập** (bật `film_transparent = True` lấy `1 - Alpha`, hoặc `Environment` pass — **tuyệt đối không dùng Mist đơn thuần làm Sky Mask** vì Mist đo khoảng cách chứ không phân loại bầu trời).
- **Collection Exclusion (chỉ exclude trong `VL_CleanPasses`, không xóa khỏi Scene):** `COL_Volumetrics`, `COL_FogCards`, `Assets_Source` (và VDB Cloud Wisps nếu có).
- Kiểm tra `Mist` chuyển tiếp mượt & `AO` không black clipping/noise trước khi nối vào Compositor.

### 4.2. Atmospheric Elements (`COL_FogCards` — 2–4 Khe Phân Tầng Theo MIST)
Đặt **Fog Cards** (hoặc VDB Cloud Wisps) trong `COL_FogCards` vào đúng **2–4 khe tách tầng** xác định từ `02_mist.png` (không phủ đồng đều toàn scene):
- **Gap 01:** Tạo lớp sương phân tách tiền cảnh (FG).
- **Gap 02:** Tách chủ thể Hero khỏi trung cảnh ngay sau lưng.
- **Gap 03:** Tăng chiều sâu giữa các tầng hậu cảnh (MG-Back / Far-MG).
- **Gap 04:** Bổ sung lớp khí quyển xa nếu cần.
- **Kỹ thuật bắt buộc:** `visible_shadow = False` trên mọi Fog Card; density đủ thấp giữ độ trong hình ảnh; anisotropy khớp hướng sáng chính; không lộ mép mặt phẳng hay tạo vùng trắng giả che lỗi ánh sáng.

### 4.3. Kiến Trúc 6 Module Compositor Blender 5.3 (`COMP_04_ATMOSPHERIC_MASTER`)
Tất cả dựng trong `scene.compositing_node_group` (Blender 5.3 API, tạo Node Group bằng `bpy.data.node_groups.new(name, 'CompositorNodeTree')` và khai báo socket bằng `ng.interface.new_socket(...)`) gồm **6 module rõ ràng**:

1. **`GRP_01_MIST_GRADING` (Atmospheric Depth):**
   - Dùng `Mist` từ `VL_CleanPasses` điều khiển độ mờ xa, giảm nhẹ tương phản & saturation hậu cảnh có kiểm soát, giữ nguyên độ nét tiền cảnh và silhouette Hero.
   - Bảng màu khí quyển khởi điểm (tùy chỉnh theo môi trường & hướng sáng, **cấm `#FFFFFF`**): **Neutral Mist `#A9B9B5`** | **Cool Mist `#91A5B5`** | **Warm Mist `#B9AD98`**. Không color banding.
2. **`GRP_02_SKY_MASK` (Tách bầu trời độc lập khỏi AO):**
   - Tách sky region từ `Alpha` / `Environment` pass độc lập với Mist, làm mềm biên bằng `SKY_MASK_FEATHER` (`0.5–1.5 px`) để bầu trời có **`Sky Influence = 0%`** (không bị AO multiply tối), giữ nguyên AO tự nhiên trên địa hình/kiến trúc.
3. **`GRP_03_AO_INTEGRATION` (Kiểm soát Ambient Occlusion):**
   - `AO` (đã qua Sky Mask) nhân `Multiply` với `AO_STRENGTH` khởi điểm **`8–15%`** (mặc định **`10%`**), `Black Clipping = Disabled`, chuyển biên mềm, không tạo viền đen quanh vật thể.
4. **`GRP_04_ATMOSPHERIC_GLOW` (Streaks, Fog Glow, Sun-Wash Blur & `SCREEN` Bokeh Flare):**
   - `CompositorNodeGlare` (`Type = 'Streaks'`, `Quality = 'High'`, `Streaks Angle = -0.35`, `Threshold = 1.45`, `Strength = 0.22`) → `Fog Glow` (`Quality = 'High'`, `Threshold = 1.25`, `Strength = 0.22`) → **Anisotropic Sun-Wash Blur** có mask góc đón nắng (`ENABLE_STREAKS`, `STREAKS_STRENGTH`, `ENABLE_DIR_BLUR`) → **Subtle `SCREEN` Bokeh Lens Flare Orbs + veil góc nắng** (`ENABLE_FLARE`, `FLARE_STRENGTH`, chạy TRƯỚC Color Filter để hòa grade cuối) — **giữ Hero nét căng**.
   - **Speckles Prevention bắt buộc trước khi vào Glare:** Tăng Cycles samples (`512+ spp`, `volume_biased = False` unbiased, `volume_bounces = 8–16`) — **cấm dùng Blur/Glare mạnh để che speckles hay thay thế god-rays 3D thật**.
5. **`GRP_05_COLOR_BALANCE` (Cinematic Color Filter & Management):**
   - `Bright/Contrast` + `Lift / Gamma / Gain` giữ Shadows xanh-ngọc sâu sạch (mặc định `cinematic_backlit`: `Lift=(0.985, 1.000, 1.008)`, `Gamma=(1.000, 1.002, 0.998)`, `Gain=(1.045, 1.018, 0.962)`, `Contrast=3.0`, `Bright=-0.5`), dưới **`AgX - Base Contrast`**. **Cấm vintage, cấm film grain, cấm washed-out.**
6. **`GRP_06_VIGNETTE_OUTPUT` (Optional Framing — Mặc định Tắt):**
   - **Mặc định `ENABLE_VIGNETTE = 0`** (ưu tiên lá tối tiền cảnh `DoF f/1.6` / 3D shadow blocker). **KHÔNG film grain, KHÔNG chromatic aberration / lens dispersion.**

> **Ngoại lệ Isometric Diorama:** Với scene dạng sa bàn/diorama cô lập (như `18_YinYang_Demon_Arena_Diorama`), nền trắng `1.000` bao quanh khối diorama trên `02_mist.png` là hợp lệ.
>
> **Triển khai tự động:** Dùng `scripts/blender_4pass_helpers.py` (`apply_unified_backlit_lighting` + `setup_comp_04_master(scene)` mặc định `preset="cinematic_backlit"` dựng đủ 6 Node Group `GRP_01..GRP_06` + **19 socket thật**; `apply_clay_override_context` đệ quy xuyên `ShaderNodeGroup`; `compose_breakdown_2x2` hỗ trợ nhãn cả trên Pillow lẫn `numpy`).

### 4.4. Bảng Điều Khiển Phi Phá Hủy Tập Trung (19 Controls Thật — Cấm Dummy Socket)
Mọi tham số phải nối trực tiếp vào node hoạt động thật:
- **Thông số chỉnh (12):** `MIST_STRENGTH`, `MIST_COLOR`, `MIST_SATURATION`, `AO_STRENGTH`, `SKY_MASK_FEATHER`, `GLOW_STRENGTH`, `GLOW_THRESHOLD`, `STREAKS_STRENGTH`, `FLARE_STRENGTH`, `CONTRAST`, `COLOR_BALANCE`, `VIGNETTE_STRENGTH`.
- **Công tắc bật/tắt độc lập (7):** `ENABLE_MIST`, `ENABLE_AO`, `ENABLE_GLOW`, `ENABLE_STREAKS`, `ENABLE_DIR_BLUR`, `ENABLE_FLARE`, `ENABLE_VIGNETTE`.

### 4.5. Tiêu Chuẩn Nghiệm Thu 4 Nhóm & Đầu Ra Bắt Buộc
Kiểm định ở độ phân giải cuối trước khi xuất: **(A) Image Quality** (0 speckles, 0 vỡ hạt volumetric, 0 Mist banding, 0 viền đen/cháy highlight/black clipping), **(B) Atmospheric Quality** (phân tầng rõ, Mist màu thật, Fog Cards hòa nhập, không trắng đục), **(C) Color Quality** (nhất quán, không oversaturation/vintage/washed-out), **(D) Technical Quality** (6 module bật/tắt được, không đứt link, không lỗi Python API).

Xuất đầy đủ vào `01_Projects\<tên>\renders\`:
1. `01_clay.png`
2. `02_mist.png`
3. `03_raw.png`
4. `04_comp.png` *(ảnh final chính thức)*
5. `00_breakdown_4pass.png` *(lưới 2×2: `CLAY | MIST | RAW | COMP`)*
- *(Tùy chọn cho dự án production cần re-grade)*: `renders/passes/` (`clean_mist.exr`, `clean_ao.exr`, `sky_mask.exr`) + `04_comp_validation.txt`. File `.blend` chính lưu đủ `VL_CleanPasses` + `COMP_04_ATMOSPHERIC_MASTER` + 6 `GRP_*` sau khi `purge_orphans`.
