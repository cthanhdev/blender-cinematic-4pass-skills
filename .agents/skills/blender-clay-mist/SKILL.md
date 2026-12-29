---
name: blender-clay-mist
description: >-
  Chuyên sâu quy trình 4-Pass (CLAY → MIST → RAW → COMP) với trọng tâm CAO NHẤT vào
  CLAY (định hình khối, mật độ chi tiết Macro/Meso/Micro, AO, Alpha-preserving Clay)
  và MIST (thang chiều sâu 4–5 bậc, tách lớp silhouette, chống lỗi Alpha lá cây),
  cùng hệ thống COMP phi phá hủy trên Blender 5.3 Compositor và tự động ghép ảnh
  Breakdown 2×2. Kích hoạt ở Pha 3–4 (trước Cổng duyệt #2 CLAY + MIST Gate), Pha 5
  (COMP từ Mist Pass + Fog Cards) và Pha 7 (xuất đủ 4 pass + Breakdown 2×2).
---

# Blender CLAY & MIST Mastery — Quy Trình 4-Pass Chiều Sâu Tối Đa

> **Tài liệu nền bắt buộc:** Đọc kèm `Memory/rules.md` (**Rule #4, #5, #6**) và `Memory/reference-4pass.md`.
> **Mục tiêu tối thượng:** Tập trung nguồn lực ở mức **CAO NHẤT** cho 2 bước **CLAY** và **MIST** để hình khối, chi tiết và chiều sâu đạt đỉnh trước khi bước vào vật liệu/ánh sáng (**RAW**) và hậu kỳ (**COMP**).

---

## Phần 1 — Bước CLAY (Tổ Hợp Kiến Trúc, Xếp Chồng Đa Lớp, Mật Độ & Value Structure)

### 1.1. Bước 4A Bắt Buộc — Compound Architecture Kitbashing & Multi-Layer Depth Orchestration
Trước khi xuất `01_clay.png`, **tuyệt đối KHÔNG chỉ lấy model đơn lẻ rồi sắp chỗ ("place-and-done")** — cách làm đó khiến bố cục mỏng và đơn điệu:
- **Tổ hợp kiến trúc đa model & Trộn lớp bề mặt 3D (`scripts/blender_model_mixer.py`):**
  - Với mỗi công trình Hero hoặc cụm Midground chính, kết hợp **2–5 model/module khác nhau** (bệ đá + cột/vòm + cầu thang + mái + tường vỡ + tượng) để tạo kiến trúc độc bản có độ dày khối thực và ghi `Named Attribute` (`mask_seam`, `mask_moss`) tại khe nối qua `add_proximity_seam_mask`.
  - Với thảm thực vật / mặt đất từ nhiều file `.blend`/`.glb` (hoa + cỏ + lá rụng + đá sỏi), **trộn chúng thành MỘT lớp phủ bề mặt 3D đa tầng** bằng `mix_models_as_surface_layer` (`NG_Composite_Surface_Mix`) thay vì đặt từng cụm rời.
- **Thêm khớp & biến dạng phi tuyến thay vì chỉ xoay X/Y/Z (`scripts/blender_model_articulation.py`):**
  - Bẻ góc nhiều khớp cho thân cây/cành, rễ, dây leo, cờ, đuôi/cổ tượng bằng `add_joint_chain_rig` + `pose_joint_chain` (`Armature` nhiều đốt + smooth weights); uốn mềm mái/tường/tượng bằng `add_lattice_deform` (`Lattice` FFD); uốn cầu/tường/rễ theo địa hình bằng `deform_along_curve`; tạo dáng đá khác biệt thật giữa các bản sao bằng `add_rock_shape_variation` (`World DISPLACE`).
- **Độ sai lệch tự nhiên (`apply_organic_variance`):** Đá phải có cục cao–cục thấp, chôn chân `15–45%`, nghiêng đa hướng theo nhịp cụm Big–Med–Small; kiến trúc cổ có độ lún/nghiêng tinh tế; mọi object bám đất bằng `ground_object_raycast` và `apply_scale_all_visible`.
- **Xếp chồng đa lớp & Điều phối khe sâu (Multi-Layer Stacking):** Trong từng tầng (đặc biệt MG & BG), xếp chồng **2–3 sub-layer so le trái–phải, cao–thấp (overlapping planes)** và **lồng khung trong khung (framing-within-framing)**; chủ động chừa **khe không gian vật lý rõ rệt** giữa các lớp để `02_mist.png` tách bậc `≥ +0.15` và đặt vừa **2–4 Fog Cards** ở bước COMP.
- **Tỷ lệ nhịp điệu khối (Silhouette Rhythm):** Đảm bảo tỷ lệ Big (~60%) / Medium (~30%) / Small (~10%) đọc rõ ngay ở kích thước thumbnail.

### 1.2. Checklist nguồn hình học, Extension đã cài & tối ưu hình khối trước khi chụp `01_clay.png`
0. **Ưu tiên nguồn hình học thật trước khi tự nặn (Rule #1) & tận dụng Extension có sẵn (Rule #10):** Tái sử dụng model high-poly sẵn có trong `Model\` → tải ngoài → **kitbash ghép nhiều model sẵn có lại với nhau** để bản thân lưới CLAY đạt độ sắc nét tạo hình cao nhất. Khi dựng địa hình/chân trời, kiến trúc phụ, hữu cơ hoặc xử lý lưới kitbash, **ưu tiên gọi trực tiếp các extension đã cài sẵn trên Blender 5.3.1**:
   - **`A.N.T.Landscape`** (`antlandscape`): Dựng địa hình Macro & 2–3 lớp núi/đồi viễn cảnh **Bậc 4–5 Horizon** chống nền trắng rỗng (Rule #4).
   - **`Archimesh`** + **`Extra Mesh Objects`** (`Rock Generator`): Blockout cột/vòm/cầu thang đúng tỷ lệ `1.75 m` và sinh đá tảng FG / đá chìm mặt nước (`Waterline Contact`).
   - **`Bagapie`** (`Bagapie` Geo-Nodes): Scatter đá vụn/thảm cỏ và tạo **dây leo bám kết cấu (Ivy)** cho `COL_VFX_Organic`.
   - **`Sapling Tree Gen`** (`sapling_tree_gen`): Sinh nhanh cây/cành/rễ Framing đặc thù khi thư viện local không có dáng phù hợp.
   - **`Bool Tool` + `LoopTools` + `EdgeFlow`**: Cắt ghép Boolean phi phá hủy, bridge & làm mượt topology khi kitbash nhiều model (giữ **Zero-Tear Rule**).
1. **Đủ 3 tầng chi tiết hình học (Chuẩn ArchViz & Anti-Miniature):**
   - **Macro:** Địa hình lớn, hẻm núi/kiến trúc chính bất đối xứng tự nhiên, đường dẫn mắt (leading lines) rõ ràng, **không tạo edge tangent** (cấm cắt lửng lơ mảng nhà/ban công hiện đại sát mép khung).
   - **Meso (Structural Integrity):** Hero + kết cấu phụ (bậc thang có bậc chìm mờ dưới nước khúc xạ, lan can, mái, vách gãy, cụm cây chính), mọi cạnh cứng có bevel hợp lý, **grounding `0.0mm`**. Bê tông quy mô lớn phải có **formwork seams** (mạch ngừng cốp pha), **expansion joints** (khe co giãn), **tie-rod holes** (lỗ ty ren), và **concrete spalling lộ cốt thép gỉ (exposed rebar)**; sàn nhà đổ nát phải có tường vỡ nội thất & đống xà bần trên từng tầng.
   - **Micro, Anti-Miniature & Biological Continuity:** Khóa kích thước lá dương xỉ/cây/dây leo theo chiều cao nhân vật `1.75 m` (chống hiệu ứng mô hình thu nhỏ); dây leo trên cao phải có thân/rễ bám dọc vết nứt từ dưới lên; nhân vật đứng trên nước có tảng đá/bê tông vỡ chìm nửa nước; dây cáp treo chùng bất đối xứng + ngàm móc sắt gỉ 2 đầu + sợi mảnh đứt bay gió; đàn chim gom **1–2 cụm có hướng bay rõ** dẫn mắt về Hero (cấm rải confetti hay dính viền vòm/ngọn cây).
2. **Thiết lập ánh sáng đánh giá CLAY:**
   - Dùng 1 đèn Key Light chéo (cấm sau lưng camera) + Sky fill mềm trung tính để nhìn ngay khả năng phân tách sáng–tối (Value Structure) trên nền trắng xám.

### 1.3. Script mẫu Render CLAY bảo toàn Alpha lá cây & Nước/Kính (Blender 5.3)
> **Cấm** dùng `view_layer.material_override` thô khi scene có lá cây/cỏ Alpha hoặc kính/nước (sẽ biến tán cây thành khối hộp vuông). Dùng hoán đổi phi phá hủy tạm thời rồi khôi phục ngay sau khi render:

```python
import bpy

def get_or_create_clay_mat(name="MAT_Clay_Neutral", ao_dist=2.5):
    mat = bpy.data.materials.get(name)
    if mat:
        return mat
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = 0.65
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.35

    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 16
    ao.inputs["Distance"].default_value = ao_dist
    ao.inputs["Color"].default_value = (0.52, 0.52, 0.52, 1.0)

    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.15
    ramp.color_ramp.elements[0].color = (0.18, 0.18, 0.18, 1.0)
    ramp.color_ramp.elements[1].position = 0.90
    ramp.color_ramp.elements[1].color = (0.58, 0.58, 0.58, 1.0)

    nt.links.new(ao.outputs["AO"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat
```

**Quy tắc xử lý từng loại vật liệu khi tạo bản CLAY tạm:**
- **Vật liệu đặc (đá, đất, gỗ, bê tông, mái):** Hoán đổi sang `MAT_Clay_Neutral` (tùy chọn giữ `Normal` socket nếu micro-bump quan trọng).
- **Vật liệu có Alpha/Cutout (lá cây, cỏ, hoa, cánh chim, 2.5D):** Tạo bản clone tạm thay nhánh màu sang `MAT_Clay_Neutral` **nhưng nối giữ nguyên socket `Alpha` / `Transparent BSDF`** để giữ sạch silhouette từng chiếc lá! **BẮT BUỘC ghi đè cả nhánh `Subsurface` / `Translucent BSDF` / `Emission` phụ sang xám trung tính** để tán cây không bị loang vệt nâu/xanh trên `01_clay.png`.
- **Mặt nước / kính:** Chuyển sang `MAT_Clay_Water` (xám sáng phẳng `Roughness = 0.18–0.25`) hoặc giữ trong suốt để đọc rõ dòng sông / cửa sổ.
- **Kỷ luật Kitbash Hero trước Cổng duyệt #2 (Zero-Tear Rule):** Tuyệt đối không cắt rời chi/vai của model scan bằng bounding-box rồi vá bằng thẻ phẳng hay khối cầu hở (giữ nguyên cấu trúc liền khối gốc, nghiêng cả root hoặc uốn mềm Armature/Lattice). Bắt buộc render **3 góc cận cảnh Hero (chính diện + nghiêng trái 3/4 + nghiêng phải 3/4)** để kiểm tra khe hở — **cấm đẩy lỗi hở lưới sang Pha 5 để che bằng rêu/dây leo**.
- **Luôn lưu snapshot ánh xạ `{obj: [orig_mats]}`** và khôi phục 100% vật liệu gốc ngay trong khối `try ... finally` (hoặc render bản CLAY trên file `.blend` bản sao tạm `*_clay_tmp.blend` để tuyệt đối không chạm vào file gốc!).

---

## Phần 2 — Bước MIST (Tối ưu Thang Chiều Sâu 4–5 Bậc)

### 2.1. Công thức thiết lập MIST Pass chuẩn Cycles
1. Đo khoảng cách từ `CAM_*` tới các tầng:
   - `d_fg`: khoảng cách tới lớp **FG Framing** gần nhất
   - `d_hero`: khoảng cách tới **Hero-MG**
   - `d_far`: khoảng cách tới lớp **BG / núi xa nhất** (trước bầu trời)
2. Cấu hình trong Blender:
   ```python
   scene = bpy.context.scene
   cam = scene.camera
   vl = bpy.context.view_layer

   vl.use_pass_mist = True
   cam.data.show_mist = True
   # Khóa clip sát scene để giữ độ mượt dải độ sâu
   cam.data.clip_start = max(0.1, d_fg * 0.25)
   cam.data.clip_end = max(d_far * 1.5, 500.0)

   # Giữ sắc nét lá cây & chim bay xuyên qua nhiều lớp Alpha
   scene.cycles.transparent_max_bounces = max(32, scene.cycles.transparent_max_bounces)

   mist = scene.world.mist_settings
   mist.use_mist = True
   mist.start = d_fg * 0.85            # FG gần giữ đen tuyền 0.00–0.15
   mist.depth = max(1.0, d_far - mist.start)
   # Ngoại cảnh sâu >150-200m: kiểm chứng 'INVERSE_QUADRATIC' để trải đều 5 bậc
   # ('QUADRATIC' gốc dễ nén FG-Hero xuống <0.07; nội thất hẹp dùng 'LINEAR')
   mist.falloff = 'INVERSE_QUADRATIC' if d_far > 150.0 else 'QUADRATIC'
   ```
3. Xuất `02_mist.png` trực tiếp từ socket `Mist` của `CompositorNodeRLayers` (hoặc lưu qua `CompositorNodeOutputFile` để xuất **không cần qua Color Grading**).

### 2.2. Quy trình Tự Kiểm Định & Tinh Chỉnh MIST (Bắt buộc trước Cổng duyệt #2)
Mở `02_mist.png` bằng `read_file` kết hợp đo định lượng (histogram + flood-fill) và kiểm tra **6 câu hỏi sinh tử**:
1. **Có đủ ≥ 4–5 bậc xám tách Clarity cho Hero rõ ràng không?**
   - Bậc 1 (`0.00–0.15` đen tuyền): FG ôm viền trái/phải/đáy.
   - Bậc 2 (`0.16–0.28`): Near-MG đường dẫn & nhân vật Scale Cue.
   - Bậc 3 (`0.25–0.38`): **Hero-MG** — **giữ độ trong (clarity) riêng biệt, KHÔNG đẩy lên ngang bằng `0.50–0.70` với vòm/kiến trúc ngay sau nó!**
   - Bậc 4 (`0.50–0.72`): MG-Back / Far-MG (vòm bao, tòa nhà phế tích) xếp chồng sole trái–phải.
   - Bậc 5 (`0.80–0.95`): Far-BG Horizon — **2–3 lớp silhouette cực mờ ở xa (đồi thấp, cầu cạn đổ nát, cao ốc hoang phế) phủ kín đường chân trời** (chống Void Horizon / sa bàn trôi nổi).
2. **Hero có tách silhouette khỏi lớp ngay sau nó ít nhất `+0.15` bậc xám VÀ có `0` pixel lọt trời (`flood-fill > 0.60 == 0`) bên trong khối Hero không?**
   - Nếu Hero và vách sau cùng 1 sắc xám → **ĐẨY LÙI lớp sau xa hơn** hoặc **chèn khoảng trống/hẻm sâu**.
   - Nếu phát hiện bất kỳ pixel trắng lọt trời nào bên trong đầu/cổ/vai/nách Hero → **Auto-Fail, sửa lưới liền khối ngay lập tức**.
3. **Có bị tường phẳng HOẶC nền trắng rỗng (`#FFFFFF` / `1.000`) cắt cụt đường chân trời / hậu cảnh (Rule #4) không?**
   - **TUYỆT ĐỐI CẤM** để mặt nước, khe vòm hay hậu cảnh phía sau Hero rơi thẳng vào mảng trắng rỗng `1.000` mà thiếu dãy núi/đồi/kiến trúc xa! Phải bổ sung các lớp địa hình/skyline `0.78–0.94` liên tục dọc chân trời; giá trị `1.000` chỉ nằm ở phần trời mở phía trên đỉnh núi/công trình xa.
4. **Có dấu hiệu lỗi Alpha lá cây / chim bay không?**
   - Nếu thấy khối hộp mờ quanh tán cây → tăng `transparent_max_bounces` (`>= 32`) và kiểm tra shader lá dùng `Alpha` chuẩn.
5. **Histogram có trải đủ các bậc hay bị dồn tối (`QUADRATIC` quá sâu)?**
   - Kiểm tra 10 bin histogram trên `02_mist.png`; nếu FG–Hero dồn tối `< 0.15` thì chuyển `INVERSE_QUADRATIC` và điều chỉnh `start`/`depth`.
6. **Chỉnh hình học 3D trước, chỉnh `Start/Depth/Falloff` sau:**
   - Lặp tối đa 2–3 vòng nhỏ tới khi cả `01_clay.png` (kèm 3 góc cận cảnh Hero) VÀ `02_mist.png` đều sắc nét, kín khối, có đủ đường chân trời nhiều tầng → **DỪNG TẠI CỔNG DUYỆT #2 (`CLAY + MIST Gate`)** gửi song song 2 ảnh chờ người dùng xác nhận OK!

---

## Phần 3 — Bước COMP Production (`COMP_04_ATMOSPHERIC_MASTER` — 100% Blender 3D Non-Destructive)

Thực hiện ở **Pha 5** ngay sau khi đã có `03_raw.png` sạch (PBR + chuẩn ánh sáng thống nhất **`Memory/reference-lighting.md v3.0`** — `apply_unified_backlit_lighting`). **Nguyên tắc tối thượng:** Không dùng Compositor để che giấu lỗi 3D Render; giữ **100% khả năng quay video 3D**.

### 3.1. View Layer Dữ Liệu Sạch (`VL_CleanPasses`)
Bắt buộc tạo View Layer phụ đặt tên chính xác **`VL_CleanPasses`**:
- **Samples:** `32–64 spp` (kiểm tra denoising & black clipping riêng từng pass).
- **Passes bật:** `use_pass_mist = True`, `use_pass_ambient_occlusion = True`, và **Sky Mask độc lập** (bật `film_transparent = True` khi xuất pass sạch để lấy `1 - Alpha`, hoặc dùng `Environment` pass — **cấm dùng Mist đơn thuần làm Sky Mask**).
- **Collection Exclusion (chỉ exclude trong `VL_CleanPasses`, không xóa khỏi Scene):** `COL_Volumetrics`, `COL_FogCards`, `Assets_Source` (và VDB wisps).

### 3.2. Atmospheric Elements (`COL_FogCards` — 2–4 Khe Phân Tầng Theo MIST)
- Nhìn thẳng vào `02_mist.png` chọn đúng **2–4 khe tách tầng** (không phủ đồng đều toàn scene):
  - **Gap 01:** Phân tách tiền cảnh (FG).
  - **Gap 02:** Tách Hero khỏi trung cảnh ngay sau lưng.
  - **Gap 03:** Tăng chiều sâu giữa các tầng hậu cảnh (MG-Back / Far-MG).
  - **Gap 04:** Bổ sung lớp khí quyển xa nếu cần.
- **Kỹ thuật bắt buộc:** `obj.visible_shadow = False` trên mọi Fog Card; density đủ thấp giữ độ trong hình ảnh; anisotropy khớp hướng sáng chính; không lộ mặt phẳng hình học, không che silhouette Hero hay tạo vùng trắng giả.

### 3.3. Kiến Trúc 6 Module Compositor Blender 5.3 (`COMP_04_ATMOSPHERIC_MASTER`)
> **API Blender 5.3 bắt buộc:** Dựng trên `scene.compositing_node_group` (không dùng `scene.node_tree` đã bỏ). Tạo 6 Node Group bằng `bpy.data.node_groups.new(name, 'CompositorNodeTree')` và khai báo socket qua **`ng.interface.new_socket(...)`**.

1. **`GRP_01_MIST_GRADING` (Atmospheric Depth):**
   - Dùng `Mist` từ `VL_CleanPasses` điều khiển hòa trộn màu khí quyển + giảm nhẹ contrast & saturation vật xa có kiểm soát, giữ nguyên chi tiết FG và silhouette Hero.
   - Bảng màu khởi điểm (tùy chỉnh theo môi trường & hướng sáng, **cấm `#FFFFFF`**): **Neutral Mist `#A9B9B5`** | **Cool Mist `#91A5B5`** | **Warm Mist `#B9AD98`**. Không color banding.
2. **`GRP_02_SKY_MASK` (Tách bầu trời độc lập khỏi AO):**
   - Tách sky region độc lập với Mist Pass (`1 - Alpha` / `Environment` pass) + làm mềm biên qua `SKY_MASK_FEATHER` (`0.5–1.5 px`) để bầu trời có **`Sky Influence = 0%`** với AO, không tạo đường biên cứng giữa địa hình và trời.
3. **`GRP_03_AO_INTEGRATION` (Kiểm soát Ambient Occlusion):**
   - `AO` (đã qua Sky Mask) → `Mix (MULTIPLY)` với `AO_STRENGTH = 8–15%` (mặc định **`10%`**), `Black Clipping = Disabled`, chuyển biên mềm, không tạo viền đen quanh vật thể.
4. **`GRP_04_ATMOSPHERIC_GLOW` (Streaks, Fog Glow, Sun-Wash Blur & `SCREEN` Bokeh Flare):**
   - Mặc định **`preset="cinematic_backlit"`**: `Glare (Type='Streaks', Streaks Angle=-0.35, Threshold=1.45, Strength=0.22)` → `Fog Glow (Quality='High', Threshold=1.25, Strength=0.22)` → **Anisotropic Sun-Wash Blur** có mask góc đón nắng → **`SCREEN` bokeh lens flare orbs + sun veil** (`ENABLE_FLARE`, `FLARE_STRENGTH`, đặt TRƯỚC Color Filter!).
   - **Speckles Prevention trước khi vào Glare:** Tăng sampling (`512+ spp`, `volume_biased=False` unbiased, `volume_bounces=8–16`) — **cấm dùng Glare/Blur mạnh để che speckles**.
5. **`GRP_05_COLOR_BALANCE` (Cinematic Color Filter & Management):**
   - `Bright/Contrast` + `CompositorNodeColorBalance` (`Type='Lift/Gamma/Gain'`, lọc socket `type == 'RGBA'` — mặc định `cinematic_backlit`: `Lift=(0.985, 1.000, 1.008)`, `Gamma=(1.000, 1.002, 0.998)`, `Gain=(1.045, 1.018, 0.962)`, `Contrast=3.0`, `Bright=-0.5`) dưới `AgX - Base Contrast`. **Cấm vintage, cấm film grain, cấm washed-out.**
6. **`GRP_06_VIGNETTE_OUTPUT` (Optional Framing — Mặc định Tắt):**
   - **Mặc định `ENABLE_VIGNETTE = 0`** (ưu tiên lá tối tiền cảnh `DoF f/1.6` / 3D shadow blocker). **KHÔNG film grain, KHÔNG chromatic aberration.**

### 3.4. Bảng Điều Khiển Phi Phá Hủy Tập Trung (19 Controls Thật — Cấm Dummy Socket)
Mọi tham số phải nối trực tiếp vào node hoạt động thật (`scripts/blender_4pass_helpers.py → setup_comp_04_master(scene)` mặc định `preset="cinematic_backlit"`, `ENABLE_MIST=0` & `ENABLE_AO=0` khi dùng 3D `VOL_Atmosphere_Box`):
- **Thông số chỉnh (12):** `MIST_STRENGTH`, `MIST_COLOR`, `MIST_SATURATION`, `AO_STRENGTH`, `SKY_MASK_FEATHER`, `GLOW_STRENGTH`, `GLOW_THRESHOLD`, `STREAKS_STRENGTH`, `FLARE_STRENGTH`, `CONTRAST`, `COLOR_BALANCE`, `VIGNETTE_STRENGTH`.
- **Công tắc bật/tắt độc lập (7):** `ENABLE_MIST`, `ENABLE_AO`, `ENABLE_GLOW`, `ENABLE_STREAKS`, `ENABLE_DIR_BLUR`, `ENABLE_FLARE`, `ENABLE_VIGNETTE`.

### 3.5. Kiểm Định Chất Lượng 4 Nhóm (Output QC) Trước Khi Xuất `04_comp.png`
- **(A) Image Quality:** `0` speckles đen, `0` vỡ hạt volumetric, `0` Mist banding, `0` viền đen/cháy highlight/black clipping/mask artifact.
- **(B) Atmospheric Quality:** Phân tầng FG/MG/BG rõ, Mist màu tự nhiên, god-rays rõ không gắt, Fog Cards hòa nhập, không trắng đục.
- **(C) Color Quality:** Màu nhất quán, không oversaturation, không vintage, không washed-out, giữ chi tiết tối & highlight.
- **(D) Technical Quality:** 6 module bật/tắt độc lập, không đứt link, không lỗi Python API, render lại ổn định.

---

## Phần 4 — Tự Động Ghép Ảnh Breakdown 2×2 (`00_breakdown_4pass.png`) & Deliverables

Ở **Pha 7 (Final)**, sau khi đã có đủ 4 file cùng kích thước (`2.39:1`, ví dụ `1920×804`):
- `01_clay.png`
- `02_mist.png`
- `03_raw.png`
- `04_comp.png`

Chạy nhanh Python (`PIL/Pillow` hoặc `matplotlib`) ghép lưới **2×2** (`CLAY` trên-trái | `MIST` trên-phải | `RAW` dưới-trái | `COMP` dưới-phải), chèn nhãn chữ trắng sắc nét có bóng nền nhẹ ở góc dưới-trái mỗi ô (`CLAY`, `MIST`, `RAW`, `COMP`), lưu thành **`00_breakdown_4pass.png`** trong `01_Projects\<tên>\renders\` và mở xem bằng `read_file` để kiểm chứng toàn bộ 4 bước trước khi bàn giao!
*(Tùy chọn khi làm dự án production cần re-grade: xuất thêm `renders/passes/` gồm `clean_mist.exr`, `clean_ao.exr`, `sky_mask.exr` dạng EXR float và `04_comp_validation.txt`.)*
