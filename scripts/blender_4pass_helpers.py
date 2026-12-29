"""Blender 5.3.1 4-Pass Pipeline Helpers (CLAY -> MIST -> RAW -> COMP + Breakdown 2x2).

Implements the repository's Rule #6 & `blender-clay-mist` architecture
100% natively on Blender 5.3.1 (WITHOUT altering the repository's lighting rules):
- Recursive Alpha-preserving CLAY override (`get_or_create_clay_mat`,
  `apply_clay_override_context`) that traverses nested `ShaderNodeGroup` trees
  (e.g. Poly Haven vegetation assets) via safe temporary group clones,
  neutralizing `Base Color`/`Subsurface`/`Translucent`/`Emission` while
  preserving exact leaf/grass Alpha silhouettes and cleaning up all temp data.
- MIST 4-5 tier depth configuration (`configure_mist_pass`) with
  `INVERSE_QUADRATIC` support for deep exteriors and `transparent_max_bounces >= 32`.
- Uncapped max-quality Cycles helper (`configure_cycles_max_quality`) disabling
  `use_simplify`/`texture_limit_render`, using unbiased null-scattering volumes
  (`volume_biased=False`, `volume_bounces=8`), `transparent_max_bounces>=32`,
  and `OpenImageDenoise (RGB_ALBEDO_NORMAL, HIGH, ACCURATE)`.
- `VL_CleanPasses` View Layer setup (`32 spp`) + full 6-module `COMP_04_ATMOSPHERIC_MASTER`
  (`GRP_01_MIST_GRADING` -> `GRP_06_VIGNETTE_OUTPUT`) with 19 real wired
  control sockets (`preset="clean" | "cinematic_backlit"`, zero dummy sockets),
  verified Blender 5.3.1 APIs:
  - `CompositorNodeGlare` `Quality = 'High'` (Title Case)
  - `CompositorNodeColorBalance` `Type = 'Lift/Gamma/Gain'` via RGBA sockets
  - Independent `Env` Sky Mask (NEVER raw Mist) with `SKY_MASK_FEATHER`
  - Resolution-relative Vignette blur centered on `hero_center`.
- Automatic 2x2 Breakdown composer (`compose_breakdown_2x2` -> `00_breakdown_4pass.png`)
  with crisp labels in both Pillow AND zero-dependency `numpy` fallback modes.
"""

from __future__ import annotations

import contextlib
import os
from typing import Iterator

import bpy


# ---------------------------------------------------------------------------
# 1. Recursive Alpha-Preserving CLAY Override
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


def _tree_has_alpha_cutout(
    nt: bpy.types.NodeTree | None,
    visited: set[int],
) -> bool:
    """Recursively detect alpha-cutout or Transparent BSDF nodes in a shader tree."""
    if nt is None:
        return False
    tid = nt.as_pointer()
    if tid in visited:
        return False
    visited.add(tid)

    for node in nt.nodes:
        if node.type == "BSDF_TRANSPARENT":
            return True
        if node.type == "BSDF_PRINCIPLED":
            a_inp = node.inputs.get("Alpha")
            if a_inp and (a_inp.is_linked or a_inp.default_value < 0.99):
                return True
        elif node.type == "GROUP" and node.node_tree is not None:
            if _tree_has_alpha_cutout(node.node_tree, visited):
                return True
    return False


def _material_has_alpha_cutout(mat: bpy.types.Material | None) -> bool:
    if not mat or not mat.use_nodes or not mat.node_tree:
        return False
    return _tree_has_alpha_cutout(mat.node_tree, set())


def _neutralize_shader_tree_recursive(
    nt: bpy.types.NodeTree,
    group_cache: dict[int, bpy.types.NodeTree],
    grey: tuple[float, float, float, float] = (0.48, 0.48, 0.48, 1.0),
) -> None:
    """Neutralize color/scatter/emission branches in `nt` while preserving Alpha.

    Clones any nested `ShaderNodeGroup.node_tree` into `group_cache` so original
    shared asset node groups are never mutated.
    """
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
                for lk in list(em_s.links):
                    nt.links.remove(lk)
                em_s.default_value = 0.0
            rgh = node.inputs.get("Roughness")
            if rgh:
                for lk in list(rgh.links):
                    nt.links.remove(lk)
                rgh.default_value = 0.65
            # Zero out subsurface tint leakage while keeping clay clean
            for ss_name in ("Subsurface Weight", "Subsurface"):
                ss = node.inputs.get(ss_name)
                if ss and not ss.is_linked:
                    ss.default_value = 0.0
        elif node.type in ("BSDF_TRANSLUCENT", "SUBSURFACE_SCATTERING", "EMISSION"):
            col = node.inputs.get("Color")
            if col:
                for lk in list(col.links):
                    nt.links.remove(lk)
                col.default_value = grey
        elif node.type == "BSDF_DIFFUSE":
            col = node.inputs.get("Color")
            if col:
                for lk in list(col.links):
                    nt.links.remove(lk)
                col.default_value = grey
        elif node.type == "GROUP" and node.node_tree is not None:
            orig_ng = node.node_tree
            oid = orig_ng.as_pointer()
            if oid not in group_cache:
                ng_clone = orig_ng.copy()
                ng_clone.name = f"TMP_CLAY_NG_{orig_ng.name}"
                group_cache[oid] = ng_clone
                _neutralize_shader_tree_recursive(ng_clone, group_cache, grey=grey)
            node.node_tree = group_cache[oid]


def _make_alpha_preserving_clay_clone(
    mat: bpy.types.Material,
    group_cache: dict[int, bpy.types.NodeTree],
) -> bpy.types.Material:
    """Clone an alpha-cutout material into a temporary CLAY version that keeps
    its exact Alpha/Transparent silhouette (even across nested Node Groups)
    while neutralizing Base Color, Diffuse, Translucent, Subsurface, and Emission.
    """
    clone = mat.copy()
    clone.name = f"TMP_CLAY_{mat.name}"
    if clone.node_tree:
        _neutralize_shader_tree_recursive(clone.node_tree, group_cache)
    return clone


def _material_is_volume_only(mat: bpy.types.Material | None) -> bool:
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
    CLAY (recursively traversing nested ShaderNodeGroups) and guarantees 100%
    restoration and temp datablock cleanup on exit.

    Automatically hides volumetric helper bounds (`COL_Volumetrics`,
    `COL_FogCards`, and volume-only materials) so god-ray cubes never turn into
    giant solid white boxes on `01_clay.png`.
    """
    clay_mat = get_or_create_clay_mat(ao_dist=ao_dist)
    snapshot: list[tuple[bpy.types.Object, list[bpy.types.Material | None]]] = []
    hidden_helpers: list[tuple[bpy.types.Object, bool]] = []
    alpha_clones: dict[int, bpy.types.Material] = {}
    group_cache: dict[int, bpy.types.NodeTree] = {}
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
                        alpha_clones[mid] = _make_alpha_preserving_clay_clone(mat, group_cache)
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
        # Remove cloned nested node groups (multiple passes if nested inside each other)
        for _ in range(4):
            removed_any = False
            for oid, ng_clone in list(group_cache.items()):
                if ng_clone.name in bpy.data.node_groups and ng_clone.users == 0:
                    bpy.data.node_groups.remove(ng_clone)
                    group_cache.pop(oid, None)
                    removed_any = True
            if not removed_any:
                break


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
        scene.cycles.transparent_max_bounces = max(32, scene.cycles.transparent_max_bounces)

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


def configure_cycles_max_quality(
    scene: bpy.types.Scene,
    samples: int = 512,
    resolution_4k: bool = False,
    volume_bounces: int = 8,
    transparent_max_bounces: int = 32,
) -> dict[str, object]:
    """Configure uncapped maximum-quality Cycles settings for Blender 5.3.1."""
    scene.render.engine = "CYCLES"
    scene.render.use_simplify = False
    scene.render.resolution_x = 3840 if resolution_4k else 1920
    scene.render.resolution_y = 1608 if resolution_4k else 804
    scene.render.resolution_percentage = 100

    try:
        prefs = bpy.context.preferences.system
        if hasattr(prefs, "gl_texture_limit"):
            prefs.gl_texture_limit = "CLAMP_OFF"
    except Exception:
        pass

    cyc = scene.cycles
    if hasattr(cyc, "texture_limit"):
        cyc.texture_limit = "OFF"
    if hasattr(cyc, "texture_limit_render"):
        cyc.texture_limit_render = "OFF"
    if hasattr(cyc, "volume_biased"):
        cyc.volume_biased = False
    cyc.volume_bounces = max(8, int(volume_bounces))
    cyc.transparent_max_bounces = max(32, int(transparent_max_bounces))
    cyc.max_bounces = max(16, cyc.max_bounces)
    cyc.diffuse_bounces = max(6, cyc.diffuse_bounces)
    cyc.glossy_bounces = max(6, cyc.glossy_bounces)
    cyc.transmission_bounces = max(12, cyc.transmission_bounces)
    cyc.samples = int(samples)
    if hasattr(cyc, "use_adaptive_sampling"):
        cyc.use_adaptive_sampling = True
    if hasattr(cyc, "adaptive_threshold"):
        cyc.adaptive_threshold = 0.008
    cyc.use_denoising = True
    if hasattr(cyc, "denoising_input_passes"):
        cyc.denoising_input_passes = "RGB_ALBEDO_NORMAL"
    if hasattr(cyc, "denoising_quality"):
        cyc.denoising_quality = "HIGH"
    if hasattr(cyc, "denoising_prefilter"):
        cyc.denoising_prefilter = "ACCURATE"
    if hasattr(cyc, "filter_width"):
        cyc.filter_width = 1.3

    return {
        "resolution": f"{scene.render.resolution_x}x{scene.render.resolution_y}",
        "samples": cyc.samples,
        "volume_biased": getattr(cyc, "volume_biased", False),
        "volume_bounces": cyc.volume_bounces,
        "transparent_max_bounces": cyc.transparent_max_bounces,
        "texture_limit_render": getattr(cyc, "texture_limit_render", "OFF"),
        "denoising_quality": getattr(cyc, "denoising_quality", "HIGH"),
    }


# ---------------------------------------------------------------------------
# 3. VL_CleanPasses + 6-Module COMP_04_ATMOSPHERIC_MASTER (Blender 5.3.1 API)
# ---------------------------------------------------------------------------

def ensure_clean_passes_view_layer(
    scene: bpy.types.Scene,
    exclude_collections: tuple[str, ...] = ("COL_Volumetrics", "COL_FogCards", "Assets_Source"),
    samples: int = 32,
) -> bpy.types.ViewLayer:
    """Create or update `VL_CleanPasses` for speckle-free Mist, AO, and Env Sky Mask."""
    vl = scene.view_layers.get("VL_CleanPasses")
    if vl is None:
        vl = scene.view_layers.new("VL_CleanPasses")
    vl.samples = int(samples)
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


def _fresh_comp_group(name: str) -> bpy.types.NodeTree:
    old = bpy.data.node_groups.get(name)
    if old is not None:
        bpy.data.node_groups.remove(old)
    return bpy.data.node_groups.new(name, "CompositorNodeTree")


def _build_grp_01_mist_grading() -> bpy.types.NodeTree:
    ng = _fresh_comp_group("GRP_01_MIST_GRADING")
    iface = ng.interface
    iface.new_socket("Image", in_out="INPUT", socket_type="NodeSocketColor")
    iface.new_socket("Mist", in_out="INPUT", socket_type="NodeSocketFloat")
    iface.new_socket("Geo_Mask", in_out="INPUT", socket_type="NodeSocketFloat")
    s = iface.new_socket("MIST_STRENGTH", in_out="INPUT", socket_type="NodeSocketFloat")
    s.default_value = 0.25
    s = iface.new_socket("MIST_COLOR", in_out="INPUT", socket_type="NodeSocketColor")
    s.default_value = (0.663, 0.725, 0.710, 1.0)
    s = iface.new_socket("MIST_SATURATION", in_out="INPUT", socket_type="NodeSocketFloat")
    s.default_value = 0.85
    s = iface.new_socket("ENABLE_MIST", in_out="INPUT", socket_type="NodeSocketFloat")
    s.default_value = 1.0
    iface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")

    nodes, links = ng.nodes, ng.links
    n_in = nodes.new("NodeGroupInput")
    n_in.location = (-800, 0)
    n_out = nodes.new("NodeGroupOutput")
    n_out.location = (620, 0)

    # Effective factor = Mist * Geo_Mask * MIST_STRENGTH * ENABLE_MIST
    n_m1 = nodes.new("ShaderNodeMath")
    n_m1.operation = "MULTIPLY"
    n_m1.use_clamp = True
    n_m1.location = (-520, -140)
    links.new(n_in.outputs["Mist"], n_m1.inputs[0])
    links.new(n_in.outputs["Geo_Mask"], n_m1.inputs[1])

    n_m2 = nodes.new("ShaderNodeMath")
    n_m2.operation = "MULTIPLY"
    n_m2.use_clamp = True
    n_m2.location = (-340, -140)
    links.new(n_m1.outputs["Value"], n_m2.inputs[0])
    links.new(n_in.outputs["MIST_STRENGTH"], n_m2.inputs[1])

    n_m3 = nodes.new("ShaderNodeMath")
    n_m3.operation = "MULTIPLY"
    n_m3.use_clamp = True
    n_m3.location = (-160, -140)
    links.new(n_m2.outputs["Value"], n_m3.inputs[0])
    links.new(n_in.outputs["ENABLE_MIST"], n_m3.inputs[1])

    # Controlled far desaturation driven by MIST_SATURATION
    n_sat_mix = nodes.new("ShaderNodeMix")
    n_sat_mix.data_type = "FLOAT"
    n_sat_mix.clamp_factor = True
    n_sat_mix.location = (-120, 120)
    links.new(n_m3.outputs["Value"], n_sat_mix.inputs["Factor"])
    n_sat_mix.inputs["A"].default_value = 1.0
    links.new(n_in.outputs["MIST_SATURATION"], n_sat_mix.inputs["B"])

    n_hsv = nodes.new("CompositorNodeHueSat")
    n_hsv.location = (120, 160)
    links.new(n_in.outputs["Image"], n_hsv.inputs["Image"])
    links.new(n_sat_mix.outputs["Result"], n_hsv.inputs["Saturation"])

    # Atmospheric mist tint mix (never #FFFFFF)
    n_mix = nodes.new("ShaderNodeMix")
    n_mix.data_type = "RGBA"
    n_mix.clamp_factor = True
    n_mix.location = (380, 60)
    links.new(n_m3.outputs["Value"], n_mix.inputs["Factor"])
    links.new(n_hsv.outputs["Image"], n_mix.inputs["A"])
    links.new(n_in.outputs["MIST_COLOR"], n_mix.inputs["B"])
    links.new(n_mix.outputs["Result"], n_out.inputs["Image"])
    return ng


def _build_grp_02_sky_mask(has_env_pass: bool) -> bpy.types.NodeTree:
    ng = _fresh_comp_group("GRP_02_SKY_MASK")
    iface = ng.interface
    iface.new_socket("Env", in_out="INPUT", socket_type="NodeSocketColor")
    iface.new_socket("Alpha", in_out="INPUT", socket_type="NodeSocketFloat")
    s = iface.new_socket("SKY_MASK_FEATHER", in_out="INPUT", socket_type="NodeSocketFloat")
    s.default_value = 1.0
    iface.new_socket("Sky_Mask", in_out="OUTPUT", socket_type="NodeSocketFloat")
    iface.new_socket("Geo_Mask", in_out="OUTPUT", socket_type="NodeSocketFloat")

    nodes, links = ng.nodes, ng.links
    n_in = nodes.new("NodeGroupInput")
    n_in.location = (-760, 0)
    n_out = nodes.new("NodeGroupOutput")
    n_out.location = (480, 0)

    if has_env_pass:
        n_env_bw = nodes.new("CompositorNodeRGBToBW")
        n_env_bw.location = (-520, 80)
        links.new(n_in.outputs["Env"], n_env_bw.inputs["Image"])

        n_sky_gt = nodes.new("ShaderNodeMath")
        n_sky_gt.operation = "GREATER_THAN"
        n_sky_gt.location = (-320, 80)
        links.new(n_env_bw.outputs["Val"], n_sky_gt.inputs[0])
        n_sky_gt.inputs[1].default_value = 0.001
        raw_sky_out = n_sky_gt.outputs["Value"]
    else:
        n_sky_inv = nodes.new("ShaderNodeMath")
        n_sky_inv.operation = "SUBTRACT"
        n_sky_inv.use_clamp = True
        n_sky_inv.location = (-320, 80)
        n_sky_inv.inputs[0].default_value = 1.0
        links.new(n_in.outputs["Alpha"], n_sky_inv.inputs[1])
        raw_sky_out = n_sky_inv.outputs["Value"]

    # Feather sky boundary by SKY_MASK_FEATHER px (0.5 - 1.5 px recommended)
    n_comb = nodes.new("ShaderNodeCombineXYZ")
    n_comb.location = (-320, -140)
    links.new(n_in.outputs["SKY_MASK_FEATHER"], n_comb.inputs["X"])
    links.new(n_in.outputs["SKY_MASK_FEATHER"], n_comb.inputs["Y"])

    n_blur = nodes.new("CompositorNodeBlur")
    n_blur.location = (-60, 40)
    links.new(raw_sky_out, n_blur.inputs["Image"])
    if "Size" in n_blur.inputs:
        try:
            links.new(n_comb.outputs["Vector"], n_blur.inputs["Size"])
        except Exception:
            n_blur.inputs["Size"].default_value = (1.0, 1.0)

    n_geo = nodes.new("ShaderNodeMath")
    n_geo.operation = "SUBTRACT"
    n_geo.use_clamp = True
    n_geo.location = (220, -80)
    n_geo.inputs[0].default_value = 1.0
    links.new(n_blur.outputs["Image"], n_geo.inputs[1])

    links.new(n_blur.outputs["Image"], n_out.inputs["Sky_Mask"])
    links.new(n_geo.outputs["Value"], n_out.inputs["Geo_Mask"])
    return ng


def _build_grp_03_ao_integration() -> bpy.types.NodeTree:
    ng = _fresh_comp_group("GRP_03_AO_INTEGRATION")
    iface = ng.interface
    iface.new_socket("Image", in_out="INPUT", socket_type="NodeSocketColor")
    iface.new_socket("AO", in_out="INPUT", socket_type="NodeSocketColor")
    iface.new_socket("Geo_Mask", in_out="INPUT", socket_type="NodeSocketFloat")
    s = iface.new_socket("AO_STRENGTH", in_out="INPUT", socket_type="NodeSocketFloat")
    s.default_value = 0.10
    s = iface.new_socket("ENABLE_AO", in_out="INPUT", socket_type="NodeSocketFloat")
    s.default_value = 1.0
    iface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")

    nodes, links = ng.nodes, ng.links
    n_in = nodes.new("NodeGroupInput")
    n_in.location = (-620, 0)
    n_out = nodes.new("NodeGroupOutput")
    n_out.location = (420, 0)

    # Sky Influence = 0% because factor multiplies Geo_Mask
    n_m1 = nodes.new("ShaderNodeMath")
    n_m1.operation = "MULTIPLY"
    n_m1.use_clamp = True
    n_m1.location = (-320, -140)
    links.new(n_in.outputs["Geo_Mask"], n_m1.inputs[0])
    links.new(n_in.outputs["AO_STRENGTH"], n_m1.inputs[1])

    n_m2 = nodes.new("ShaderNodeMath")
    n_m2.operation = "MULTIPLY"
    n_m2.use_clamp = True
    n_m2.location = (-100, -140)
    links.new(n_m1.outputs["Value"], n_m2.inputs[0])
    links.new(n_in.outputs["ENABLE_AO"], n_m2.inputs[1])

    n_mix = nodes.new("ShaderNodeMix")
    n_mix.data_type = "RGBA"
    n_mix.blend_type = "MULTIPLY"
    n_mix.clamp_factor = True
    n_mix.location = (180, 40)
    links.new(n_m2.outputs["Value"], n_mix.inputs["Factor"])
    links.new(n_in.outputs["Image"], n_mix.inputs["A"])
    links.new(n_in.outputs["AO"], n_mix.inputs["B"])
    links.new(n_mix.outputs["Result"], n_out.inputs["Image"])
    return ng


def _build_grp_04_atmospheric_glow(
    render_width: int = 1920,
    sun_corner: tuple[float, float] = (0.08, 0.90),
) -> bpy.types.NodeTree:
    """Build `GRP_04_ATMOSPHERIC_GLOW` with verified Blender 5.3.1 APIs:
      1. Diagonal anamorphic light blur (`Glare` `Type='Streaks'`, `Streaks Angle`)
      2. Soft `Fog Glow` halo (`Quality='High'`)
      3. Masked anisotropic directional sun-wash blur (preserves Hero sharpness).
    """
    ng = _fresh_comp_group("GRP_04_ATMOSPHERIC_GLOW")
    iface = ng.interface
    iface.new_socket("Image", in_out="INPUT", socket_type="NodeSocketColor")
    s = iface.new_socket("GLOW_STRENGTH", in_out="INPUT", socket_type="NodeSocketFloat")
    s.default_value = 0.22
    s = iface.new_socket("GLOW_THRESHOLD", in_out="INPUT", socket_type="NodeSocketFloat")
    s.default_value = 1.25
    s = iface.new_socket("ENABLE_GLOW", in_out="INPUT", socket_type="NodeSocketFloat")
    s.default_value = 1.0
    s = iface.new_socket("STREAKS_STRENGTH", in_out="INPUT", socket_type="NodeSocketFloat")
    s.default_value = 0.22
    s = iface.new_socket("ENABLE_STREAKS", in_out="INPUT", socket_type="NodeSocketFloat")
    s.default_value = 0.0
    s = iface.new_socket("ENABLE_DIR_BLUR", in_out="INPUT", socket_type="NodeSocketFloat")
    s.default_value = 0.0
    iface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")

    nodes, links = ng.nodes, ng.links
    n_in = nodes.new("NodeGroupInput")
    n_in.location = (-980, 0)
    n_out = nodes.new("NodeGroupOutput")
    n_out.location = (920, 0)

    # 1. Diagonal Streaks (Blender 5.3.1 socket name is 'Streaks Angle', NOT 'Angle Offset')
    n_streak = nodes.new("CompositorNodeGlare")
    n_streak.location = (-660, 180)
    if "Type" in n_streak.inputs:
        n_streak.inputs["Type"].default_value = "Streaks"
    if "Quality" in n_streak.inputs:
        n_streak.inputs["Quality"].default_value = "High"
    if "Threshold" in n_streak.inputs:
        n_streak.inputs["Threshold"].default_value = 1.45
    if "Streaks" in n_streak.inputs:
        n_streak.inputs["Streaks"].default_value = 2
    if "Streaks Angle" in n_streak.inputs:
        n_streak.inputs["Streaks Angle"].default_value = -0.35
    if "Fade" in n_streak.inputs:
        n_streak.inputs["Fade"].default_value = 0.90
    links.new(n_in.outputs["Image"], n_streak.inputs["Image"])
    if "Strength" in n_streak.inputs:
        links.new(n_in.outputs["STREAKS_STRENGTH"], n_streak.inputs["Strength"])

    n_st_mix = nodes.new("ShaderNodeMix")
    n_st_mix.data_type = "RGBA"
    n_st_mix.clamp_factor = True
    n_st_mix.location = (-360, 160)
    links.new(n_in.outputs["ENABLE_STREAKS"], n_st_mix.inputs["Factor"])
    links.new(n_in.outputs["Image"], n_st_mix.inputs["A"])
    links.new(n_streak.outputs["Image"], n_st_mix.inputs["B"])

    # 2. Dreamy Fog Glow halo
    n_glare = nodes.new("CompositorNodeGlare")
    n_glare.location = (-120, 180)
    if "Type" in n_glare.inputs:
        n_glare.inputs["Type"].default_value = "Fog Glow"
    if "Quality" in n_glare.inputs:
        n_glare.inputs["Quality"].default_value = "High"
    links.new(n_st_mix.outputs["Result"], n_glare.inputs["Image"])
    if "Threshold" in n_glare.inputs:
        links.new(n_in.outputs["GLOW_THRESHOLD"], n_glare.inputs["Threshold"])
    if "Strength" in n_glare.inputs:
        links.new(n_in.outputs["GLOW_STRENGTH"], n_glare.inputs["Strength"])

    n_gl_mix = nodes.new("ShaderNodeMix")
    n_gl_mix.data_type = "RGBA"
    n_gl_mix.clamp_factor = True
    n_gl_mix.location = (160, 160)
    links.new(n_in.outputs["ENABLE_GLOW"], n_gl_mix.inputs["Factor"])
    links.new(n_st_mix.outputs["Result"], n_gl_mix.inputs["A"])
    links.new(n_glare.outputs["Image"], n_gl_mix.inputs["B"])

    # 3. Masked Anisotropic Directional Sun-Wash Blur (scaled to render_width)
    scale_f = max(0.35, float(render_width) / 1280.0)
    n_dir_mask = nodes.new("CompositorNodeEllipseMask")
    n_dir_mask.location = (-120, -180)
    if "Position" in n_dir_mask.inputs:
        n_dir_mask.inputs["Position"].default_value = (float(sun_corner[0]), float(sun_corner[1]))
    if "Size" in n_dir_mask.inputs:
        n_dir_mask.inputs["Size"].default_value = (0.48, 0.56)

    n_mask_blur = nodes.new("CompositorNodeBlur")
    n_mask_blur.location = (120, -180)
    if "Size" in n_mask_blur.inputs:
        n_mask_blur.inputs["Size"].default_value = (130.0 * scale_f, 130.0 * scale_f)
    links.new(n_dir_mask.outputs["Mask"], n_mask_blur.inputs["Image"])

    n_dir_fac = nodes.new("ShaderNodeMath")
    n_dir_fac.operation = "MULTIPLY"
    n_dir_fac.use_clamp = True
    n_dir_fac.location = (360, -180)
    links.new(n_mask_blur.outputs["Image"], n_dir_fac.inputs[0])
    links.new(n_in.outputs["ENABLE_DIR_BLUR"], n_dir_fac.inputs[1])

    n_sun_blur = nodes.new("CompositorNodeBlur")
    n_sun_blur.location = (360, -10)
    if "Size" in n_sun_blur.inputs:
        n_sun_blur.inputs["Size"].default_value = (72.0 * scale_f, 18.0 * scale_f)
    links.new(n_gl_mix.outputs["Result"], n_sun_blur.inputs["Image"])

    n_dir_mix = nodes.new("ShaderNodeMix")
    n_dir_mix.data_type = "RGBA"
    n_dir_mix.clamp_factor = True
    n_dir_mix.location = (640, 120)
    links.new(n_dir_fac.outputs["Value"], n_dir_mix.inputs["Factor"])
    links.new(n_gl_mix.outputs["Result"], n_dir_mix.inputs["A"])
    links.new(n_sun_blur.outputs["Image"], n_dir_mix.inputs["B"])

    links.new(n_dir_mix.outputs["Result"], n_out.inputs["Image"])
    return ng


def _build_grp_05_color_balance(
    lift_rgba: tuple[float, float, float, float] = (1.0, 1.0, 1.0, 1.0),
    bright: float = 0.0,
) -> bpy.types.NodeTree:
    ng = _fresh_comp_group("GRP_05_COLOR_BALANCE")
    iface = ng.interface
    iface.new_socket("Image", in_out="INPUT", socket_type="NodeSocketColor")
    s = iface.new_socket("CONTRAST", in_out="INPUT", socket_type="NodeSocketFloat")
    s.default_value = 0.0
    s = iface.new_socket("COLOR_BALANCE", in_out="INPUT", socket_type="NodeSocketColor")
    s.default_value = (1.0, 1.0, 1.0, 1.0)
    iface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")

    nodes, links = ng.nodes, ng.links
    n_in = nodes.new("NodeGroupInput")
    n_in.location = (-560, 0)
    n_out = nodes.new("NodeGroupOutput")
    n_out.location = (480, 0)

    n_bc = nodes.new("CompositorNodeBrightContrast")
    n_bc.location = (-200, 60)
    links.new(n_in.outputs["Image"], n_bc.inputs["Image"])
    if "Bright" in n_bc.inputs:
        n_bc.inputs["Bright"].default_value = float(bright)
    if "Contrast" in n_bc.inputs:
        links.new(n_in.outputs["CONTRAST"], n_bc.inputs["Contrast"])

    n_cb = nodes.new("CompositorNodeColorBalance")
    n_cb.location = (160, 60)
    if "Type" in n_cb.inputs:
        n_cb.inputs["Type"].default_value = "Lift/Gamma/Gain"
    lift_sock = _find_rgba_socket(n_cb, "Lift")
    gamma_sock = _find_rgba_socket(n_cb, "Gamma")
    gain_sock = _find_rgba_socket(n_cb, "Gain")
    if lift_sock is not None:
        lift_sock.default_value = lift_rgba
    if gamma_sock is not None:
        gamma_sock.default_value = (1.0, 1.0, 1.0, 1.0)
    if gain_sock is not None:
        links.new(n_in.outputs["COLOR_BALANCE"], gain_sock)
    links.new(n_bc.outputs["Image"], n_cb.inputs["Image"])
    links.new(n_cb.outputs["Image"], n_out.inputs["Image"])
    return ng


def _build_flare_orb_chain(nodes, links, base_img, flare_fac_out, render_width: int = 1920):
    """Build subtle SCREEN-blended bokeh lens flare orbs + upper-left sun veil."""
    scale_f = max(0.35, float(render_width) / 1280.0)
    orbs = [
        # (pos, size, blur_px, tint_rgba, weight)
        ((0.14, 0.72), (0.120, 0.285), 24.0 * scale_f, (0.76, 0.95, 0.82, 1.0), 0.48),
        ((0.24, 0.56), (0.062, 0.148), 14.0 * scale_f, (0.72, 0.92, 0.98, 1.0), 0.36),
        ((0.35, 0.42), (0.030, 0.072), 9.0 * scale_f,  (1.00, 0.93, 0.78, 1.0), 0.32),
        ((0.04, 0.96), (0.300, 0.460), 130.0 * scale_f, (1.00, 0.96, 0.86, 1.0), 0.65),
    ]
    cur = base_img
    for idx, (pos, sz, bpx, tint, weight) in enumerate(orbs):
        y = -340 - idx * 210
        n_ell = nodes.new("CompositorNodeEllipseMask")
        n_ell.location = (-820, y)
        if "Position" in n_ell.inputs:
            n_ell.inputs["Position"].default_value = pos
        if "Size" in n_ell.inputs:
            n_ell.inputs["Size"].default_value = sz

        n_bl = nodes.new("CompositorNodeBlur")
        n_bl.location = (-600, y)
        if "Size" in n_bl.inputs:
            n_bl.inputs["Size"].default_value = (bpx, bpx)
        links.new(n_ell.outputs["Mask"], n_bl.inputs["Image"])

        n_tint = nodes.new("ShaderNodeMix")
        n_tint.data_type = "RGBA"
        n_tint.blend_type = "MULTIPLY"
        n_tint.clamp_factor = True
        n_tint.location = (-360, y)
        n_tint.inputs["Factor"].default_value = 1.0
        links.new(n_bl.outputs["Image"], n_tint.inputs["A"])
        n_tint.inputs["B"].default_value = tint

        n_wt = nodes.new("ShaderNodeMath")
        n_wt.operation = "MULTIPLY"
        n_wt.use_clamp = True
        n_wt.location = (-140, y)
        links.new(flare_fac_out, n_wt.inputs[0])
        n_wt.inputs[1].default_value = float(weight)

        n_scr = nodes.new("ShaderNodeMix")
        n_scr.data_type = "RGBA"
        n_scr.blend_type = "SCREEN"
        n_scr.clamp_factor = True
        n_scr.location = (100 + idx * 140, 60)
        links.new(n_wt.outputs["Value"], n_scr.inputs["Factor"])
        links.new(cur, n_scr.inputs["A"])
        links.new(n_tint.outputs["Result"], n_scr.inputs["B"])
        cur = n_scr.outputs["Result"]
    return cur


def _build_grp_06_vignette_output(
    hero_center: tuple[float, float] = (0.5, 0.5),
    blur_px: float = 211.0,
    render_width: int = 1920,
) -> bpy.types.NodeTree:
    ng = _fresh_comp_group("GRP_06_VIGNETTE_OUTPUT")
    iface = ng.interface
    iface.new_socket("Image", in_out="INPUT", socket_type="NodeSocketColor")
    s = iface.new_socket("VIGNETTE_STRENGTH", in_out="INPUT", socket_type="NodeSocketFloat")
    s.default_value = 0.0
    s = iface.new_socket("ENABLE_VIGNETTE", in_out="INPUT", socket_type="NodeSocketFloat")
    s.default_value = 0.0
    s = iface.new_socket("FLARE_STRENGTH", in_out="INPUT", socket_type="NodeSocketFloat")
    s.default_value = 0.10
    s = iface.new_socket("ENABLE_FLARE", in_out="INPUT", socket_type="NodeSocketFloat")
    s.default_value = 0.0
    iface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")

    nodes, links = ng.nodes, ng.links
    n_in = nodes.new("NodeGroupInput")
    n_in.location = (-1080, 0)
    n_out = nodes.new("NodeGroupOutput")
    n_out.location = (980, 0)

    # Subtle SCREEN bokeh lens flare along sun diagonal (off by default in 'clean' preset)
    n_fl_fac = nodes.new("ShaderNodeMath")
    n_fl_fac.operation = "MULTIPLY"
    n_fl_fac.use_clamp = True
    n_fl_fac.location = (-600, -180)
    links.new(n_in.outputs["FLARE_STRENGTH"], n_fl_fac.inputs[0])
    links.new(n_in.outputs["ENABLE_FLARE"], n_fl_fac.inputs[1])

    img_flared = _build_flare_orb_chain(nodes, links, n_in.outputs["Image"], n_fl_fac.outputs["Value"], render_width=render_width)

    # Optional subtle vignette (DEFAULT OFF = 0.0; prefer 3D shadow blockers/dark framing leaves)
    n_ell = nodes.new("CompositorNodeEllipseMask")
    n_ell.location = (-140, -140)
    if "Position" in n_ell.inputs:
        n_ell.inputs["Position"].default_value = (float(hero_center[0]), float(hero_center[1]))
    if "Size" in n_ell.inputs:
        n_ell.inputs["Size"].default_value = (0.85, 0.85)

    n_blur = nodes.new("CompositorNodeBlur")
    n_blur.location = (80, -140)
    if "Size" in n_blur.inputs:
        n_blur.inputs["Size"].default_value = (float(blur_px), float(blur_px))
    links.new(n_ell.outputs["Mask"], n_blur.inputs["Image"])

    n_inv = nodes.new("ShaderNodeMath")
    n_inv.operation = "SUBTRACT"
    n_inv.use_clamp = True
    n_inv.location = (280, -140)
    n_inv.inputs[0].default_value = 1.0
    links.new(n_blur.outputs["Image"], n_inv.inputs[1])

    n_str = nodes.new("ShaderNodeMath")
    n_str.operation = "MULTIPLY"
    n_str.use_clamp = True
    n_str.location = (440, -140)
    links.new(n_inv.outputs["Value"], n_str.inputs[0])
    links.new(n_in.outputs["VIGNETTE_STRENGTH"], n_str.inputs[1])

    n_en = nodes.new("ShaderNodeMath")
    n_en.operation = "MULTIPLY"
    n_en.use_clamp = True
    n_en.location = (580, -140)
    links.new(n_str.outputs["Value"], n_en.inputs[0])
    links.new(n_in.outputs["ENABLE_VIGNETTE"], n_en.inputs[1])

    n_mix = nodes.new("ShaderNodeMix")
    n_mix.data_type = "RGBA"
    n_mix.blend_type = "MULTIPLY"
    n_mix.clamp_factor = True
    n_mix.location = (740, 60)
    links.new(n_en.outputs["Value"], n_mix.inputs["Factor"])
    links.new(img_flared, n_mix.inputs["A"])
    n_mix.inputs["B"].default_value = (0.25, 0.25, 0.28, 1.0)
    links.new(n_mix.outputs["Result"], n_out.inputs["Image"])
    return ng


def setup_comp_04_master(
    scene: bpy.types.Scene,
    preset: str = "clean",
    mist_color: tuple[float, float, float, float] = (0.663, 0.725, 0.710, 1.0),
    mist_strength: float = 0.25,
    mist_saturation: float = 0.85,
    ao_strength: float = 0.10,
    sky_mask_feather: float = 1.0,
    glow_strength: float = 0.22,
    glow_threshold: float = 1.25,
    streaks_strength: float = 0.22,
    flare_strength: float = 0.10,
    contrast: float | None = None,
    color_balance: tuple[float, float, float, float] | None = None,
    vignette_strength: float = 0.0,
    hero_center: tuple[float, float] = (0.5, 0.5),
    sun_corner: tuple[float, float] = (0.08, 0.90),
    enable_mist: bool = True,
    enable_ao: bool = True,
    enable_glow: bool = True,
    enable_streaks: bool | None = None,
    enable_dir_blur: bool | None = None,
    enable_flare: bool | None = None,
    enable_vignette: bool = False,
) -> bpy.types.NodeTree:
    """Build full 6-module Blender 5.3.1 `COMP_04_ATMOSPHERIC_MASTER` with
    19 real wired control sockets (zero dummy sockets) and 2 presets:

    - `preset="clean"` (default): crisp, luminous, zero flare/streaks/vignette.
    - `preset="cinematic_backlit"`: enables diagonal `Streaks`, masked
      anisotropic sun-wash blur, delicate `SCREEN` bokeh lens flare orbs, and
      subtle cool-shadow / warm-highlight Color Filter (still zero grain/LUT/vignette).
    """
    is_fx = preset.lower().strip() == "cinematic_backlit"
    if enable_streaks is None:
        enable_streaks = is_fx
    if enable_dir_blur is None:
        enable_dir_blur = is_fx
    if enable_flare is None:
        enable_flare = is_fx
    if contrast is None:
        contrast = 3.0 if is_fx else 0.0
    if color_balance is None:
        color_balance = (1.045, 1.018, 0.962, 1.0) if is_fx else (1.0, 1.0, 1.0, 1.0)
    lift_rgba = (0.985, 1.000, 1.008, 1.0) if is_fx else (1.0, 1.0, 1.0, 1.0)
    bright_val = -0.5 if is_fx else 0.0

    ensure_clean_passes_view_layer(scene)

    main_vl = next(
        (vl for vl in scene.view_layers if vl.name != "VL_CleanPasses"),
        scene.view_layers[0],
    )
    main_vl.use_pass_mist = True
    main_vl.use_pass_ambient_occlusion = True
    main_vl.use_pass_environment = True

    ng_name = "COMP_04_ATMOSPHERIC_MASTER"
    nt = _fresh_comp_group(ng_name)
    iface = nt.interface

    # 19 centralized real control sockets (zero dummy sockets)
    def _in_float(name: str, default: float, min_v: float = 0.0, max_v: float = 1.0):
        s = iface.new_socket(name, in_out="INPUT", socket_type="NodeSocketFloat")
        s.default_value = float(default)
        s.min_value = float(min_v)
        s.max_value = float(max_v)
        return s

    def _in_color(name: str, default: tuple[float, float, float, float]):
        s = iface.new_socket(name, in_out="INPUT", socket_type="NodeSocketColor")
        s.default_value = default
        return s

    _in_float("MIST_STRENGTH", mist_strength, 0.0, 1.0)
    _in_color("MIST_COLOR", mist_color)
    _in_float("MIST_SATURATION", mist_saturation, 0.0, 1.5)
    _in_float("AO_STRENGTH", ao_strength, 0.0, 0.5)
    _in_float("SKY_MASK_FEATHER", sky_mask_feather, 0.0, 5.0)
    _in_float("GLOW_STRENGTH", glow_strength, 0.0, 1.0)
    _in_float("GLOW_THRESHOLD", glow_threshold, 0.1, 10.0)
    _in_float("STREAKS_STRENGTH", streaks_strength, 0.0, 1.0)
    _in_float("FLARE_STRENGTH", max(0.0, min(0.25, flare_strength)), 0.0, 0.25)
    _in_float("CONTRAST", contrast, -50.0, 50.0)
    _in_color("COLOR_BALANCE", color_balance)
    _in_float("VIGNETTE_STRENGTH", max(0.0, min(0.08, vignette_strength)), 0.0, 0.08)
    _in_float("ENABLE_MIST", 1.0 if enable_mist else 0.0, 0.0, 1.0)
    _in_float("ENABLE_AO", 1.0 if enable_ao else 0.0, 0.0, 1.0)
    _in_float("ENABLE_GLOW", 1.0 if enable_glow else 0.0, 0.0, 1.0)
    _in_float("ENABLE_STREAKS", 1.0 if enable_streaks else 0.0, 0.0, 1.0)
    _in_float("ENABLE_DIR_BLUR", 1.0 if enable_dir_blur else 0.0, 0.0, 1.0)
    _in_float("ENABLE_FLARE", 1.0 if enable_flare else 0.0, 0.0, 1.0)
    _in_float("ENABLE_VIGNETTE", 1.0 if enable_vignette else 0.0, 0.0, 1.0)

    iface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    scene.compositing_node_group = nt

    nodes, links = nt.nodes, nt.links

    n_in = nodes.new("NodeGroupInput")
    n_in.location = (-1320, -40)

    rl_main = nodes.new("CompositorNodeRLayers")
    rl_main.scene = scene
    rl_main.layer = main_vl.name
    rl_main.location = (-1040, 280)

    rl_clean = nodes.new("CompositorNodeRLayers")
    rl_clean.scene = scene
    rl_clean.layer = "VL_CleanPasses"
    rl_clean.location = (-1040, -180)

    env_sock = rl_clean.outputs.get("Env") or rl_clean.outputs.get("Environment")
    ao_sock = rl_clean.outputs.get("Ambient Occlusion") or rl_clean.outputs.get("AO")
    rw = int(scene.render.resolution_x)
    blur_px = max(16.0, float(rw) * 0.11)

    # Instantiate the 6 modular Node Groups
    g02 = nodes.new("CompositorNodeGroup")
    g02.name = "GRP_02_SKY_MASK"
    g02.node_tree = _build_grp_02_sky_mask(has_env_pass=env_sock is not None)
    g02.location = (-620, -180)
    if env_sock is not None:
        links.new(env_sock, g02.inputs["Env"])
    links.new(rl_clean.outputs["Alpha"], g02.inputs["Alpha"])
    links.new(n_in.outputs["SKY_MASK_FEATHER"], g02.inputs["SKY_MASK_FEATHER"])

    g01 = nodes.new("CompositorNodeGroup")
    g01.name = "GRP_01_MIST_GRADING"
    g01.node_tree = _build_grp_01_mist_grading()
    g01.location = (-320, 220)
    links.new(rl_main.outputs["Image"], g01.inputs["Image"])
    links.new(rl_clean.outputs["Mist"], g01.inputs["Mist"])
    links.new(g02.outputs["Geo_Mask"], g01.inputs["Geo_Mask"])
    links.new(n_in.outputs["MIST_STRENGTH"], g01.inputs["MIST_STRENGTH"])
    links.new(n_in.outputs["MIST_COLOR"], g01.inputs["MIST_COLOR"])
    links.new(n_in.outputs["MIST_SATURATION"], g01.inputs["MIST_SATURATION"])
    links.new(n_in.outputs["ENABLE_MIST"], g01.inputs["ENABLE_MIST"])

    g03 = nodes.new("CompositorNodeGroup")
    g03.name = "GRP_03_AO_INTEGRATION"
    g03.node_tree = _build_grp_03_ao_integration()
    g03.location = (-20, 220)
    links.new(g01.outputs["Image"], g03.inputs["Image"])
    if ao_sock is not None:
        links.new(ao_sock, g03.inputs["AO"])
    else:
        g03.inputs["AO"].default_value = (1.0, 1.0, 1.0, 1.0)
    links.new(g02.outputs["Geo_Mask"], g03.inputs["Geo_Mask"])
    links.new(n_in.outputs["AO_STRENGTH"], g03.inputs["AO_STRENGTH"])
    links.new(n_in.outputs["ENABLE_AO"], g03.inputs["ENABLE_AO"])

    g04 = nodes.new("CompositorNodeGroup")
    g04.name = "GRP_04_ATMOSPHERIC_GLOW"
    g04.node_tree = _build_grp_04_atmospheric_glow(render_width=rw, sun_corner=sun_corner)
    g04.location = (280, 220)
    links.new(g03.outputs["Image"], g04.inputs["Image"])
    links.new(n_in.outputs["GLOW_STRENGTH"], g04.inputs["GLOW_STRENGTH"])
    links.new(n_in.outputs["GLOW_THRESHOLD"], g04.inputs["GLOW_THRESHOLD"])
    links.new(n_in.outputs["ENABLE_GLOW"], g04.inputs["ENABLE_GLOW"])
    links.new(n_in.outputs["STREAKS_STRENGTH"], g04.inputs["STREAKS_STRENGTH"])
    links.new(n_in.outputs["ENABLE_STREAKS"], g04.inputs["ENABLE_STREAKS"])
    links.new(n_in.outputs["ENABLE_DIR_BLUR"], g04.inputs["ENABLE_DIR_BLUR"])

    g05 = nodes.new("CompositorNodeGroup")
    g05.name = "GRP_05_COLOR_BALANCE"
    g05.node_tree = _build_grp_05_color_balance(lift_rgba=lift_rgba, bright=bright_val)
    g05.location = (580, 220)
    links.new(g04.outputs["Image"], g05.inputs["Image"])
    links.new(n_in.outputs["CONTRAST"], g05.inputs["CONTRAST"])
    links.new(n_in.outputs["COLOR_BALANCE"], g05.inputs["COLOR_BALANCE"])

    g06 = nodes.new("CompositorNodeGroup")
    g06.name = "GRP_06_VIGNETTE_OUTPUT"
    g06.node_tree = _build_grp_06_vignette_output(hero_center=hero_center, blur_px=blur_px, render_width=rw)
    g06.location = (880, 220)
    links.new(g05.outputs["Image"], g06.inputs["Image"])
    links.new(n_in.outputs["VIGNETTE_STRENGTH"], g06.inputs["VIGNETTE_STRENGTH"])
    links.new(n_in.outputs["ENABLE_VIGNETTE"], g06.inputs["ENABLE_VIGNETTE"])
    links.new(n_in.outputs["FLARE_STRENGTH"], g06.inputs["FLARE_STRENGTH"])
    links.new(n_in.outputs["ENABLE_FLARE"], g06.inputs["ENABLE_FLARE"])

    n_out = nodes.new("NodeGroupOutput")
    n_out.location = (1180, 220)
    links.new(g06.outputs["Image"], n_out.inputs["Image"])
    return nt


# ---------------------------------------------------------------------------
# 4. Automatic 2x2 Breakdown Composer (`00_breakdown_4pass.png`)
# ---------------------------------------------------------------------------

# Minimal 5x7 bitmap glyphs (zero-dependency fallback labels for CLAY/MIST/RAW/COMP)
_BITMAP_5X7: dict[str, tuple[str, ...]] = {
    "A": (".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "C": (".####", "#....", "#....", "#....", "#....", "#....", ".####"),
    "I": ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "#####"),
    "L": ("#....", "#....", "#....", "#....", "#....", "#....", "#####"),
    "M": ("#...#", "##.##", "#.#.#", "#...#", "#...#", "#...#", "#...#"),
    "O": (".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "P": ("####.", "#...#", "#...#", "####.", "#....", "#....", "#...."),
    "R": ("####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"),
    "S": (".####", "#....", "#....", ".###.", "....#", "....#", "####."),
    "T": ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    "W": ("#...#", "#...#", "#...#", "#...#", "#.#.#", "##.##", "#...#"),
    "Y": ("#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."),
    " ": (".....", ".....", ".....", ".....", ".....", ".....", "....."),
}


def _stamp_label_bottom_up(
    canvas,
    text: str,
    x0: int,
    y_top_from_bottom: int,
    scale: int = 3,
    fg=(0.96, 0.96, 0.96, 1.0),
    bg=(0.05, 0.05, 0.06, 0.85),
) -> None:
    """Stamp a crisp dark badge + bitmap text onto a bottom-up float RGBA array."""
    ch_h, ch_w = canvas.shape[0], canvas.shape[1]
    label = text.upper()
    text_w = len(label) * 6 * scale - scale
    text_h = 7 * scale
    pad_x = 4 * scale
    pad_y = 3 * scale

    bx0 = max(0, x0 - pad_x)
    bx1 = min(ch_w, x0 + text_w + pad_x)
    by1 = min(ch_h, y_top_from_bottom + pad_y)
    by0 = max(0, y_top_from_bottom - text_h - pad_y)

    # Alpha-blend dark badge
    alpha = bg[3]
    for c in range(3):
        canvas[by0:by1, bx0:bx1, c] = (
            canvas[by0:by1, bx0:bx1, c] * (1.0 - alpha) + bg[c] * alpha
        )
    canvas[by0:by1, bx0:bx1, 3] = 1.0

    cursor_x = x0
    for ch in label:
        glyph = _BITMAP_5X7.get(ch, _BITMAP_5X7[" "])
        for row_idx, row_str in enumerate(glyph):
            # Convert top-down glyph row to bottom-up numpy index
            py_end = y_top_from_bottom - row_idx * scale
            py_start = py_end - scale
            if py_start < 0 or py_end > ch_h:
                continue
            for col_idx, px_char in enumerate(row_str):
                if px_char == "#":
                    px_start = cursor_x + col_idx * scale
                    px_end = px_start + scale
                    if px_start >= 0 and px_end <= ch_w:
                        canvas[py_start:py_end, px_start:px_end, :3] = fg[:3]
                        canvas[py_start:py_end, px_start:px_end, 3] = 1.0
        cursor_x += 6 * scale


def compose_breakdown_2x2(
    clay_path: str,
    mist_path: str,
    raw_path: str,
    comp_path: str,
    output_path: str,
) -> str:
    """Compose a labeled 2x2 `00_breakdown_4pass.png` grid from the 4 pass PNGs.

    Uses Pillow if installed for anti-aliased text labels, and automatically
    falls back to 100% built-in Blender `bpy.data.images` + `numpy` with a
    crisp built-in bitmap badge renderer (zero external deps).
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
            canvas = np.zeros((h * 2, w * 2, 4), dtype=np.float32)
            canvas[h:2 * h, 0:w, :] = arrs[0]       # CLAY (top-left)
            canvas[h:2 * h, w:2 * w, :] = arrs[1]   # MIST (top-right)
            canvas[0:h, 0:w, :] = arrs[2]           # RAW  (bottom-left)
            canvas[0:h, w:2 * w, :] = arrs[3]       # COMP (bottom-right)

            # Stamp crisp corner badges (top-left of each quadrant in bottom-up coords)
            scale = max(2, min(6, w // 420))
            pad_edge = 14 * scale // 2
            top_pad = 12 * scale // 2
            _stamp_label_bottom_up(canvas, "CLAY", pad_edge, 2 * h - top_pad, scale=scale)
            _stamp_label_bottom_up(canvas, "MIST", w + pad_edge, 2 * h - top_pad, scale=scale)
            _stamp_label_bottom_up(canvas, "RAW", pad_edge, h - top_pad, scale=scale)
            _stamp_label_bottom_up(canvas, "COMP", w + pad_edge, h - top_pad, scale=scale)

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
