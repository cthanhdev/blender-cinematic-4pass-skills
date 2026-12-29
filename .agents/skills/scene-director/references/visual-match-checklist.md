# Visual Match Checklist (Nghiệm Thu Đối Chiếu Ảnh Tham Chiếu)

Chạy checklist này ở **Pha 4 (trước Cổng duyệt #2 CLAY + MIST)**, **Pha 6 (Compare Loop)** và **Pha 7 (Validate Final)** bằng cách mở ảnh render từ `render_viewport_to_path` / file trong `01_Projects\...\renders\` bằng `read_file` và đối chiếu trực tiếp với ảnh tham chiếu.

**Ngưỡng đạt:** `≥ 8/10` nhóm tiêu chí đạt **Match** hoặc **Close**, và **0 lỗi Auto-Fail**.

---

## 1. Camera & Bố Cục
- [ ] Khung hình đúng tỉ lệ **Cine `2.39:1`** (trừ khi người dùng yêu cầu tỉ lệ khác)
- [ ] Chủ thể quay đúng hướng, cùng góc nhìn (thấp/ngang/3/4) và chiếm tỷ lệ % khung tương đương ảnh mẫu
- [ ] Đường chân trời, điểm tụ và headroom/lead room cân đối
- [ ] Rõ **Thang chiều sâu 4–5 bậc** (`FG 0.00–0.15` → `Hero Clarity 0.25–0.38` → `MG-Back 0.50–0.72` → `Far-BG Horizon 0.80–0.95`) với bố cục chồng lấn so le trái–phải
- [ ] **Không Edge Tension / Visual Tangent:** Không cắt lửng lơ nhà/ban công sát mép khung; đàn chim gom **1–2 cụm có hướng bay rõ** dẫn mắt về Hero (không rải đều confetti hay dính viền vòm/ngọn cây)
- [ ] **Không kết thúc cụt bằng tấm chắn phẳng hay Void Horizon (Rule #4):** Hai góc bên, hành lang, mép nước và ô cửa đều có lặp kiến trúc/không gian nối tiếp hoặc **2–3 lớp silhouette cực mờ ở đường chân trời (`0.80–0.95`)** (chống cảm giác sa bàn trôi nổi)

## 2. CLAY — Tổ Hợp Kiến Trúc, Đa Tầng, Liền Mạch Kitbash & Grounding *(Trọng tâm tối đa #1)*
- [ ] **Compound Architecture Kitbashing & Multi-Layer Depth:** Khối kiến trúc/Hero chính được tổ hợp từ 2–5 model/module tạo hình khối mới giàu nhịp điệu (không đặt 1 model đơn lẻ đơn điệu); các tầng MG/BG xếp chồng 2–3 sub-layer so le trái–phải, có khe không gian rõ cho MIST & Fog Cards
- [ ] Đủ 3 tầng chi tiết **Macro / Meso / Micro** + `COL_VFX_Organic` (Rule #5); bê tông lớn có **formwork seams / expansion joints / tie-rod holes / concrete spalling lộ cốt thép gỉ**; sàn nhà đổ nát có tường vỡ & xà bần; dây leo trên cao có thân/rễ bám dọc vết nứt từ dưới lên; dây cáp treo chùng bất đối xứng + ngàm móc sắt gỉ 2 đầu
- [ ] **Kitbash Hero liền khối (`0` lỗ hở):** Không cắt rời chi/vai rồi vá tạm; đã kiểm tra **3 góc cận cảnh Hero (chính diện, trái 3/4, phải 3/4)** và không đẩy lỗi lưới sang Pha 5 che bằng rêu/dây leo
- [ ] Có **Scale Cues** rõ ràng (bậc thang, thuyền, cửa sổ, đèn lồng, chim bay...) tạo cảm giác quy mô thực
- [ ] Silhouette chủ thể sắc nét, **có khoảng thở nền sạch sau lưng Hero**
- [ ] **Chống Miniature Effect & Grounding chuẩn `0.0mm`:** Kích thước lá dương xỉ/cây/dây leo chuẩn tỷ lệ với nhân vật `1.75 m`; nhân vật đứng trên nước có **tảng đá/bê tông vỡ chìm nửa nước + vòng gợn sóng mảnh** (không đứng trần lên mặt gương); bậc thang xuống nước thấy bậc chìm mờ khúc xạ; không thẻ nền vuông thừa (z-fighting) hay dây leo lơ lửng giữa trời; tiền cảnh không che khuất Hero; không còn mesh rác từ `Assets_Source`
- [ ] Ảnh `01_clay.png` có AO nổi khe khối, **bảo toàn Alpha lá cây/cỏ/chim** (không cục vuông đặc, không loang màu nâu/xanh từ nhánh `Subsurface/Translucent`) và đọc rõ mặt nước/kính

## 3. MIST — Thang Chiều Sâu & Chống Nền Trắng Rỗng *(Trọng tâm tối đa #2)*
- [ ] Ảnh `02_mist.png` phân tách rõ **`≥ 4–5` bậc xám** từ FG đen tuyền (`0.00–0.15`) tới Far-BG Horizon (`0.78–0.94`), trải đều histogram, không bị bệt dính tầng
- [ ] **Không nền trắng rỗng (`1.000`) cắt cụt đường chân trời / hậu cảnh (Rule #4):** Có dãy núi sương / đồi / skyline kiến trúc 3D phủ kín đường chân trời sau mặt nước & các khe hở; `1.000` chỉ nằm ở khoảng trời mở phía trên đỉnh núi/công trình xa
- [ ] Silhouette Hero tách bậc xám rõ với lớp ngay sau nó tối thiểu **`+0.15` đến `+0.25`** và **flood-fill = `0` pixel lọt trời (`> 0.60`)** bên trong khối Hero
- [ ] Tán lá cây, mái công trình và vật thể bay (chim) sắc nét trong MIST (`transparent_max_bounces >= 32`), không lỗi viền hay mảng đen Alpha
- [ ] Đã qua **Cổng duyệt #2 (`CLAY + MIST Gate`)** được người dùng xác nhận OK trước khi sang RAW & COMP

## 4. RAW — Đa Lớp PBR (Multi-Texture), Bảng Màu & Ánh Sáng (`reference-lighting.md v2.3`)
- [ ] **Đa tầng chất liệu/texture (Rule #5):** Vật thể Hero, công trình chính & địa hình KHÔNG bị phủ 1 chất liệu đơn điệu nhìn "tù"; đã tách đa material slot & pha trộn nhiều lớp PBR (`AO` bụi/rêu khe, `Pointiness` mòn cạnh, `Z`/`Normal.Z` ẩm mốc, `Random` biến thiên sắc độ, đa tầng Bump/Roughness)
- [ ] Giữ đúng tỷ lệ màu **70–80% màu chủ đạo : ≤25% màu nhấn** (không tranh chấp 50/50); không thiếu texture (màu hồng) hay lá cây lỗi alpha
- [ ] Bề mặt PBR hợp lý (roughness không bóng nhựa giả, kim loại/kính/nước/lá cây đọc đúng chất liệu); không gán emission nhầm vào vật liệu kết cấu
- [ ] **Waterline Contact & Mặt nước tự nhiên:** Mọi vật thể cắm nước đều có **wetness gradient** thấm ngược + rêu mép nước + gợn sóng quanh chân; mặt nước có **2 tầng micro-bump** làm gãy nhẹ bóng phản chiếu ngang + lá/cành/váng rêu sát mép đá; tán lá cây có **SSS/Translucency** ngược nắng (không xanh nhựa over-saturated)
- [ ] **Light Motivation & Warm/Cool Focal Pool:** Hướng nắng/Key Light (`4200–5000K`) khớp **khoảng hở mây sáng gắt (`blown-out sky glow`)** khi có god-rays (không mâu thuẫn với trời overcast phẳng); Hero có rõ **rim light + core shadow** (không sáng đều phẳng lì) đối lập bóng râm lạnh `7500K+`
- [ ] **Cứu Crushed Blacks FG:** Khối đá tiền cảnh không bị bóp thành mảng đen đặc chết; có phân tách sáng–tối rõ khối; `03_raw.png` tự đứng vững 85–90%

## 5. COMP (`COMP_04_ATMOSPHERIC_MASTER`) — Khí Quyển Phi Phá Hủy, 4 Nhóm QC & Bộ 4-Pass Breakdown
- [ ] **Clean Passes (`VL_CleanPasses`, 32–64 spp):** Tách `Mist`, `AO` và **Sky Mask độc lập** (không dùng Mist làm Sky Mask; `Sky Influence = 0%` với AO), loại trừ `COL_Volumetrics`/`COL_FogCards`/`Assets_Source`
- [ ] **2–4 Khe Fog Cards / VDB cloud wisps (`COL_FogCards`, `visible_shadow = False`):** Đặt đúng khe tách tầng theo MIST, density thấp hòa nhập tự nhiên, không lộ mặt phẳng hay che silhouette Hero
- [ ] **6 Module Compositor (`GRP_01`→`GRP_06`) & 19 Controls thật (`clean` / `cinematic_backlit`):** Mist màu khí quyển thật chỉ áp `Mist > 0.25` (cấm `#FFFFFF`, 0 banding), AO `8–15%` mềm không viền đen, `Fog Glow` dịu sau kiểm tra chống speckles, `Color Balance` sạch dưới `AgX - Base Contrast`, nếu bật `cinematic_backlit` thì `Streaks`/`Sun-Wash Blur`/`SCREEN` Flare phải mờ ảo tự nhiên (không cục sticker gắt, không làm nhòa Hero), **`ENABLE_VIGNETTE=0`** — **0 film grain, 0 vintage, 0 chromatic aberration**
- [ ] **Output QC (4 nhóm A/B/C/D):** `0` speckles đen, `0` vỡ hạt volumetric, `0` cháy highlight/black clipping, tất cả 6 module bật/tắt độc lập hoạt động ổn định
- [ ] Đã xuất đủ **5 file** vào `01_Projects\<tên>\renders\`: `01_clay.png`, `02_mist.png`, `03_raw.png`, `04_comp.png` và ảnh ghép 2×2 **`00_breakdown_4pass.png`** (kèm dọn `.blend` sạch `purge_orphans` cuối Pha 7)

---

## Lỗi Auto-Fail (Bắt buộc sửa ngay trước khi báo hoàn thành)
- Chủ thể bị quay sai mặt hoặc góc máy ngược hoàn toàn ảnh mẫu
- Chân/đế Hero bay lơ lửng hoặc tiền cảnh chắn ngang Hero
- Có mesh ẩn chưa đệ quy từ `Assets_Source` hoặc mảnh rào/sân thừa cắt ngang khung hình
- Texture màu hồng (missing texture) hoặc vật liệu kết cấu phát sáng trắng xóa
- Mặt trời đặt sau lưng camera làm mất toàn bộ chiều sâu bóng đổ, hoặc ảnh bầu trời ngược hướng nắng 3D
- Hành lang, hai góc bên, mép nước hoặc khung cửa kết thúc đột ngột bằng tường phẳng, tấm sáng chắn cụt **hoặc mảng nền trắng rỗng (`#FFFFFF` / `Mist = 1.000`) thiếu đường chân trời nhiều tầng** (vi phạm Rule #4)
- Hero kitbash bị cắt rời chi/vai, mất mảng, hở lỗ lọt trời (`flood-fill > 0 px` trên `02_mist.png`) hoặc bị bỏ qua để "che bằng rêu/dây leo ở Pha 5"
- Ảnh `01_clay.png` bị hỏng Alpha lá cây (biến thành khối hộp vuông đặc) hoặc ảnh `02_mist.png` bị bệt dính chỉ còn ≤2–3 dải xám không tách tầng chiều sâu
- `04_comp.png` bị đốm nhiễu đen (speckles) trong vùng god-rays do lấy `Mist` trực tiếp từ View Layer chứa `COL_Volumetrics` thay vì tách `VL_CleanPasses`
- Bỏ qua **Cổng duyệt #2 (`CLAY + MIST Gate`)** hoặc thiếu bộ 4 pass + `00_breakdown_4pass.png` khi bàn giao Final (vi phạm Rule #6)

---

## Mẫu Báo Cáo Ngắn Khi Chốt (Compare Loop / Final)

```markdown
## Visual Match Report — Chu kỳ [1/2] | Vòng [1/2/3 hoặc Final]
- **Ảnh đối chiếu:** Ảnh gốc (`<đường dẫn>`) [+ concept mở rộng nếu có]
- **Kết quả:** PASS / CẦN SỬA / RESET SẠCH (sang Chu kỳ 2)
- **Camera & Bố cục:** Match / Close / Miss
- **CLAY (Khối, Mật độ & Grounding):** Match / Close / Miss
- **MIST (Thang chiều sâu 4–5 bậc):** Match / Close / Miss
- **RAW (Vật liệu PBR & Ánh sáng):** Match / Close / Miss
- **COMP (Sương/Mây, Grading & 4-Pass):** Match / Close / Miss

### Top điểm lệch cần sửa vòng tiếp theo (tối đa 5)
1. ...
```
