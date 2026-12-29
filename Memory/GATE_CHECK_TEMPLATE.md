# GATE CHECK — `<TÊN_DỰ_ÁN>`

> **Mục đích:** Neo lại các **HARD RULES** ngay cuối context trước mỗi Cổng duyệt (chống quên sau `/compact`, phiên dài hoặc restart server).  
> **Cách dùng:** Copy file này vào `01_Projects\<TÊN_DỰ_ÁN>\GATE_CHECK.md`. Trước khi dừng xin duyệt ở mỗi Cổng, AI **phải** tick `[x]` và ghi bằng chứng cụ thể (đường dẫn ảnh, số đo, tên asset).

---

## CỔNG #0 — Reference Gate (Pha 0)
- [ ] Đã xuất ảnh `Master Reference` đúng tỉ lệ **Cine `2.39:1`** → đường dẫn: `...`
- [ ] Đủ **4–5 bậc chiều sâu**, không tường cụt / nền trắng rỗng (Rule #4)
- [ ] Gu sáng đúng **High-Contrast Soft Luminous / Crystal Clarity**, không film look (Rule #9)
- [ ] **Người dùng đã duyệt OK** *(ghi ngày)*: `...`

## CỔNG #1 — Model Gate (Pha 2)
- [ ] Đã mở xem trực tiếp ảnh preview trong `Model\_Asset_Catalog\` (`read_file`, **không đoán tên file**)
- [ ] Đúng thứ tự **Rule #1**: `(1) Model\ & Fab / Poly Haven` → `(2b) Sketchfab / BlenderKit` → `(3) Kitbash` → `(4) Tự nặn cuối cùng`
- [ ] Mọi thao tác tìm/tải web đã dùng **subagent `browser` (`/browser`)** *(không gọi API thô/`curl`)*
- [ ] Không dùng asset gắn cờ `SKIP_MISSING_TEX`; đã relink nếu là `RECOVERABLE_TEX`
- [ ] Đã render preview cập nhật `_Asset_Catalog\` cho model mới *(nếu có)*
- [ ] **Người dùng đã duyệt OK** *(ghi ngày)*: `...`

## CỔNG #2 — CLAY + MIST Gate (Pha 4)
- [ ] Đã chạy `scripts/validate_gate.py --gate gate2` → kết quả: **`PASS` (`fail=0`)**
  *(dán tóm tắt output hoặc ghi rõ từng dòng `[WARN]`)*
- [ ] `Assets_Source` đã ẩn đệ quy (`hide_render = True`)
- [ ] Đã xem trực tiếp bằng `read_file`: `01_clay.png` (rõ AO, giữ Alpha lá, không lọt màu phụ) + `02_mist.png` (đủ 4–5 bậc)
- [ ] Đã xem **3 góc cận cảnh Hero** (chính diện, trái 3/4, phải 3/4) — **0 lỗi hở lưới / cắt chi**
- [ ] Flood-fill kiểm tra `02_mist.png`: **`0` pixel lọt trời (`> 0.60`)** trong silhouette Hero
- [ ] **Người dùng đã duyệt OK** *(ghi ngày)*: `...`

## CHỐT FINAL — RAW + COMP + Breakdown (Pha 5–7)
- [ ] Đã áp dụng chuẩn thống nhất **`Memory/reference-lighting.md v3.0`** (`apply_unified_backlit_lighting`):
  - World xanh-ngọc sâu `(0.12, 0.20, 0.24) × 0.22` | Split `LGT_Key_DappledSun` (`SPOT 38°`, không gobo) vs `LGT_Back_HazeShaft` (`1.25×`, `GOBO_Canopy_Shafts` riêng) | `LGT_Bounce_Cool` (`0.273%` Key, tắt glossy/vol)
  - `scene_scale`: `...` | `WB`: `6500K` | View Transform: `AgX - Base Contrast` | `DoF`: `f/1.6` (lá tối framing 2 góc)
  - `volume_biased`: `False` (unbiased) | `volume_bounces`: `8–16` | `texture_limit_render`: `'OFF'` (`use_simplify=False`)
  - `COMP_04 preset`: `cinematic_backlit` *(mặc định)* | `ENABLE_MIST`: `0` *(khi có 3D `VOL_Atmosphere_Box`)* | `ENABLE_VIGNETTE`: `0` *(không grain / LUT / chromatic aberration)*
- [ ] Đã chạy `scripts/validate_gate.py --gate final` → kết quả: **`PASS` (`fail=0`)**
- [ ] Đã tồn tại & mở kiểm tra trực tiếp bằng `read_file` đủ **5 file** trong `renders\`:
  - [ ] `01_clay.png`
  - [ ] `02_mist.png`
  - [ ] `03_raw.png`
  - [ ] `04_comp.png`
  - [ ] `00_breakdown_4pass.png`
- [ ] Đã dọn `.blend` (`purge_orphans`, relative paths)
