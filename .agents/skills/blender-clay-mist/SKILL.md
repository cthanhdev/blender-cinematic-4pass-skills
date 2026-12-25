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

## Phần 1 — Bước CLAY (Kiểm chứng Hình khối, Mật độ & Value Structure)

### 1.1. Checklist nguồn hình học, Extension đã cài & tối ưu hình khối trước khi chụp `01_clay.png`
0. **Ưu tiên nguồn hình học thật trước khi tự nặn (Rule #1) & tận dụng Extension có sẵn (Rule #10):** Tái sử dụng model high-poly sẵn có trong `Model\` → tải ngoài → **kitbash ghép nhiều model sẵn có lại với nhau** để bản thân lưới CLAY đạt độ sắc nét tạo hình cao nhất. Khi dựng địa hình/chân trời, kiến trúc phụ, hữu cơ hoặc xử lý lưới kitbash, **ưu tiên gọi trực tiếp các extension đã cài sẵn trên Blender 5.3.1**:
   - **`A.N.T.Landscape`** (`antlandscape`): Dựng địa hình Macro & 2–3 lớp núi/đồi viễn cảnh **Bậc 4–5 Horizon** chống nền trắng rỗng (Rule #4).
   - **`Archimesh`** + **`Extra Mesh Objects`** (`Rock Generator`): Blockout cột/vòm/cầu thang đúng tỷ lệ `1.75 m` và sinh đá tảng FG / đá chìm mặt nước (`Waterline Contact`).
   - **`Bagapie`** (`Bagapie` Geo-Nodes): Scatter đá vụn/thảm cỏ nhẹ VRAM và tạo **dây leo bám kết cấu (Ivy)** cho `COL_VFX_Organic`.
   - **`Sapling Tree Gen`** (`sapling_tree_gen`): Sinh nhanh cây/cành/rễ Framing đặc thù khi thư viện local không có dáng phù hợp.
   - **`Bool Tool` + `LoopTools` + `EdgeFlow`**: Cắt ghép Boolean phi phá hủy, bridge & làm mượt topology khi kitbash nhiều model (giữ **Zero-Tear Rule**).
1. **Đủ 3 tầng chi tiết hình học (Chuẩn ArchViz & Anti-Miniature):**
   - **Macro:** Địa hình lớn, hẻm núi/kiến trúc chính bất đối xứng tự nhiên, đường dẫn mắt (leading lines) rõ ràng, **không tạo edge tangent** (cấm cắt lửng lơ mảng nhà/ban công hiện đại sát mép khung).
   - **Meso (Structural Integrity):** Hero + kết cấu phụ (bậc thang có bậc chìm mờ dưới nước khúc xạ, lan can, mái, vách gãy, cụm cây chính), mọi cạnh cứng có bevel hợp lý, **grounding `0.0mm`**. Bê tông quy mô lớn phải có **formwork seams** (mạch ngừng cốp pha), **expansion joints** (khe co giãn), **tie-rod holes** (lỗ ty ren), và **concrete spalling lộ cốt thép gỉ (exposed rebar)**; sàn nhà đổ nát phải có tường vỡ nội thất & đống xà bần trên từng tầng.
   - **Micro, Anti-Miniature & Biological Continuity:** Khóa kích thước lá dương xỉ/cây/dây leo theo chiều cao nhân vật `1.75 m` (chống hiệu ứng mô hình thu nhỏ); dây leo trên cao phải có thân/rễ bám dọc vết nứt từ dưới lên; nhân vật đứng trên nước có tảng đá/bê tông vỡ chìm nửa nước; dây cáp treo chùng bất đối xứng + ngàm móc sắt gỉ 2 đầu + sợi mảnh đứt bay gió; đàn chim gom **1–2 cụm có hướng bay rõ** dẫn mắt về Hero (cấm rải confetti hay dính viền vòm/ngọn cây).
2. **Thiết lập ánh sáng đánh giá CLAY:**
   - Dùng 1 đèn Key Light chéo (theo Max Hay — cấm sau lưng camera) + Sky fill mềm trung tính để nhìn ngay khả năng phân tách sáng–tối (Value Structure) trên nền trắng xám.

### 1.2. Script mẫu Render CLAY bảo toàn Alpha lá cây & Nước/Kính (Blender 5.3)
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
   scene.cycles.transparent_max_bounces = max(16, scene.cycles.transparent_max_bounces)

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
   - Nếu thấy khối hộp mờ quanh tán cây → tăng `transparent_max_bounces` (`24–32`) và kiểm tra shader lá dùng `Alpha` chuẩn.
5. **Histogram có trải đủ các bậc hay bị dồn tối (`QUADRATIC` quá sâu)?**
   - Kiểm tra 10 bin histogram trên `02_mist.png`; nếu FG–Hero dồn tối `< 0.15` thì chuyển `INVERSE_QUADRATIC` và điều chỉnh `start`/`depth`.
6. **Chỉnh hình học 3D trước, chỉnh `Start/Depth/Falloff` sau:**
   - Lặp tối đa 2–3 vòng nhỏ tới khi cả `01_clay.png` (kèm 3 góc cận cảnh Hero) VÀ `02_mist.png` đều sắc nét, kín khối, có đủ đường chân trời nhiều tầng → **DỪNG TẠI CỔNG DUYỆT #2 (`CLAY + MIST Gate`)** gửi song song 2 ảnh chờ người dùng xác nhận OK!

---

## Phần 3 — Bước COMP Phi Phá Hủy (Blender 5.3 Compositor + Fog Cards/VDB)

Thực hiện ở **Pha 5** ngay sau khi đã có `03_raw.png` sạch (PBR + Max Hay Lighting):

### 3.1. Bố trí Fog Cards / VDB Cloud Wisps theo bản đồ MIST
- Nhìn thẳng vào `02_mist.png` để chọn **đúng 2–4 khe tách tầng quan trọng nhất** (ví dụ: ngay sau lưng Hero, lưng chừng thung lũng, sát mặt nước).
- Đặt `Fog Card` (`Plane` hướng camera mang texture mây/sương alpha mềm tự vẽ bằng **Nano Banana** hoặc shader procedural noise + falloff tròn về `0` ở viền) hoặc VDB mỏng vào đúng khe đó.
- **Bắt buộc:** `obj.visible_shadow = False` trên mọi Fog Card; giữ opacity tinh tế (`0.15–0.45`) để mây lững lờ tự nhiên chứ không thành mảng trắng dán đè.

### 3.2. Cấu trúc Compositor Chuẩn Blender 5.3 (`scene.compositing_node_group`)
> **Lưu ý API Blender 5.3 & Chống đốm đen Volumetric (`VL_CleanPasses`):**
> - Luôn thao tác trên `scene.compositing_node_group` (không dùng `scene.node_tree` đã bỏ) và nối ra `NodeGroupOutput`.
> - **Bắt buộc khi có `COL_Volumetrics` / God-Rays:** Cycles `Volume Scatter` cục bộ chặn ngẫu nhiên tia `Mist` tạo đốm đen (speckles) trên `04_comp.png`, và pass `AO` trả `0.0` ở nền trời. Hãy tạo View Layer phụ **`VL_CleanPasses`** (`16 spp`, loại `COL_Volumetrics`, `COL_FogCards`, `Assets_Source`) để cấp `Mist` + `AO` (sky-masked `Mist < 0.992` + blur `1.5 px`) sạch 100% vào Compositor, trong khi `ViewLayer` chính xuất `Combined` có đầy đủ god-rays và Fog Cards!

Chuỗi node khuyến nghị:
1. `CompositorNodeRLayers` (View Layer chính lấy `Combined`) + `CompositorNodeRLayers` (`VL_CleanPasses` lấy `Mist`, `AO`).
2. **Nhánh Mist Atmospheric Perspective:**
   - `Mist` → `ShaderNodeValToRGB` / `CompositorNodeValToRGB` (Color Ramp tinh chỉnh: `0.0–0.15` = đen giữ FG sắc nét; `0.85–1.0` = mức sương mong muốn `0.5–0.75`).
   - Dùng Mist đã chỉnh làm `Factor`:
     - Giảm nhẹ Saturation vùng xa (`Hue/Saturation/Value`, `Sat ~0.72–0.85`).
     - Pha màu khí quyển thật (`Mix` mode `MIX` hoặc `SCREEN` dịu, màu tint theo bầu trời/ánh nắng — ví dụ `#B8D4E6` cho ngày nắng mát, `#E8C9A0` cho golden hour; **cấm dùng `#FFFFFF` bệt**).
3. **Nhánh AO Subtle Contact Punch (tùy chọn):**
   - `AO` → `Mix` (`MULTIPLY`, `Fac = 0.08–0.15`) để ghim contact shadow cho đá/bậc thang/tán cây.
4. **Nhánh Optical Glow & Grading:**
   - `CompositorNodeGlare` (`inputs["Type"].default_value = 'Fog Glow'`, `Threshold ~1.1`, `Strength ~0.22–0.32`, `Size ~7–8`).
   - `CompositorNodeColorBalance` (`correction_method = 'LIFT_GAMMA_GAIN'`): bóng râm mát nhẹ, highlight ấm dịu, tuyệt đối không làm bệt đen.
   - Vignette nhẹ + `CompositorNodeLensdist` (`Dispersion = 0.002–0.004`, tùy chọn).
5. Nối ra `NodeGroupOutput` → render xuất `04_comp.png`.

---

## Phần 4 — Tự Động Ghép Ảnh Breakdown 2×2 (`00_breakdown_4pass.png`)

Ở **Pha 7 (Final)**, sau khi đã có đủ 4 file cùng kích thước (`2.39:1`, ví dụ `1920×804`):
- `01_clay.png`
- `02_mist.png`
- `03_raw.png`
- `04_comp.png`

Chạy nhanh Python (`PIL/Pillow` hoặc `matplotlib`) ghép lưới **2×2** (`CLAY` trên-trái | `MIST` trên-phải | `RAW` dưới-trái | `COMP` dưới-phải), chèn nhãn chữ trắng sắc nét có bóng nền nhẹ ở góc dưới-trái mỗi ô (`CLAY`, `MIST`, `RAW`, `COMP`), lưu thành **`00_breakdown_4pass.png`** trong `01_Projects\<tên>\renders\` và mở xem bằng `read_file` để kiểm chứng toàn bộ 4 bước trước khi bàn giao!
