# Chuẩn ánh sáng & màu sắc v3.0: Thống nhất `Cinematic Backlit Dappled-Sun + Optical FX`

> **Một chuẩn ánh sáng DUY NHẤT cho toàn hệ thống** *(thay thế hoàn toàn cấu trúc mâu thuẫn `v2.3` cũ).*
> Mục tiêu: Mọi scene đều đạt đúng **chữ ký thị giác chuẩn mực**: **bóng râm xanh-ngọc lục bảo sâu sạch**, **focal pool ấm-ngà tách bật Hero & mặt rêu/nước**, **tia nắng god-rays chéo xuyên sương sau hậu cảnh tối**, **lá tối tiền cảnh bokeh `f/1.6` tạo khung 3D tự nhiên**, và **Optical FX mờ ảo (`Streaks` + `Fog Glow` + `Sun-Wash Blur` + `SCREEN` Bokeh Flare + Color Filter sạch)** — **KHÔNG film grain, KHÔNG LUT vintage, KHÔNG vignette hậu kỳ, KHÔNG sương kép rửa trôi bóng tối**.

## Lệnh cho AI thực hiện
1. Thứ tự ưu tiên: **yêu cầu riêng của người dùng > chuẩn `v3.0` thống nhất bên dưới > tùy biến theo quy mô cảnh (`scene_scale`)**.
2. **Dùng hàm chuẩn `scripts/blender_4pass_helpers.py → apply_unified_backlit_lighting(scene, hero_loc=..., scene_scale=...)`** để xóa sạch toàn bộ đèn/gobo/volume cũ và dựng đúng rig chuẩn `v3.0` (chỉ 1 dòng gọi).
3. Kết hợp **`configure_cycles_max_quality`** (`use_simplify=False`, `texture_limit_render='OFF'`, `volume_biased=False` unbiased null-scattering, `volume_bounces=8–16`, `transparent_max_bounces>=32`, `OIDN RGB_ALBEDO_NORMAL / HIGH / ACCURATE`).
4. Kết hợp **`setup_comp_04_master(scene)`** (mặc định **`preset="cinematic_backlit"`**, 6 module `GRP_01..GRP_06`, **19 socket thật**, **`ENABLE_MIST=0` khi có 3D `VOL_Atmosphere_Box`**, **`ENABLE_VIGNETTE=0`**).
5. Trước khi giao ảnh, chạy **`scripts/validate_gate.py --gate final`** (`fail=0`, `warn=0`) và đối chiếu checklist mục 7.

---

## 0. Chữ ký thị giác chuẩn (`v3.0` Target Benchmark)

Chỉ số đo trực tiếp trên ảnh chuẩn `1280×536` (`03_lit_fx_comp.png` / tham chiếu người dùng):

| Chỉ số | Giá trị mục tiêu | Ý nghĩa thị giác |
| :--- | :---: | :--- |
| **`p05 / p10`** | **`0.001 / 0.004`** | Vùng tối sâu điện ảnh, không bị nâng thành xám sữa |
| **`p50` (trung vị)** | **`~0.19–0.21`** | Tương phản mạnh, mắt lập tức khóa vào Hero |
| **`p90 / p99`** | **`~0.49–0.51 / ~0.78–0.83`** | Highlight sáng sạch, không cháy bệt mảng |
| **Độ tương phản `p90 / p10`** | **`~80×–130×`** | Tách bật rõ ràng giữa hốc râm và vùng nắng Hero |
| **Màu bóng (`darkRGB`)** | **`[0.002, 0.026, 0.040]`** | Xanh-ngọc lục bảo lạnh sâu *(KHÔNG xám đục `[0.07, 0.16, 0.18]`!)* |
| **Màu trung (`midRGB`)** | **`[0.104, 0.218, 0.203]`** | Mặt nước/rừng râm trong trẻo, giàu chiều sâu |
| **Màu sáng (`hiRGB`)** | **`[0.742, 0.765, 0.663]`** | Hero trắng sạch điểm sắc ấm-ngà dịu dưới nắng |

### 0.1. Luật cứng (Cấm tuyệt đối)
| Cấm | Làm thay thế |
| :--- | :--- |
| **Double Fog** (bật `ENABLE_MIST=1`, `MIST_STRENGTH>0.10` đè lên 3D `VOL_Atmosphere_Box`) | Khi có `VOL_Atmosphere_Box` 3D, **tắt `ENABLE_MIST=0` (`MIST_STRENGTH=0.0`)** — chỉ dùng `Mist Pass` làm atmospheric wash cho cảnh KHÔNG có volume box 3D |
| World ambient xám sáng phẳng (`kelvin(6900) × 0.20` ≈ `0.19` linear!) | **World xanh-ngọc lục bảo cực thấp `(0.12, 0.20, 0.24) × 0.22`** (≈ `[0.026, 0.044, 0.053]` linear) |
| Đèn Bounce quá mạnh (`> 1%` Key) hoặc thêm Rim tùy tiện phá bóng râm | `LGT_Bounce_Cool` chỉ **`~0.27%` Key** (`24 W` / `8800 W`), **tắt `visible_glossy` + `visible_volume_scatter`**, **KHÔNG** đặt thêm `LGT_Rim_*` phá vùng tối bên phải |
| Gobo chắn trước đèn Hero | Tách đôi: `LGT_Key_DappledSun` **KHÔNG có gobo**; `GOBO_Canopy_Shafts` chỉ đặt trước `LGT_Back_HazeShaft` |
| Film grain, LUT vintage, chromatic aberration, lens distortion | Tắt hết |
| Vignette tối 4 góc bằng hậu kỳ | **`ENABLE_VIGNETTE = 0`**; tạo khung tối 3D tự nhiên bằng lá tối tiền cảnh (`DoF f/1.6`) & shadow blocker |
| Lens flare `ADD` cứng như sticker | Chỉ dùng `Mix → SCREEN`, opacity cực mảnh (`0.032–0.048` bokeh orbs, `0.065` veil góc nắng) |

---

## 1. Color Management (Khóa cứng trước khi đặt đèn)
- `scene.view_settings.view_transform = 'AgX'`
- `scene.view_settings.look = 'AgX - Base Contrast'` *(tránh `Punchy`/`Very High Contrast` làm bít chi tiết; chỉ A/B `Khronos PBR Neutral` khi người dùng yêu cầu riêng)*
- `scene.view_settings.exposure = 0.0`
- `scene.view_settings.use_white_balance = True`
- `scene.view_settings.white_balance_temperature = 6500.0`
- `scene.view_settings.white_balance_tint = 0.0`

---

## 2. Rig Ánh Sáng Chuẩn `v3.0` (`apply_unified_backlit_lighting`)

Mọi thông số gốc dưới đây áp dụng cho **`scene_scale = 1.0`** *(sân khấu / khoảng rừng `~10–15 m`)*; hàm `apply_unified_backlit_lighting(scene, hero_loc=..., scene_scale=s)` tự động co giãn vật lý:
- **Năng lượng đèn** $\propto s^2$ *(luật bình phương nghịch đảo)*
- **Vị trí, `shadow_soft_size`, `size`, `GOBO`, `VOL_Atmosphere_Box`** $\propto s$
- **Mật độ `Volume Scatter`** $= 0.030 / s$ *(giữ nguyên độ sâu quang học $\tau = \text{density} \times d$)*

| Thành phần | Tên object | Loại / Thông số gốc (`s = 1.0`) | Tọa độ tương đối so với `hero_loc` | Vai trò & Lưu ý sống còn |
| :--- | :--- | :--- | :--- | :--- |
| **1. World Ambient** | `World_Unified_Backlit_v30` | `Color = (0.12, 0.20, 0.24)`, **`Strength = 0.22`** | — | Nền xanh-ngọc lục bảo cực thấp (`~0.03–0.05` linear), giữ chi tiết nhẹ mà bóng vẫn sâu |
| **2. Key Focal Pool** | `LGT_Key_DappledSun` | `SPOT`, **`8800 W`**, `(1.00, 0.94, 0.83)`, `38°`, `Blend 0.45`, `soft 0.14` | `(-4.6, -1.2, +3.98)` → `(+0.10, +0.05, -0.27)` | Chéo **trước-hông trên-trái**, **KHÔNG gobo** — tạc khối Hero, tạo vũng sáng ấm trên rêu/nước & bóng đổ sắc nét |
| **3. Back Haze Shaft** | `LGT_Back_HazeShaft` | `SPOT`, **`11000 W`** (`1.25×` Key), `(0.86, 0.95, 0.91)`, `58°`, `Blend 0.68`, `soft 0.22` | `(-5.8, +5.4, +4.58)` → `(+1.0, +6.2, +0.48)` | Nắng ngược xiên hậu cảnh quét sáng sương qua cầu/rừng tối tạo god-rays mạnh |
| **4. Canopy Gobo** | `GOBO_Canopy_Shafts` | Plane `(5.0, 4.5, 1.0)`, `TexCoord.Object → Noise(Scale=3.6, Detail=4.0) → Ramp(0.44..0.56) → Mix(Diffuse Đen, Transparent)` | `(-3.2, +5.6, +2.88)` hướng về `back_target` | **CHỈ** chắn trước `LGT_Back_HazeShaft`, **`visible_camera = False`** — cắt vệt tia nắng chéo mượt |
| **5. Cool Bounce Fill** | `LGT_Bounce_Cool` | `AREA`, **`24 W`** (`0.273%` Key), `(0.64, 0.82, 0.96)`, `size 2.6` | `(+2.8, -1.8, +0.48)` → `(0.0, 0.0, +0.03)` | Nhấn lạnh cực nhẹ bên bóng râm — **tắt `visible_glossy`, `visible_volume_scatter`, `visible_camera`** |
| **6. 3D Volume Box** | `VOL_Atmosphere_Box` | Cube `(24, 19, 10)` `BOUNDS`, `Volume Scatter`: `Color (0.86, 0.94, 0.92)`, **`Density 0.030`**, **`Anisotropy 0.80`** | `(0.0, +3.8, +1.68)` | Đặt trong `COL_Volumetrics` (tự ẩn ở `01_clay.png` & `VL_CleanPasses`), **`volume_biased=False`**, **`volume_bounces=8–16`** |

### Bảng quy đổi nhanh theo quy mô cảnh (`scene_scale`)
| Quy mô cảnh | `scene_scale` | `LGT_Key` | `LGT_Back` | `LGT_Bounce` | `VOL Density` |
| :--- | :---: | :---: | :---: | :---: | :---: |
| Sân khấu / rừng nhỏ (`10–15 m`) | **`1.0`** | `8,800 W` | `11,000 W` | `24 W` | `0.0300` |
| Sân đền / suối trung (`25–40 m`) | **`2.5`** | `55,000 W` | `68,750 W` | `150 W` | `0.0120` |
| Ngoại cảnh vừa (`45–60 m`) | **`4.0`** | `140,800 W` | `176,000 W` | `384 W` | `0.0075` |
| Ngoại cảnh rộng (`100 m+`) | **`8.0+`** | `563,200 W+` | `704,000 W+` | `1,536 W+` | `<= 0.0038` *(hoặc tắt 3D box, dùng `Fog Cards` + `ENABLE_MIST=1`)* |

> **Lưu ý HDRI ngoại cảnh rộng (khi bầu trời mở lộ rõ):** Nếu cảnh bắt buộc lộ bầu trời thật ở khoảng cách `100 m+`, dùng HDRI `puresky` Poly Haven (`Model\Packs_Libraries\Poly Haven\`) giữ `Strength = 0.20–0.30` nhuộm lạnh bóng râm, khóa `SUN` chéo trên-trái trùng hướng nắng (`Sun Position`), và vẫn giữ tỉ lệ tương phản `p90/p10` mạnh cùng **`COMP_04 preset="cinematic_backlit"`**.

---

## 3. Tiền cảnh Framing & Shallow `DoF` (Tạo 3D Vignette Tự Nhiên)
- Đặt **2–4 lá/cành tối màu** (`Base Color ~(0.018, 0.042, 0.020)`, `Roughness ~0.34`) ở 2 mép trái/phải trước camera (ưu tiên cụm lá trái gần/rõ hơn tạo chiều sâu bất đối xứng).
- Khóa nét vào tâm Hero (`focus_distance = (hero_loc - cam.location).length`), **`aperture_fstop = 1.6`** (`f/1.6–2.0`).
- **Không** dùng vignette hậu kỳ (`ENABLE_VIGNETTE = 0`) — lá mờ DoF & bóng râm bên phải tự tạo khung điện ảnh tự nhiên.

---

## 4. Vật liệu & Bề mặt Phối Hợp Ánh Sáng `v3.0`
- **Hero trắng/sáng sạch:** `Base Color (0.72, 0.71, 0.69)`, `Roughness 0.38`, `Coat Weight 0.12`, `Coat Roughness 0.28` — nổi bật giữa vũng sáng ấm.
- **Đá rêu ướt:** mặt trên rêu ô-liu `(0.19, 0.28, 0.06)` (`Roughness 0.68`) vs vách đá ướt tối `(0.045, 0.052, 0.048)` (`Roughness 0.26`), Bump `0.55`.
- **Nước suối sâu:** `(0.03, 0.06, 0.07)`, `Roughness 0.06`, `IOR 1.333`, `Specular 0.75`, pha **2 tầng noise bump** (`Scale 2.6 + 14.0 × 0.35`, `Strength 0.24`, `Distance 0.04`).
- **Tàn tích / Hậu cảnh tối:** `(0.06, 0.065, 0.06)`, `Roughness 0.82` — tạo phông đen chắc chắn để tia god-rays & bụi sương cắt sáng cực rõ.
- **Lá xuyên sáng:** nếu dùng tán lá cây mỏng ngược sáng, trộn `Mix Shader(Principled BSDF, Translucent BSDF)` (`Fac 0.2–0.4`), bọc tiếp qua `Transparent BSDF` nếu có kênh `Alpha`.
- **Kính/pha lê không chắn bóng đen:** `Light Path → Is Shadow Ray → Transparent BSDF`.

---

## 5. Max-Quality Cycles (Blender 5.3.1 — Uncapped)
Luôn gọi `scripts/blender_4pass_helpers.py → configure_cycles_max_quality(...)`:
- `use_simplify = False`, `texture_limit = 'OFF'`, `texture_limit_render = 'OFF'`, `gl_texture_limit = 'CLAMP_OFF'`
- **`volume_biased = False`** *(unbiased null-scattering)*, **`volume_bounces = 8–16`**
- **`transparent_max_bounces >= 32`**, `max_bounces = 16`, `diffuse/glossy >= 6`, `transmission >= 12`
- **`OpenImageDenoise`**: `denoising_input_passes = 'RGB_ALBEDO_NORMAL'`, `denoising_quality = 'HIGH'`, `denoising_prefilter = 'ACCURATE'`
- `use_adaptive_sampling = True`, `adaptive_threshold = 0.008`, `filter_width = 1.3`
- **Samples:** `96–128` cho kiểm tra nhanh (`1434×600`), **`512–1024`** cho Final (`1920×804` / 4K `3840×1608`).

---

## 6. Compositor Chuẩn `COMP_04_ATMOSPHERIC_MASTER` (6 Module, 19 Socket Thật)

Hàm `scripts/blender_4pass_helpers.py → setup_comp_04_master(scene)` mặc định kích hoạt **`preset="cinematic_backlit"`**, **bọc `COMP_04_ATMOSPHERIC_MASTER` bên trong `COMP_04_SCENE_ROOT` qua node `COMP_04_MASTER`** *(khắc phục bug gốc Blender 5.3.1: `NodeGroupInput` đặt trực tiếp ở root `scene.compositing_node_group` luôn trả `0.0` thay vì `interface.default_value`!)* theo **đúng thứ tự xử lý quang học**:

1. **`GRP_01_MIST_GRADING`:** Mặc định **`ENABLE_MIST = 0`, `MIST_STRENGTH = 0.0`** khi scene có 3D `VOL_Atmosphere_Box` *(tắt sương kép rửa trôi bóng tối; vẫn nối dây đầy đủ để bật lại `ENABLE_MIST=1` cho cảnh rộng không dùng volume box).*
2. **`GRP_02_SKY_MASK`:** Tách sky mask độc lập từ `VL_CleanPasses` (`Env` / `Alpha`), feather `SKY_MASK_FEATHER = 1.0 px`.
3. **`GRP_03_AO_INTEGRATION`:** Mặc định **`ENABLE_AO = 0`** trong `cinematic_backlit` *(tránh nhân tối kép lên bóng path-traced sâu; giữ wired đầy đủ cho `preset="clean"` hoặc khi muốn tăng crevice).*
4. **`GRP_04_ATMOSPHERIC_GLOW` (4 bước đúng thứ tự quang học):**
   - **`Streaks`:** `CompositorNodeGlare`, `Type='Streaks'`, `Quality='High'`, `Streaks=2`, **`Streaks Angle=-0.35`** *(API Blender 5.3.1)*, `Threshold=1.45`, `Strength=0.22`, `Fade=0.90`.
   - **`Fog Glow`:** `CompositorNodeGlare`, `Type='Fog Glow'`, `Quality='High'`, `Threshold=1.25`, `Strength=0.22`.
   - **Masked Anisotropic Sun-Wash Blur:** `EllipseMask (0.08, 0.90)` size `(0.48, 0.56)` blur `130×(w/1280)` + directional `Blur (72, 18)×(w/1280)` — làm mềm quầng nắng góc trên-trái mà **giữ Hero nét căng**.
   - **Subtle `SCREEN` Bokeh Lens Flare Orbs + Veil** *(đặt TRƯỚC Color Filter để hòa vào grade cuối)*:
     - Orb 1 (emerald-ivory): pos `(0.14, 0.72)`, size `(0.120, 0.285)`, blur `24×(w/1280)`, tint `(0.76, 0.95, 0.82)`, opacity `0.048`
     - Orb 2 (cool-cyan): pos `(0.24, 0.56)`, size `(0.062, 0.148)`, blur `14×(w/1280)`, tint `(0.72, 0.92, 0.98)`, opacity `0.036`
     - Orb 3 (warm glint): pos `(0.35, 0.42)`, size `(0.030, 0.072)`, blur `9×(w/1280)`, tint `(1.00, 0.93, 0.78)`, opacity `0.032`
     - Sun veil (upper-left): pos `(0.04, 0.96)`, size `(0.300, 0.460)`, blur `130×(w/1280)`, tint `(1.00, 0.96, 0.86)`, opacity `0.065`
5. **`GRP_05_COLOR_BALANCE` (Color Filter sạch):**
   - `Bright = -0.5`, `Contrast = 3.0`
   - `Lift = (0.985, 1.000, 1.008)` *(giữ bóng lạnh xanh-ngọc sâu)*
   - `Gamma = (1.000, 1.002, 0.998)` *(giữ midtone trong sạch)*
   - `Gain = (1.045, 1.018, 0.962)` *(chấm ấm-ngà nhẹ cho highlight)*
6. **`GRP_06_VIGNETTE_OUTPUT`:** **`ENABLE_VIGNETTE = 0`**, **`VIGNETTE_STRENGTH = 0.0`**. *(Tắt hẳn film grain, LUT vintage, chromatic aberration.)*

> *Ghi chú tùy chọn:* Nếu một dự án riêng yêu cầu bỏ toàn bộ Optical FX, truyền **`preset="clean"`** (`setup_comp_04_master(scene, preset="clean")`).

---

## 7. Checklist trước khi giao ảnh
- [ ] Đã xóa sạch đèn cũ và dùng `apply_unified_backlit_lighting(...)` đúng `scene_scale`?
- [ ] Tương phản `p90/p10` mạnh (`~60×–130×`), `darkRGB` sâu lạnh (không xám sữa)?
- [ ] `LGT_Key_DappledSun` chiếu thẳng vào Hero (không bị gobo chắn)?
- [ ] `GOBO_Canopy_Shafts` chỉ chắn `LGT_Back_HazeShaft` và `visible_camera = False`?
- [ ] `LGT_Bounce_Cool` yếu (`~0.27%` Key), đã tắt `visible_glossy` + `visible_volume_scatter`?
- [ ] Không bật **Double Fog** (`ENABLE_MIST = 0` khi có `VOL_Atmosphere_Box`)?
- [ ] Lá tối tiền cảnh framing bokeh ở `DoF f/1.6`, **`ENABLE_VIGNETTE = 0`**?
- [ ] Zoom `100%`: Hero nét căng, god-rays mượt không speckles, flare mờ ảo tự nhiên (`SCREEN`)?
- [ ] `scripts/validate_gate.py --gate final` đạt **`PASS (fail=0, warn=0)`**?
