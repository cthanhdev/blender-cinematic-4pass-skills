"""Blender 5.3.1 4-Pass Pipeline Helpers (CLAY -> MIST -> RAW -> COMP + Breakdown 2x2).

Implements the repository's original Rule #6 & `blender-clay-mist` architecture
100% natively on Blender 5.3.1 (WITHOUT altering the repository's lighting rules):
- Alpha-preserving CLAY override (`get_or_create_clay_mat`, `apply_clay_override_context`)
  that neutralizes `Subsurface`/`Translucent` tint while preserving leaf/grass Alpha.
- MIST 4-5 tier depth configuration (`configure_mist_pass`) with `INVERSE_QUADRATIC`
  support for deep exteriors and `transparent_max_bounces >= 16`.
- `VL_CleanPasses` View Layer setup + `COMP_04_ATMOSPHERIC_MASTER` 6-module
  Compositor using verified Blender 5.3.1 APIs:
  - `CompositorNodeGlare` `Quality = 'High'` (Title Case)
  - `CompositorNodeColorBalance` `Type = 'Lift/Gamma/Gain'` via RGBA sockets
  - Independent `Env` Sky Mask (NEVER raw Mist)
- Automatic 2x2 Breakdown composer (`compose_breakdown_2x2` -> `00_breakdown_4pass.png`).
"""

from __future__ import annotations

import contextlib
import os
from typing import Iterator

import bpy


# ---------------------------------------------------------------------------
# 1. Alpha-Preserving CLAY Override
# ---------------------------------------------------------------------------

def get_or_create_clay_mat(
    name: str = "MAT_Clay_Neutral",
    ao_dist: float = 2.5,
) -> bpy.types.Material:
    """Create or retrieve the neutral CLAY material with subtle AO crevice darkening."""
    mat = bpy.data.materials.get(name)
    if mat is not None:
        return mat
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    out.location = (420, 0)
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.location = (120, 0)
    bsdf.inputs["Roughness"].default_value = 0.65
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.35

    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.location = (-380, 0)
    ao.samples = 16
    ao.inputs["Distance"].default_value = float(ao_dist)
    ao.inputs["Color"].default_value = (0.52, 0.52, 0.52, 1.0)

    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.location = (-140, 0)
    ramp.color_ramp.elements[0].position = 0.15
    ramp.color_ramp.elements[0].color = (0.18, 0.18, 0.18, 1.0)
    ramp.color_ramp.elements[1].position = 0.90
    ramp.color_ramp.elements[1].color = (0.58, 0.58, 0.58, 1.0)

    nt.links.new(ao.outputs["AO"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def _material_has_alpha_cutout(mat: bpy.types.Material) -> bool:
    if not mat or not mat.use_nodes or not mat.node_tree:
        return False
    for node in mat.node_tree.nodes:
        if node.type == "BSDF_TRANSPARENT":
            return True
        if node.type == "BSDF_PRINCIPLED":
            a_inp = node.inputs.get("Alpha")
            if a_inp and (a_inp.is_linked or a_inp.default_value < 0.99):
                return True
    return False


def _make_alpha_preserving_clay_clone(mat: bpy.types.Material) -> bpy.types.Material:
    """Clone an alpha-cutout material into a temporary CLAY version that keeps
    its exact Alpha/Transparent silhouette while neutralizing Base Color,
    Translucent, Subsurface, and Emission to neutral clay grey.
    """
    clone = mat.copy()
    clone.name = f"TMP_CLAY_{mat.name}"
    nt = clone.node_tree
    if not nt:
        return clone

    grey = (0.48, 0.48, 0.48, 1.0)
    for node in nt.nodes:
        if node.type == "BSDF_PRINCIPLED":
            bc = node.inputs.get("Base Color")
            if bc:
                for lk in list(bc.links):
                    nt.links.remove(lk)
                bc.default_value = grey
            em = node.inputs.get("Emission Color")
            if em:
                for lk in list(em.links):
                    nt.links.remove(lk)
                em.default_value = (0.0, 0.0, 0.0, 1.0)
            em_s = node.inputs.get("Emission Strength")
            if em_s:
                em_s.default_value = 0.0
            rgh = node.inputs.get("Roughness")
            if rgh:
                for lk in list(rgh.links):
                    nt.links.remove(lk)
                rgh.default_value = 0.65
        elif node.type in ("BSDF_TRANSLUCENT", "SUBSURFACE_SCATTERING", "EMISSION"):
            col = node.inputs.get("Color")
            if col:
                for lk in list(col.links):
                    nt.links.remove(lk)
                col.default_value = grey
    return clone


def _material_is_volume_only(mat: bpy.types.Material) -> bool:
    """Return True if material outputs solely to Volume (god-ray beams, fog wisps)."""
    if not mat or not mat.use_nodes or not mat.node_tree:
        return False
    out = next((n for n in mat.node_tree.nodes if n.type == "OUTPUT_MATERIAL" and n.is_active_output), None)
    if out is None:
        out = next((n for n in mat.node_tree.nodes if n.type == "OUTPUT_MATERIAL"), None)
    if out is None:
        return False
    surf = out.inputs.get("Surface")
    vol = out.inputs.get("Volume")
    return bool(vol and vol.is_linked and (not surf or not surf.is_linked))


def _is_in_excluded_collection(obj: bpy.types.Object, exclude_names: set[str]) -> bool:
    if not exclude_names:
        return False
    parent_map: dict[bpy.types.Collection, list[bpy.types.Collection]] = {}
    for col in bpy.data.collections:
        for child in col.children:
            parent_map.setdefault(child, []).append(col)
    stack = list(obj.users_collection)
    visited: set[int] = set()
    while stack:
        col = stack.pop()
        cid = col.as_pointer()
        if cid in visited:
            continue
        visited.add(cid)
        if col.name in exclude_names:
            return True
        stack.extend(parent_map.get(col, ()))
    return False


@contextlib.contextmanager
def apply_clay_override_context(
    scene: bpy.types.Scene,
    ao_dist: float = 2.5,
    exclude_collections: tuple[str, ...] = ("COL_Volumetrics", "COL_FogCards", "Assets_Source"),
) -> Iterator[None]:
    """Context manager that temporarily swaps scene materials to Alpha-preserving
    CLAY and guarantees 100% restoration on exit.

    Automatically hides/skips volumetric helper bounds (`COL_Volumetrics`,
    `COL_FogCards`, and volume-only materials) so god-ray cubes never turn into
    giant solid white boxes on `01_clay.png`.
    """
    clay_mat = get_or_create_clay_mat(ao_dist=ao_dist)
    snapshot: list[tuple[bpy.types.Object, list[bpy.types.Material | None]]] = []
    hidden_helpers: list[tuple[bpy.types.Object, bool]] = []
    alpha_clones: dict[int, bpy.types.Material] = {}
    exclude_set = set(exclude_collections)

    try:
        for obj in scene.objects:
            if obj.type != "MESH" or obj.data is None or obj.hide_render:
                continue
            orig = [slot.material for slot in obj.material_slots]
            is_helper = _is_in_excluded_collection(obj, exclude_set) or (
                orig and all(m is not None and _material_is_volume_only(m) for m in orig)
            )
            if is_helper:
                hidden_helpers.append((obj, obj.hide_render))
                obj.hide_render = True
                continue
            snapshot.append((obj, orig))
            if not obj.material_slots:
                obj.data.materials.append(clay_mat)
                continue
            for idx, mat in enumerate(orig):
                if mat is None:
                    obj.material_slots[idx].material = clay_mat
                elif _material_has_alpha_cutout(mat):
                    mid = mat.as_pointer()
                    if mid not in alpha_clones:
                        alpha_clones[mid] = _make_alpha_preserving_clay_clone(mat)
                    obj.material_slots[idx].material = alpha_clones[mid]
                else:
                    obj.material_slots[idx].material = clay_mat
        yield
    finally:
        for obj, prev_hide in hidden_helpers:
            obj.hide_render = prev_hide
        for obj, orig in snapshot:
            if not orig:
                obj.data.materials.clear()
                continue
            for idx, mat in enumerate(orig):
                if idx < len(obj.material_slots):
                    obj.material_slots[idx].material = mat
        for clone in alpha_clones.values():
            if clone.users == 0:
                bpy.data.materials.remove(clone)


# ---------------------------------------------------------------------------
# 2. MIST Pass Configuration (4-5 Depth Tiers)
# ---------------------------------------------------------------------------

def configure_mist_pass(
    scene: bpy.types.Scene,
    d_fg: float,
    d_far: float,
    falloff: str | None = None,
) -> dict[str, object]:
    """Configure Mist Pass & camera clip planes per Rule #6 & reference-4pass.md."""
    cam = scene.camera
    if cam is None:
        raise ValueError("Scene has no active camera.")

    main_vl = next(
        (vl for vl in scene.view_layers if vl.name != "VL_CleanPasses"),
        scene.view_layers[0],
    )
    main_vl.use_pass_mist = True
    cam.data.show_mist = True
    cam.data.clip_start = max(0.1, float(d_fg) * 0.25)
    cam.data.clip_end = max(float(d_far) * 1.5, 500.0)

    if scene.render.engine == "CYCLES":
        scene.cycles.transparent_max_bounces = max(16, scene.cycles.transparent_max_bounces)

    if scene.world is None:
        scene.world = bpy.data.worlds.new("World")
    mist = scene.world.mist_settings
    mist.use_mist = True
    mist.start = max(0.1, float(d_fg) * 0.85)
    mist.depth = max(1.0, float(d_far) - mist.start)
    mist.falloff = falloff or ("INVERSE_QUADRATIC" if d_far > 150.0 else "QUADRATIC")

    return {
        "start": mist.start,
        "depth": mist.depth,
        "falloff": mist.falloff,
        "clip_start": cam.data.clip_start,
        "clip_end": cam.data.clip_end,
    }


# ---------------------------------------------------------------------------
# 3. VL_CleanPasses + COMP_04_ATMOSPHERIC_MASTER (Blender 5.3.1 Verified API)
# ---------------------------------------------------------------------------

def ensure_clean_passes_view_layer(
    scene: bpy.types.Scene,
    exclude_collections: tuple[str, ...] = ("COL_Volumetrics", "COL_FogCards", "Assets_Source"),
) -> bpy.types.ViewLayer:
    """Create or update `VL_CleanPasses` for speckle-free Mist, AO, and Env Sky Mask."""
    vl = scene.view_layers.get("VL_CleanPasses")
    if vl is None:
        vl = scene.view_layers.new("VL_CleanPasses")
    vl.samples = 16
    vl.use_pass_mist = True
    vl.use_pass_ambient_occlusion = True
    vl.use_pass_environment = True

    exclude_set = set(exclude_collections)

    def _walk_lc(lc: bpy.types.LayerCollection) -> None:
        if lc.collection.name in exclude_set:
            lc.exclude = True
        for child in lc.children:
            _walk_lc(child)

    _walk_lc(vl.layer_collection)
    return vl


def _find_rgba_socket(node: bpy.types.Node, name: str):
    for inp in node.inputs:
        if inp.name == name and inp.type == "RGBA":
            return inp
    return node.inputs.get(name)


def setup_comp_04_master(
    scene: bpy.types.Scene,
    mist_color: tuple[float, float, float, float] = (0.663, 0.725, 0.710, 1.0),
    mist_strength: float = 0.25,
    ao_strength: float = 0.10,
    glow_strength: float = 0.20,
    glow_threshold: float = 1.4,
    vignette_strength: float = 0.03,
) -> bpy.types.NodeTree:
    """Build Blender 5.3.1-safe `COMP_04_ATMOSPHERIC_MASTER` on
    `scene.compositing_node_group` with:
    - Independent `Env` Sky Mask (never raw Mist)
    - `CompositorNodeGlare` `Quality = 'High'`
    - `CompositorNodeColorBalance` `Type = 'Lift/Gamma/Gain'` via RGBA sockets
    - Gentle non-crushing defaults preserving `03_raw.png` clarity.
    """
    ensure_clean_passes_view_layer(scene)

    main_vl = next(
        (vl for vl in scene.view_layers if vl.name != "VL_CleanPasses"),
        scene.view_layers[0],
    )
    main_vl.use_pass_mist = True
    main_vl.use_pass_ambient_occlusion = True
    main_vl.use_pass_environment = True

    ng_name = "COMP_04_ATMOSPHERIC_MASTER"
    nt = bpy.data.node_groups.get(ng_name)
    if nt is not None:
        bpy.data.node_groups.remove(nt)
    nt = bpy.data.node_groups.new(ng_name, "CompositorNodeTree")
    nt.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    scene.compositing_node_group = nt

    nodes = nt.nodes
    links = nt.links

    rl_main = nodes.new("CompositorNodeRLayers")
    rl_main.scene = scene
    rl_main.layer = main_vl.name
    rl_main.location = (-1000, 260)

    rl_clean = nodes.new("CompositorNodeRLayers")
    rl_clean.scene = scene
    rl_clean.layer = "VL_CleanPasses"
    rl_clean.location = (-1000, -140)

    # 1. Independent Sky Mask from Env/Environment pass (fallback to Alpha if needed; NEVER raw Mist)
    env_sock = rl_clean.outputs.get("Env") or rl_clean.outputs.get("Environment")
    if env_sock is not None:
        n_env_bw = nodes.new("CompositorNodeRGBToBW")
        n_env_bw.location = (-720, -260)
        links.new(env_sock, n_env_bw.inputs["Image"])

        n_sky_gt = nodes.new("ShaderNodeMath")
        n_sky_gt.operation = "GREATER_THAN"
        n_sky_gt.location = (-520, -260)
        links.new(n_env_bw.outputs["Val"], n_sky_gt.inputs[0])
        n_sky_gt.inputs[1].default_value = 0.001

        # Invert Sky Mask -> Geo Mask (1 on geometry, 0 on sky so Sky AO Influence = 0%)
        n_geo_mask = nodes.new("ShaderNodeMath")
        n_geo_mask.operation = "SUBTRACT"
        n_geo_mask.use_clamp = True
        n_geo_mask.location = (-320, -260)
        n_geo_mask.inputs[0].default_value = 1.0
        links.new(n_sky_gt.outputs["Value"], n_geo_mask.inputs[1])
        geo_mask_out = n_geo_mask.outputs["Value"]
    else:
        geo_mask_out = rl_clean.outputs["Alpha"]

    # 2. Mist Grading (masked to geometry, never #FFFFFF)
    n_mist_fac = nodes.new("ShaderNodeMath")
    n_mist_fac.operation = "MULTIPLY"
    n_mist_fac.use_clamp = True
    n_mist_fac.location = (-320, 40)
    links.new(rl_clean.outputs["Mist"], n_mist_fac.inputs[0])
    n_mist_fac.inputs[1].default_value = float(mist_strength)

    n_mist_geo = nodes.new("ShaderNodeMath")
    n_mist_geo.operation = "MULTIPLY"
    n_mist_geo.use_clamp = True
    n_mist_geo.location = (-120, 40)
    links.new(n_mist_fac.outputs["Value"], n_mist_geo.inputs[0])
    links.new(geo_mask_out, n_mist_geo.inputs[1])

    n_mist_mix = nodes.new("ShaderNodeMix")
    n_mist_mix.data_type = "RGBA"
    n_mist_mix.clamp_factor = True
    n_mist_mix.location = (80, 220)
    links.new(n_mist_geo.outputs["Value"], n_mist_mix.inputs["Factor"])
    links.new(rl_main.outputs["Image"], n_mist_mix.inputs["A"])
    n_mist_mix.inputs["B"].default_value = mist_color

    # 3. AO Integration (Sky Influence = 0%)
    n_ao_fac = nodes.new("ShaderNodeMath")
    n_ao_fac.operation = "MULTIPLY"
    n_ao_fac.use_clamp = True
    n_ao_fac.location = (80, -140)
    links.new(geo_mask_out, n_ao_fac.inputs[0])
    n_ao_fac.inputs[1].default_value = float(ao_strength)

    ao_sock = rl_clean.outputs.get("Ambient Occlusion") or rl_clean.outputs.get("AO")
    n_ao_mix = nodes.new("ShaderNodeMix")
    n_ao_mix.data_type = "RGBA"
    n_ao_mix.blend_type = "MULTIPLY"
    n_ao_mix.clamp_factor = True
    n_ao_mix.location = (300, 220)
    links.new(n_ao_fac.outputs["Value"], n_ao_mix.inputs["Factor"])
    links.new(n_mist_mix.outputs["Result"], n_ao_mix.inputs["A"])
    if ao_sock is not None:
        links.new(ao_sock, n_ao_mix.inputs["B"])
    else:
        n_ao_mix.inputs["B"].default_value = (1.0, 1.0, 1.0, 1.0)

    # 4. Atmospheric Fog Glow (Blender 5.3.1: Quality='High')
    n_glare = nodes.new("CompositorNodeGlare")
    n_glare.location = (520, 220)
    if "Type" in n_glare.inputs:
        n_glare.inputs["Type"].default_value = "Fog Glow"
    if "Quality" in n_glare.inputs:
        n_glare.inputs["Quality"].default_value = "High"
    if "Threshold" in n_glare.inputs:
        n_glare.inputs["Threshold"].default_value = float(glow_threshold)
    if "Strength" in n_glare.inputs:
        n_glare.inputs["Strength"].default_value = float(glow_strength)
    links.new(n_ao_mix.outputs["Result"], n_glare.inputs["Image"])

    # 5. Clean Color Balance (Blender 5.3.1: Type='Lift/Gamma/Gain', RGBA sockets)
    n_cb = nodes.new("CompositorNodeColorBalance")
    n_cb.location = (740, 220)
    if "Type" in n_cb.inputs:
        n_cb.inputs["Type"].default_value = "Lift/Gamma/Gain"
    lift_sock = _find_rgba_socket(n_cb, "Lift")
    gamma_sock = _find_rgba_socket(n_cb, "Gamma")
    gain_sock = _find_rgba_socket(n_cb, "Gain")
    if lift_sock is not None:
        lift_sock.default_value = (1.0, 1.0, 1.0, 1.0)
    if gamma_sock is not None:
        gamma_sock.default_value = (1.0, 1.0, 1.0, 1.0)
    if gain_sock is not None:
        gain_sock.default_value = (1.0, 1.0, 1.0, 1.0)
    links.new(n_glare.outputs["Image"], n_cb.inputs["Image"])

    # 6. Subtle Vignette (clamped gentle <= 0.05) + Group Output
    vig_clamped = max(0.0, min(0.05, float(vignette_strength)))
    n_ell = nodes.new("CompositorNodeEllipseMask")
    n_ell.location = (520, -140)
    if "Size" in n_ell.inputs:
        n_ell.inputs["Size"].default_value = (0.85, 0.85)
    n_blur = nodes.new("CompositorNodeBlur")
    n_blur.location = (740, -140)
    if "Size" in n_blur.inputs:
        n_blur.inputs["Size"].default_value = (220.0, 220.0)
    links.new(n_ell.outputs["Mask"], n_blur.inputs["Image"])

    n_inv_vig = nodes.new("ShaderNodeMath")
    n_inv_vig.operation = "SUBTRACT"
    n_inv_vig.use_clamp = True
    n_inv_vig.location = (940, -140)
    n_inv_vig.inputs[0].default_value = 1.0
    links.new(n_blur.outputs["Image"], n_inv_vig.inputs[1])

    n_vig_fac = nodes.new("ShaderNodeMath")
    n_vig_fac.operation = "MULTIPLY"
    n_vig_fac.use_clamp = True
    n_vig_fac.location = (1120, -140)
    links.new(n_inv_vig.outputs["Value"], n_vig_fac.inputs[0])
    n_vig_fac.inputs[1].default_value = vig_clamped

    n_vig_mix = nodes.new("ShaderNodeMix")
    n_vig_mix.data_type = "RGBA"
    n_vig_mix.blend_type = "MULTIPLY"
    n_vig_mix.clamp_factor = True
    n_vig_mix.location = (1120, 220)
    links.new(n_vig_fac.outputs["Value"], n_vig_mix.inputs["Factor"])
    links.new(n_cb.outputs["Image"], n_vig_mix.inputs["A"])
    n_vig_mix.inputs["B"].default_value = (0.25, 0.25, 0.28, 1.0)

    n_out = nodes.new("NodeGroupOutput")
    n_out.location = (1360, 220)
    links.new(n_vig_mix.outputs["Result"], n_out.inputs["Image"])
    return nt


# ---------------------------------------------------------------------------
# 4. Automatic 2x2 Breakdown Composer (`00_breakdown_4pass.png`)
# ---------------------------------------------------------------------------

def compose_breakdown_2x2(
    clay_path: str,
    mist_path: str,
    raw_path: str,
    comp_path: str,
    output_path: str,
) -> str:
    """Compose a 2x2 `00_breakdown_4pass.png` grid from the 4 pass PNGs.

    Uses Pillow if installed for crisp text labels, and automatically falls back
    to 100% built-in Blender `bpy.data.images` + `numpy` (zero external deps).
    """
    out_abs = os.path.abspath(bpy.path.abspath(output_path))
    os.makedirs(os.path.dirname(out_abs), exist_ok=True)
    paths = [
        ("CLAY", os.path.abspath(bpy.path.abspath(clay_path))),
        ("MIST", os.path.abspath(bpy.path.abspath(mist_path))),
        ("RAW", os.path.abspath(bpy.path.abspath(raw_path))),
        ("COMP", os.path.abspath(bpy.path.abspath(comp_path))),
    ]

    try:
        from PIL import Image, ImageDraw

        imgs = [(label, Image.open(p).convert("RGB")) for label, p in paths]
        w, h = imgs[0][1].size
        canvas = Image.new("RGB", (w * 2, h * 2), (16, 16, 18))
        positions = [(0, 0), (w, 0), (0, h), (w, h)]
        draw = ImageDraw.Draw(canvas)
        for (label, im), (px, py) in zip(imgs, positions):
            if im.size != (w, h):
                im = im.resize((w, h), Image.Resampling.LANCZOS)
            canvas.paste(im, (px, py))
            bx, by = px + 18, py + h - 44
            draw.rectangle([bx - 8, by - 4, bx + 86, by + 24], fill=(12, 12, 14))
            draw.text((bx, by), label, fill=(245, 245, 245))
        canvas.save(out_abs)
        return out_abs
    except ImportError:
        import numpy as np

        loaded = []
        try:
            for _label, p in paths:
                im = bpy.data.images.load(p, check_existing=False)
                loaded.append(im)
            w, h = loaded[0].size
            # Blender image pixels are bottom-up RGBA float [0..1]
            arrs = []
            for im in loaded:
                if tuple(im.size) != (w, h):
                    im.scale(w, h)
                buf = np.empty(w * h * 4, dtype=np.float32)
                im.pixels.foreach_get(buf)
                arrs.append(buf.reshape((h, w, 4)))

            # Top row = CLAY (left) | MIST (right), Bottom row = RAW (left) | COMP (right)
            # In bottom-up coordinates, row 0 is bottom (RAW | COMP), row h is top (CLAY | MIST)
            canvas = np.zeros((h * 2, w * 2, 4), dtype=np.float32)
            canvas[h:2 * h, 0:w, :] = arrs[0]       # CLAY (top-left)
            canvas[h:2 * h, w:2 * w, :] = arrs[1]   # MIST (top-right)
            canvas[0:h, 0:w, :] = arrs[2]           # RAW  (bottom-left)
            canvas[0:h, w:2 * w, :] = arrs[3]       # COMP (bottom-right)

            out_img = bpy.data.images.new("TMP_Breakdown_2x2", width=w * 2, height=h * 2, alpha=False)
            out_img.pixels.foreach_set(canvas.ravel())
            out_img.filepath_raw = out_abs
            out_img.file_format = "PNG"
            out_img.save()
            bpy.data.images.remove(out_img)
        finally:
            for im in loaded:
                bpy.data.images.remove(im)
        return out_abs
