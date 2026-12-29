# Chuẩn ánh sáng & màu sắc v2.2: Trong trẻo, mềm, chiều sâu cao & Preset `Cinematic Backlit + Optical FX`

## Lệnh cho AI thực hiện
1. Làm theo thứ tự ưu tiên: **yêu cầu riêng của người dùng > mục 0 và 1 (luật cứng) > giá trị khởi đầu > mẹo tùy chọn**.
2. Ngoại cảnh **dùng HDRI từ Poly Haven** (mục 3). **Kiểm tra local `Model\Packs_Libraries\Poly Haven\` trước** (`990` HDRI đã index trong `catalog.json`); nếu thiếu file hoặc cần bản `4K/8K` sắc nét hơn thì mới tải từ `polyhaven.com/hdris` (hoặc yêu cầu người dùng tải nếu bị chặn), **không tự thay bằng nguồn ngoài Poly Haven**.
3. Trước khi giao ảnh phải chạy checklist ở mục 8.
4. Mọi con số là điểm khởi đầu — chỉnh theo quy mô cảnh và ảnh tham chiếu.

**Nhãn nguồn:** `[MH]` rút từ phụ đề Max Hay (`@maxhayart`), `[GU]` gu người dùng (**Rule #9**), `[BS]` bổ sung kỹ thuật đã kiểm chứng trên **Blender 5.3.1** (không phải lời Max Hay).

---

## 0. Gu mặc định `[GU]` (Rule #9)
- **Tương phản chiều sâu cao:** FG râm có chi tiết, Hero đón sáng nổi khối, BG tách tầng nhẹ. Không fill đều làm phẳng.
- **Sáng mềm:** `SUN Angle` mặc định **`2°`** (khoảng `1.8°–3.5°`). Chỉ hạ xuống `0.8°–1.5°` khi cần tia sáng hoặc bóng lá thật nét.
- **Rim tách khối:** rõ nhưng mảnh, tách sạch silhouette Hero khỏi lớp phía sau.
- **Trong veo:** lá, hoa, vải mỏng cho ánh sáng xuyên qua; nước, kính, gốm có phản xạ sạch và sắc nét.

### 0.1. Cấm film look (luật cứng)
| Cấm | Làm thay thế |
| :--- | :--- |
| Phủ tint teal / cyan / xanh nước lên bóng hoặc toàn ảnh | Bóng chỉ hơi lạnh do ánh trời tự nhiên; vật trắng/xám trong râm vẫn đọc ra trắng/xám. *(Lưu ý: màu Mist ở `COMP_04` như Neutral `#A9B9B5` / Cool `#91A5B5` / Warm `#B9AD98` chỉ áp dụng cho lớp xa có `Mist > 0.25`, cấm nhuộm toàn khung.)* |
| Đen bị nâng thành xám sữa, ảnh mờ mờ | Không nâng black point; cứu vùng tối bằng sky fill hoặc bounce có lý do vật lý |
| Sương dày phủ cả tiền cảnh và Hero | Sương chỉ nằm ở lớp xa (`Mist Pass` / `Fog Cards`) hoặc trong chùm tia cục bộ |
| Film grain, halation, chromatic aberration, lens distortion | Tắt hết |
| LUT vintage, split-toning cam/teal | Tạo màu bằng đèn và vật liệu |
| Vignette tối bốn góc bằng hậu kỳ | **Mặc định tắt (`ENABLE_VIGNETTE = 0`)**; chỉ dùng bóng đổ thật, mềm, có nguồn hợp lý (Off-camera Shadow Blocker). Nếu người dùng yêu cầu riêng trong `COMP_04`, giữ tâm theo Hero và `VIGNETTE_STRENGTH <= 0.03`. |
| Bloom dày | Mặc định tắt hoặc cực nhẹ (`Threshold >= 1.25–1.6`, `Strength <= 0.22`); không dùng bloom để che speckles. |
| Lens flare gắt / giả sticker | Chỉ dùng ở **`preset="cinematic_backlit"`** với `Mix(SCREEN)`, opacity mờ ảo (`<= 0.10`), bokeh mềm dọc trục sáng góc đón nắng. |
| DOF, motion blur nặng | Mặc định tắt motion blur; DOF rất nhẹ |

---

## 1. Quy trình nền
1. **Bắt đầu từ đen hoàn toàn** `[MH c3FnWQTMo9s 1:03, 1:28]`: tắt World và mọi đèn. World xám mặc định làm yếu tương phản.
2. **Khóa hiển thị màu trước khi đặt đèn** `[BS]` (mục 2).
3. **Một đèn mỗi lần** `[MH c3FnWQTMo9s 20:52]`: Key gánh khoảng `80–99%` `[MH FYJb10NIMH8 1:09, qxNzfllPSJc 1:29]`, ổn rồi mới thêm đèn phụ.
4. **Gom đèn vào Collection theo mood** bằng phím `M` `[MH c3FnWQTMo9s 14:48]`.
5. **Xoay đèn quanh chủ thể** `[MH dCfUSEIZI1M 5:58, qxNzfllPSJc 2:43]`: đặt `3D Cursor` vào Hero, `Pivot = 3D Cursor`.
6. **Hướng nắng** `[MH c3FnWQTMo9s 2:55, 4:13; FYJb10NIMH8 11:18]`: mặc định chéo hông hoặc sau-bên, tránh sau lưng camera. Ngoại lệ: ảnh tham chiếu cố ý dùng sáng thuận.
7. **Không bóp đen vùng tối** `[MH 7Q-Fa44TfQM 23:27–25:49]`: tránh `AgX - Punchy` / `AgX - Very High Contrast` (dễ bít khối đá FG thành đen chết).
8. **Ánh sáng phải có lý do (Light Motivation)** `[GU]`: tia nắng mạnh từ trên-trái thì trời góc đó phải có khoảng mây hở sáng (`blown-out sky glow`).
9. **Focal pool** `[GU]`: Key ấm `4200K–5000K` tập trung vào Hero (tay, vai, mặt, vệt sáng trên nước quanh nhân vật); FG và BG nằm trong râm lạnh tự nhiên (`7500K+` hoặc ánh trời tự nhiên).

---

## 2. Exposure, White Balance & View Transform `[BS — đã kiểm chứng Blender 5.3.1]`
- Bắt đầu `Exposure = 0`, chốt exposure theo vùng sáng của Hero rồi mới chỉnh đèn.
- **White Balance gốc trong Blender 5.3.1 (`scene.view_settings`):**
  - `use_white_balance = True`
  - `white_balance_temperature = 6500.0` *(trung tính)*
  - `white_balance_tint = 0.0`
  - Kiểm chứng nhanh bằng 1 khối xám trung tính đặt cạnh Hero (vật xám không được ám teal/cyan).
- **View Transform (thống nhất với `reference-4pass.md` & `style-lessons.md`):**
  - **Mốc khởi đầu an toàn:** **`AgX`** + **`AgX - Base Contrast`** (tránh bít đen đá FG như bài học `16_Sunken_Goddess_Sanctuary`).
  - **So sánh A/B khi cần độ bật/màu trung thực hơn:** thử **`AgX - Medium High Contrast`** hoặc **`Khronos PBR Neutral`** *(có sẵn trong Blender 5.3.1)*. Nếu `AgX` làm màu nhạt kiểu phim, chọn `Khronos PBR Neutral` và canh highlight không cháy mảng.
- **Khóa cứng 1 View Transform** trước khi tinh chỉnh đèn — không đổi qua lại giữa chừng.

---

## 3. HDRI Poly Haven (mặc định cho ngoại cảnh)
Nguồn duy nhất: `polyhaven.com/hdris` (CC0). Ưu tiên bản **Pure Sky**.
- **Trạng thái local:** Cả **6 slug bên dưới đều đã có sẵn bản `1k` (`.hdr` + `.blend`)** trong `Model\Packs_Libraries\Poly Haven\` — dùng ngay để test bố cục/ánh sáng nhanh; chỉ tải thêm bản **`4K` / `8K`** khi bầu trời lộ rõ hoặc cần phản xạ sắc nét ở bản Final.

| Mood | HDRI (slug) | Local hiện có |
| :--- | :--- | :---: |
| Ngày nắng, mây đẹp | `kloofendal_48d_partly_cloudy_puresky` | `1k` |
| Trưa trong, nắng nét | `kloofendal_43d_clear_puresky` | `1k` |
| Chiều trong, tương phản cao | `qwantani_afternoon_puresky` | `1k` |
| Bình minh dịu | `citrus_orchard_puresky` | `1k` |
| Hoàng hôn ấm | `qwantani_sunset_puresky` | `1k` |
| Overcast | `kloofendal_overcast_puresky` | `1k` |

**Cách dựng** `[BS]`
1. `Texture Coordinate (Generated) → Mapping → Environment Texture → Background`.
2. Xoay `Mapping Z` để nắng HDRI trùng hướng đèn `SUN` *(có thể đồng bộ chính xác qua extension **`Sun Position`** theo Rule #10)*.
3. **Tránh hai mặt trời:** khi dùng `SUN` riêng, chặn đỉnh sáng HDRI bằng `Vector Math → Minimum` (bắt đầu `(5, 5, 5)`). HDRI làm sky fill, `SUN` làm Key mềm. *(Lưu ý: `Minimum` kẹp từng kênh RGB độc lập nên có thể hơi bạc màu đĩa mặt trời gắt; nếu cần giữ sắc ấm chân trời khi hoàng hôn, nâng ngưỡng lên `(8, 8, 8)–(12, 12, 12)` hoặc giảm riêng kênh luminance bằng `RGB Curves`.)*
4. `Strength` bắt đầu `1.0`; bóng phẳng thì giảm còn `0.5–0.8`.
5. Muốn trời nhìn thấy khác trời chiếu sáng: trộn hai `Background` bằng `Light Path → Is Camera Ray`.
6. HDRI ám màu mạnh thì chỉnh `Hue/Saturation` nhẹ hoặc `white_balance_temperature`, không để ám teal.

### Image-plane sky (khi cần trời ảnh riêng)
- `[BS, sửa lỗi v1]` Dùng shader **`Emission`** thuần. **Không** cắm ảnh vào `Base Color` (tránh phản chiếu ánh sáng môi trường làm bạc ảnh trời).
- **Ray Visibility:** tắt `Shadow` `[MH 4mmBK6Hakoo 6:38]` và tắt `Diffuse` `[BS]` để không cộng thêm sáng vào scene *(giữ `Glossy` / `Transmission` **bật** nếu muốn nước và kính phản chiếu bầu trời đó)*.
- Hướng nắng trong ảnh phải khớp 100% `SUN`; ngược bên thì lật `S X -1` `[MH 5:27; c3FnWQTMo9s 13:03]`.
- Parent plane vào camera, UV bằng Cube Projection `[MH]`.

---

## 4. Kỹ thuật ánh sáng
### A. Off-camera shadow blocker `[MH c3FnWQTMo9s 5:22–7:23; 7Q-Fa44TfQM 19:34–23:24]`
Đặt cây, mảng tường hoặc gobo ngoài khung để đổ bóng mềm lên mép tiền cảnh, tạo **3D vignette tự nhiên** dẫn mắt vào Hero. Cảnh overcast có thể dùng hộp đen sau/quanh camera để hút bounce phẳng `[MH c3FnWQTMo9s 23:54–25:49]`.

### B. Volume `[MH V4JN57cTOJQ 0:44–3:55; dCfUSEIZI1M 8:22–10:06]`
- Cube bao cảnh, `Display As: Bounds`, đủ cao để không cắt ngang đường chân trời; cắm `Volume Scatter` vào `Volume`.
- `Anisotropy 0.65–0.70`, **`Volume Bounces = 8–16`** (tán xạ thể tích đa tầng mượt, không giới hạn bóp xuống `2`).
- **Density theo quy mô cảnh (công thức $T = e^{-\text{density} \times d}$, ngày trong giữ $T_{\text{Hero}} > 0.95$ tức $\text{density} < 0.05 / d_{\text{Hero}}$):**
  - Hero cách `20 m` → `density ≤ 0.0025`
  - Hero cách `50 m` → `density ≤ 0.0010`
  - Hero cách `100 m` → `density ≤ 0.0005`
  - Moody/neon gần → `0.0025–0.010`
- `[BS — đã kiểm chứng Blender 5.3.1]` **Mặc định giữ `scene.cycles.volume_biased = False`** (*unbiased null scattering* chính xác vật lý cao nhất, không artifact bậc bước). Không bóp `step_rate`/`max_steps` trừ khi chủ động bật `volume_biased = True`.
- **Không bóp texture / simplify:** Luôn giữ `scene.render.use_simplify = False`, `scene.cycles.texture_limit = 'OFF'`, `scene.cycles.texture_limit_render = 'OFF'` và `gl_texture_limit = 'CLAMP_OFF'` để giữ trọn chất lượng texture 4K–8K gốc.
- **Cảnh rộng (phối hợp 4-Pass Rule #6):** chỉ giữ 3D volume cục bộ (`VOL_*Beam`, `visible_shadow = False`) cho tia nắng god-rays; chiều sâu xa giao cho `Mist Pass` + `Fog Cards` ở `COMP_04` `[GU]`.

### C. Fake bounce `[MH zFNarA1KAxo 2:18–12:35; qQgK7gYbvco 17:23–22:10]`
- `Area` (có `Spread`) hoặc `Point` `Radius >= 1m`, đặt đúng vùng đang đón nắng; khoảng `50–160 W`, màu theo vật liệu hắt.
- Mặc định tắt Ray Visibility **`Volume Scatter`** và **`Glossy`**. Chỉ tắt **`Multiple Importance`** khi thấy đốm sáng lỗi (có thể làm tăng noise).
- *(Ghi chú Blender 5.3 Python API: `AreaLight` không còn thuộc tính `use_multiple_importance_sampling` trực tiếp trên data — luôn kiểm tra `hasattr` trước khi gán.)*

### D. Gobo, god rays & falloff `[MH qQgK7gYbvco; dCfUSEIZI1M 10:06–12:03]`
- **Gobo:** Plane + `Noise` hoặc ảnh lá → `Color Ramp` → `Alpha`; parent vào đèn (`Ctrl+P`, Keep Transform).
- **God rays:** vật chắn tương phản cao + nguồn nhỏ (`Radius` hoặc `SUN Angle` nhỏ).
- **Ảnh trong đèn:** `Use Nodes` trên `Spot`/`Area`; `Area Spread` thấp để hình nét. `Power` và `Strength` nhân chồng nhau.
- **Rim gradient:** `Light Falloff` thử từ `~0.1` → `Color Ramp (RGB)` → `Map Range (Ease)`.
- **Đèn `AREA` gần cửa sổ:** luôn đặt **`visible_camera = False`** để không hiện khung xám chắn tầm nhìn.

### E. Light linking `[BS — đã kiểm chứng Blender 5.3.1]`
`object.light_linking` (`Object → Light Linking`): cho rim hoặc fill chỉ chiếu riêng Hero, không làm sáng nền. `Shadow Linking` để bỏ bóng thừa của đèn phụ.

### F. Preset `Cinematic Backlit Dappled-Sun` *(Rừng phế tích / NieR-style — đã kiểm chứng `2026-12-29`)* `[GU]`
Dùng khi ảnh tham chiếu có **nắng ngược xiên + sương hậu cảnh sâu nuốt chi tiết rối + chủ thể tách bật giữa 2 bên khung râm mát**:
1. **World lạnh cực thấp (`Pitch-black reset → 0.22–0.28`, `~7500K`)** thay vì fill xám phẳng.
2. **Tách đôi đèn `Key` vs `Back Haze + Gobo` (bí quyết sống còn):**
   - **`LGT_Key_DappledSun`:** `SPOT` hẹp (`35°–42°`, `Blend ~0.45`, `~5000K`, `shadow_soft_size ~0.14`) chiếu **thẳng vào Hero + dải rêu/đá chân + vệt thác** — **KHÔNG** đặt gobo chắn trước đèn Hero (tránh đốm tối rơi lên ngực/mặt).
   - **`LGT_Back_HazeShaft`:** `SPOT` hậu cảnh (`~6500K–7000K`, `Blend ~0.68`) đặt sau cầu/cây rối + **`GOBO_Canopy_Shafts` riêng** (`Noise → ColorRamp → Mix(Diffuse Đen, Transparent)`, `visible_camera = False`) để cắt tia god-rays chéo mượt.
3. **`LGT_Bounce_Cool`:** `AREA` xanh mát (`7500K`, công suất nhỏ) phía bóng râm, **tắt `visible_glossy` và `visible_volume_scatter`**.
4. **`VOL_Atmosphere_Box`:** `Volume Scatter` (`Anisotropy 0.78–0.82`, **`volume_bounces = 8–16`**, **`volume_biased = False`** unbiased null-scattering chất lượng tối đa).
5. **Foreground Framing + Shallow `DoF`:** Đặt lá/cành tối màu sát 2 góc trái/phải camera, khóa nét vào Hero ở **`f/1.6–2.4`** (tạo 3D Vignette tự nhiên thay vignette hậu kỳ).

---

## 5. Kỹ thuật shader ánh sáng `[BS]`
1. **Lá, cánh hoa xuyên sáng:** `Mix Shader (Principled BSDF, Translucent BSDF)`, `Fac 0.2–0.4`; màu `Translucent` tươi và sáng hơn màu lá. **Nếu lá dùng Alpha-cutout:** bắt buộc bọc tiếp qua `Mix Shader(Transparent BSDF, Leaf_Shader)` theo kênh `Alpha` để tránh ô vuông đen.
2. **Rim bằng shader:** `Layer Weight (Facing) → Color Ramp hẹp → Emission`, cộng bằng `Add Shader`. Nhân thêm `dot(Normal, sun_dir)` *(cả 2 đều là **world-space**, `sun_dir` đã chuẩn hóa hướng **từ vật thể về phía mặt trời**, kẹp `Maximum 0.0`)* để viền chỉ hiện phía đón nắng. Giữ yếu (`0.2–1.0`).
3. **Nước trong:** `Transmission Weight = 1.0`, `IOR = 1.333`, `Roughness = 0.0–0.05`; pha **2 tầng micro-bump** (sóng gió lớn + rung nhỏ làm gãy nhẹ bóng đổ ngang) và tuân thủ **Waterline Contact** (`wetness gradient` + rêu + gợn sóng quanh chân) theo **Rule #5**.
4. **Kính, pha lê không tạo bóng đen:** `Light Path → Is Shadow Ray` trộn sang `Transparent BSDF`.
5. **Đá, đường ướt sạch:** `Noise → Color Ramp → Roughness` (`0.03–0.6`), giữ màu albedo rõ.
6. **Da, sáp, gốm mỏng:** `Subsurface Weight` với `Subsurface Scale` đúng kích thước mét thực.
7. **Ánh ngũ sắc:** `Thin Film Thickness` (`300–600 nm`) & `Thin Film IOR` trên `Principled BSDF` *(có sẵn trong Blender 5.3.1)*, chỉ dùng cho điểm nhấn.
8. **Fog card trong:** `Gradient × Noise → Alpha`, trộn `Transparent BSDF` ↔ `Emission` màu sáng nhẹ; bắt buộc **`obj.visible_shadow = False`** (và `visible_diffuse = False` để không hắt sáng giả thành đèn).
9. **Mây:** dùng volume/VDB, không dùng `Subsurface` hay `Translucent`.

---

## 6. Màu sắc `[MH jucYjbPVvjY 0:53–19:52; qxNzfllPSJc 9:01–9:50]`
- Màu chủ đạo `70–80%`, màu nhấn `≤25%`, không chia 50/50.
- Đèn phụ màu yếu hơn đèn chính khoảng `10` lần.
- Saturation giữ dư địa nhẹ (`0.80–0.95`), tránh xám phẳng.
- Vùng râm thêm bề mặt phản chiếu (vũng nước, kính, kim loại) `[MH 7Q-Fa44TfQM 16:46–19:34]`.

---

## 7. Độ nét khi render & Camera Optical FX (`COMP_04`) `[BS — đã kiểm chứng Blender 5.3.1]`
- `OpenImageDenoise` mức tối đa: `denoising_input_passes = 'RGB_ALBEDO_NORMAL'`, **`denoising_quality = 'HIGH'`**, **`denoising_prefilter = 'ACCURATE'`**; dùng `configure_cycles_max_quality` (`samples = 512+`, `adaptive_threshold = 0.008`, `max_bounces = 16`, `transparent_max_bounces >= 32`, `volume_bounces = 8–16`, `texture_limit_render = 'OFF'`).
- `scene.cycles.filter_width` mặc định `1.5`; đặt **`1.2–1.4`** để sắc hơn nhẹ không viền gắt.
- `Sharpen` ở compositor chỉ rất nhẹ, không để viền trắng.
- **Chọn đúng 1 trong 2 preset của `scripts/blender_4pass_helpers.py → setup_comp_04_master`:**
  - **`preset="clean"` *(mặc định)*:** sạch trong veo, `Fog Glow` nhẹ (`Threshold >= 1.25`, `Strength <= 0.22`), tắt toàn bộ `Streaks / DirBlur / Flare / Vignette`.
  - **`preset="cinematic_backlit"` *(cho cảnh nắng ngược xiên / phong cách NieR / game-cinema)*:**
    1. **Directional Light Blur (`CompositorNodeGlare`, `Type='Streaks'`):** `Quality='High'`, `Streaks=2`, **`Streaks Angle = -0.35`** *(API Blender 5.3.1 dùng `Streaks Angle`, không phải `Angle Offset`)*, `Threshold=1.45`, `Strength=0.22`, `Fade=0.90`.
    2. **`Fog Glow`:** `Quality='High'`, `Threshold=1.25`, `Strength=0.22`.
    3. **Masked Anisotropic Sun-Wash Blur:** `EllipseMask` góc đón nắng `(0.08, 0.90)` + `Blur` lệch trục tỉ lệ `(72, 18) * (w / 1280)` — làm nhòa ánh sáng hậu cảnh mà **giữ Hero nét căng**.
    4. **Subtle Bokeh Lens Flare (`Mix → SCREEN`):** 3 đốm bokeh mờ dọc trục chéo (`0.14,0.72` | `0.24,0.56` | `0.35,0.42`, opacity `0.032–0.048`) + veil góc `(0.04, 0.96)` (`0.065`) — **cấm dùng `ADD` độ mờ cao gây cục sticker**.
    5. **Color Filter (`Bright/Contrast` + `Lift/Gamma/Gain`):** `Bright=-0.5`, `Contrast=3.0`, `Lift=(0.985, 1.000, 1.008)` (bóng râm lạnh sạch), `Gain=(1.045, 1.018, 0.962)` (chấm ấm nhẹ highlight).
    6. **Vẫn giữ `ENABLE_VIGNETTE = 0`**, không film grain, không LUT vintage, không chromatic aberration.

---

## 8. Checklist trước khi giao
- [ ] Xem đen trắng: FG, Hero, BG tách rõ.
- [ ] Thu nhỏ ảnh: mắt vào Hero đầu tiên.
- [ ] Vùng tối còn chi tiết nhưng không xám sữa.
- [ ] Highlight da, mây, nước không cháy mảng.
- [ ] Vật xám trung tính không ám teal/cyan.
- [ ] Không grain, LUT, halation, aberration, vignette hậu kỳ *(trừ khi người dùng yêu cầu riêng)*.
- [ ] Chỉ **1 hướng mặt trời** (HDRI, sky plane, `SUN` trùng nhau).
- [ ] Zoom `100%`: nét, không bệt do denoise, không speckles từ volume.

---

## 9. Công thức nhanh
| Mood | Công thức | Lưu ý |
| :--- | :--- | :--- |
| **Nắng trong kiểu Nhật** | `kloofendal_48d_partly_cloudy_puresky` + `SUN` chéo hông `Angle 2°` + blocker + bounce nhẹ | Volume cực thấp (`T_Hero > 0.95`) hoặc tắt |
| **Golden hour** | `qwantani_sunset_puresky` + `SUN` thấp ấm `Strength 8–12` + translucency | Không nhuộm cam toàn ảnh; kiểm tra kẹp HDRI |
| **Spotlight trong nhà** | World `0` + `SPOT` chính (`Radius`, `Blend` mềm) + `Area` fill rất nhẹ + bounce | Xoay theo `3D Cursor` |
| **Overcast** | `kloofendal_overcast_puresky` + `Area` đỉnh lớn + hộp đen quanh camera | Giữ trong, không mù sữa |
| **Backlit Forest / NieR** | Tách đôi `LGT_Key_DappledSun` (`SPOT` ấm `5000K`, `38°`) + `LGT_Back_HazeShaft` (`GOBO` riêng) + `Volume Scatter` (`Anisotropy 0.80`, `Biased`) + lá tối tiền cảnh `DoF f/1.6–2.4` | `COMP_04 preset="cinematic_backlit"` (`Streaks`, `Sun-Wash Blur`, `SCREEN` Flare mờ, `ENABLE_VIGNETTE=0`) |
| **Neon / tối** | World gần `0` + sàn ướt + `Emission` chính:phụ `10:1` + volume vừa | Bloom nhẹ (`Threshold >= 1.4`), không grain |

---

## 10. Nguồn Max Hay (`@maxhayart`)
| # | Video | Trọng tâm |
| :-: | :--- | :--- |
| 1 | [How to get good lighting in blender](https://www.youtube.com/watch?v=c3FnWQTMo9s) | Pitch-black reset, Collection `M`, off-camera shadow blockers, Sweeper3D black-box, sky direction match |
| 2 | [5 Lighting SECRETS in Blender](https://www.youtube.com/watch?v=qQgK7gYbvco) | Image texture trên đèn, Gobos (`Ctrl+P`), God rays, Fake Bounce, Light Falloff RGB gradient |
| 3 | [How to Create Beautiful Skies in Blender](https://www.youtube.com/watch?v=4mmBK6Hakoo) | Sky Image Plane, `Copy Rotation`, `S X -1` khớp nắng, tắt `Shadow` |
| 4 | [How I Make Any Environment Instantly Look Better With Volumetrics](https://www.youtube.com/watch?v=V4JN57cTOJQ) | `Volume Scatter` Cube (`Bounds`), `Density`, `Anisotropy 0.7` |
| 5 | [How To Use Lighting In Your Renders](https://www.youtube.com/watch?v=qxNzfllPSJc) | 1 đèn chính `99%`, xoay quanh `3D Cursor`, tỷ lệ neon `10:1` |
| 6 | [3 Easy Lighting Setups](https://www.youtube.com/watch?v=FYJb10NIMH8) | Main Spot `80%`, Rim `Light Falloff → Map Range (Ease)`, cấm nắng sau lưng camera |
| 7 | [Easy Method For Epic Lighting In Blender](https://www.youtube.com/watch?v=dCfUSEIZI1M) | `Spot` vs `Point/Area`, `Volume Bounces = 2`, 4D Noise Gobo |
| 8 | [How to Make DARK Environments in Blender](https://www.youtube.com/watch?v=7Q-Fa44TfQM) | Tránh AgX Punchy bóp đen, weight-painted puddles, 3D vignette |
| 9 | [Get Better Lighting in Blender With This Easy Trick](https://www.youtube.com/watch?v=zFNarA1KAxo) | Fake Bounce (`Radius >= 1m`, `≤160W`), tắt `Volume Scatter`, `Glossy`, `Multiple Importance` |
| 10 | [How to get nice colors in your renders](https://www.youtube.com/watch?v=jucYjbPVvjY) | Tỷ lệ màu `70–80% / ≤25%`, saturation phi tuyến |
