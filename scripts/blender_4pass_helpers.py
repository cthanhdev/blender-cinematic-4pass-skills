"""Blender 5.3.1 4-Pass Pipeline Helpers (CLAY -> MIST -> RAW -> COMP + Breakdown 2x2).

Implements the repository's Rule #6, `blender-clay-mist`, and Unified Lighting
Standard v3.0 (`Memory/reference-lighting.md`) 100% natively on Blender 5.3.1:
- Unified Cinematic Backlit Dappled-Sun lighting rig (`apply_unified_backlit_lighting`)
  with exact target-matched ratios (deep emerald-cool World ambient, unblocked warm
  Key SPOT focal pool, diagonal Back Haze SPOT + dedicated canopy GOBO, ultra-subtle
  cool bounce fill, unbiased 3D Volume Scatter cube, zero unmotivated extra rim).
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
  control sockets (default `preset="cinematic_backlit"`, optional `preset="clean"`,
  zero dummy sockets), verified Blender 5.3.1 APIs:
  - `CompositorNodeGlare` `Quality = 'High'` (Title Case), `Streaks Angle`
  - Subtle `SCREEN` bokeh lens flare orbs + sun veil applied BEFORE Color Filter
  - `CompositorNodeColorBalance` `Type = 'Lift/Gamma/Gain'` via RGBA sockets
  - Independent `Env` Sky Mask (NEVER raw Mist) with `SKY_MASK_FEATHER`
  - No double fog (`ENABLE_MIST=0` default when 3D `VOL_Atmosphere_Box` is active)
  - Resolution-relative Vignette blur centered on `hero_center` (`ENABLE_VIGNETTE=0`).
- Automatic 2x2 Breakdown composer (`compose_breakdown_2x2` -> `00_breakdown_4pass.png`)
  with crisp labels in both Pillow AND zero-dependency `numpy` fallback modes.
"""

from __future__ import annotations

import contextlib
import math
import os
from typing import Iterator

import bpy
from mathutils import Vector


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
# 2B. Unified Cinematic Backlit Dappled-Sun Lighting Rig (v3.0 Standard)
# ---------------------------------------------------------------------------

def _get_or_create_collection(
    name: str,
    parent: bpy.types.Collection | None = None,
) -> bpy.types.Collection:
    col = bpy.data.collections.get(name)
    if col is None:
        col = bpy.data.collections.new(name)
        (parent or bpy.context.scene.collection).children.link(col)
    return col


def _link_object_exclusive(obj: bpy.types.Object, col: bpy.types.Collection) -> None:
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    col.objects.link(obj)


def apply_unified_backlit_lighting(
    scene: bpy.types.Scene,
    hero_loc: tuple[float, float, float] = (0.0, 0.0, 0.92),
    scene_scale: float = 1.0,
    key_energy: float = 8800.0,
    back_ratio: float = 1.25,
    bounce_ratio: float = 0.00273,
    world_color: tuple[float, float, float] = (0.12, 0.20, 0.24),
    world_strength: float = 0.22,
    key_color: tuple[float, float, float] = (1.0, 0.94, 0.83),
    back_color: tuple[float, float, float] = (0.86, 0.95, 0.91),
    bounce_color: tuple[float, float, float] = (0.64, 0.82, 0.96),
    vol_color: tuple[float, float, float] = (0.86, 0.94, 0.92),
    vol_density: float = 0.030,
    vol_anisotropy: float = 0.80,
    gobo_noise_scale: float = 3.6,
    gobo_ramp: tuple[float, float] = (0.44, 0.56),
    lights_collection: str = "COL_Lights",
    vol_collection: str = "COL_Volumetrics",
    add_gobo: bool = True,
    add_volume: bool = True,
    clear_existing: bool = True,
    exposure: float = 0.0,
) -> dict[str, object]:
    """Replace scene lighting with the unified v3.0 Cinematic Backlit Dappled-Sun rig.

    Exact physical recipe matching the target backlit forest look at `scene_scale=1.0`
    (~10-15 m stage). For larger scenes, pass `scene_scale` to preserve identical
    lighting balance, shadow contrast, and optical haze depth:
      - Light power scales as `scene_scale ** 2`
      - Positions, soft sizes, gobo & volume bounds scale linearly with `scene_scale`
      - Volume scatter density scales as `vol_density / scene_scale` (constant optical depth).

    Color management is locked to `AgX` + `AgX - Base Contrast`, `WB 6500K`, `tint 0.0`.
    """
    s = max(0.1, float(scene_scale))
    h = Vector(hero_loc)
    col_lights = _get_or_create_collection(lights_collection)
    col_vol = _get_or_create_collection(vol_collection)

    # 1. Clean wipe of previous lighting rig (keeps meshes, cameras, collections intact)
    if clear_existing:
        for obj in list(scene.objects):
            is_old_lgt = obj.type == "LIGHT"
            is_old_gobo = obj.name.startswith("GOBO_")
            is_vol_only = (
                obj.type == "MESH"
                and obj.material_slots
                and all(s.material is not None and _material_is_volume_only(s.material) for s in obj.material_slots)
            )
            is_old_vol = obj.name.startswith("VOL_") or (
                _is_in_excluded_collection(obj, {vol_collection}) and is_vol_only
            )
            if is_old_lgt or is_old_gobo or is_old_vol:
                data = obj.data
                bpy.data.objects.remove(obj, do_unlink=True)
                if data is not None and data.users == 0:
                    if isinstance(data, bpy.types.Light):
                        bpy.data.lights.remove(data)
                    elif isinstance(data, bpy.types.Mesh):
                        bpy.data.meshes.remove(data)

    # 2. Lock color management BEFORE placing lights
    vs = scene.view_settings
    vs.view_transform = "AgX"
    vs.look = "AgX - Base Contrast"
    vs.exposure = float(exposure)
    if hasattr(vs, "use_white_balance"):
        vs.use_white_balance = True
        vs.white_balance_temperature = 6500.0
        vs.white_balance_tint = 0.0

    # 3. Deep emerald-cool ambient world (NOT bright grey!)
    world = scene.world or bpy.data.worlds.new("World_Unified_Backlit_v30")
    scene.world = world
    world.use_nodes = True
    wnt = world.node_tree
    wnt.nodes.clear()
    w_out = wnt.nodes.new("ShaderNodeOutputWorld")
    w_out.location = (280, 0)
    w_bg = wnt.nodes.new("ShaderNodeBackground")
    w_bg.location = (0, 0)
    w_bg.inputs["Color"].default_value = (*world_color, 1.0)
    w_bg.inputs["Strength"].default_value = float(world_strength)
    wnt.links.new(w_bg.outputs["Background"], w_out.inputs["Surface"])

    def _point_at(obj: bpy.types.Object, tgt: Vector) -> None:
        obj.rotation_euler = (tgt - obj.location).normalized().to_track_quat("-Z", "Y").to_euler()

    key_watts = float(key_energy) * (s * s)
    back_watts = key_watts * float(back_ratio)
    bounce_watts = key_watts * float(bounce_ratio)

    # 4. Primary warm-ivory Key SPOT (unblocked! front-side upper-left focal pool)
    d_key = bpy.data.lights.new("LGT_Key_DappledSun", type="SPOT")
    d_key.energy = key_watts
    d_key.color = key_color
    d_key.spot_size = math.radians(38.0)
    d_key.spot_blend = 0.45
    d_key.shadow_soft_size = 0.14 * s
    o_key = bpy.data.objects.new("LGT_Key_DappledSun", d_key)
    o_key.location = h + Vector((-4.6, -1.2, 3.98)) * s
    _point_at(o_key, h + Vector((0.10, 0.05, -0.27)) * s)
    _link_object_exclusive(o_key, col_lights)

    # 5. Diagonal Backlit Haze Shaft SPOT (washes across rear ruins -> god-rays)
    d_back = bpy.data.lights.new("LGT_Back_HazeShaft", type="SPOT")
    d_back.energy = back_watts
    d_back.color = back_color
    d_back.spot_size = math.radians(58.0)
    d_back.spot_blend = 0.68
    d_back.shadow_soft_size = 0.22 * s
    o_back = bpy.data.objects.new("LGT_Back_HazeShaft", d_back)
    o_back.location = h + Vector((-5.8, 5.4, 4.58)) * s
    back_tgt = h + Vector((1.0, 6.2, 0.48)) * s
    _point_at(o_back, back_tgt)
    _link_object_exclusive(o_back, col_lights)

    # 6. Dedicated Canopy Slatted GOBO placed ONLY on LGT_Back_HazeShaft
    gobo_obj = None
    if add_gobo:
        g_mesh = bpy.data.meshes.new("GOBO_Canopy_Shafts_Mesh")
        g_mesh.from_pydata(
            [(-0.5, -0.5, 0.0), (0.5, -0.5, 0.0), (0.5, 0.5, 0.0), (-0.5, 0.5, 0.0)],
            [],
            [(0, 1, 2, 3)],
        )
        g_mesh.update()
        gobo_obj = bpy.data.objects.new("GOBO_Canopy_Shafts", g_mesh)
        gobo_obj.location = h + Vector((-3.2, 5.6, 2.88)) * s
        gobo_obj.scale = (5.0 * s, 4.5 * s, 1.0)
        _point_at(gobo_obj, back_tgt)
        gobo_obj.visible_camera = False
        gobo_obj.visible_diffuse = False
        gobo_obj.visible_glossy = False
        gobo_obj.visible_transmission = False
        gobo_obj.visible_volume_scatter = False
        gobo_obj.visible_shadow = True

        old_gmat = bpy.data.materials.get("MAT_Gobo_Canopy_v30")
        if old_gmat is not None and old_gmat.users == 0:
            bpy.data.materials.remove(old_gmat)
        g_mat = bpy.data.materials.new("MAT_Gobo_Canopy_v30")
        g_mat.use_nodes = True
        gnt = g_mat.node_tree
        gnt.nodes.clear()
        g_out = gnt.nodes.new("ShaderNodeOutputMaterial")
        g_mix = gnt.nodes.new("ShaderNodeMixShader")
        g_tr = gnt.nodes.new("ShaderNodeBsdfTransparent")
        g_blk = gnt.nodes.new("ShaderNodeBsdfDiffuse")
        g_blk.inputs["Color"].default_value = (0.0, 0.0, 0.0, 1.0)
        g_tc = gnt.nodes.new("ShaderNodeTexCoord")
        g_noise = gnt.nodes.new("ShaderNodeTexNoise")
        g_noise.inputs["Scale"].default_value = float(gobo_noise_scale)
        g_noise.inputs["Detail"].default_value = 4.0
        g_ramp = gnt.nodes.new("ShaderNodeValToRGB")
        g_ramp.color_ramp.elements[0].position = float(gobo_ramp[0])
        g_ramp.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 1.0)
        g_ramp.color_ramp.elements[1].position = float(gobo_ramp[1])
        g_ramp.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1.0)
        gnt.links.new(g_tc.outputs["Object"], g_noise.inputs["Vector"])
        gnt.links.new(g_noise.outputs["Fac"], g_ramp.inputs["Fac"])
        gnt.links.new(g_ramp.outputs["Color"], g_mix.inputs["Fac"])
        gnt.links.new(g_blk.outputs["BSDF"], g_mix.inputs[1])
        gnt.links.new(g_tr.outputs["BSDF"], g_mix.inputs[2])
        gnt.links.new(g_mix.outputs["Shader"], g_out.inputs["Surface"])
        gobo_obj.data.materials.append(g_mat)
        _link_object_exclusive(gobo_obj, col_lights)

    # 7. Ultra-subtle Cool Bounce Fill on shadow side (no glossy / volume scatter)
    d_fill = bpy.data.lights.new("LGT_Bounce_Cool", type="AREA")
    d_fill.energy = bounce_watts
    d_fill.color = bounce_color
    d_fill.size = 2.6 * s
    o_fill = bpy.data.objects.new("LGT_Bounce_Cool", d_fill)
    o_fill.location = h + Vector((2.8, -1.8, 0.48)) * s
    _point_at(o_fill, h + Vector((0.0, 0.0, 0.03)) * s)
    o_fill.visible_glossy = False
    o_fill.visible_volume_scatter = False
    o_fill.visible_camera = False
    _link_object_exclusive(o_fill, col_lights)

    # 8. 3D Volume Scatter Bounding Box (unbiased null scattering with configure_cycles_max_quality)
    vol_obj = None
    eff_density = float(vol_density) / s
    if add_volume:
        v_mesh = bpy.data.meshes.new("VOL_Atmosphere_Box_Mesh")
        hx, hy, hz = 12.0 * s, 9.5 * s, 5.0 * s
        verts = [
            (-hx, -hy, -hz), (hx, -hy, -hz), (hx, hy, -hz), (-hx, hy, -hz),
            (-hx, -hy, hz), (hx, -hy, hz), (hx, hy, hz), (-hx, hy, hz),
        ]
        faces = [
            (0, 3, 2, 1), (4, 5, 6, 7),
            (0, 1, 5, 4), (2, 3, 7, 6),
            (0, 4, 7, 3), (1, 2, 6, 5),
        ]
        v_mesh.from_pydata(verts, [], faces)
        v_mesh.update()
        vol_obj = bpy.data.objects.new("VOL_Atmosphere_Box", v_mesh)
        vol_obj.location = h + Vector((0.0, 3.8, 1.68)) * s
        vol_obj.display_type = "BOUNDS"

        old_vmat = bpy.data.materials.get("MAT_Volume_Scatter_v30")
        if old_vmat is not None and old_vmat.users == 0:
            bpy.data.materials.remove(old_vmat)
        v_mat = bpy.data.materials.new("MAT_Volume_Scatter_v30")
        v_mat.use_nodes = True
        vnt = v_mat.node_tree
        vnt.nodes.clear()
        v_out = vnt.nodes.new("ShaderNodeOutputMaterial")
        v_sc = vnt.nodes.new("ShaderNodeVolumeScatter")
        v_sc.inputs["Color"].default_value = (*vol_color, 1.0)
        v_sc.inputs["Density"].default_value = eff_density
        v_sc.inputs["Anisotropy"].default_value = float(vol_anisotropy)
        vnt.links.new(v_sc.outputs["Volume"], v_out.inputs["Volume"])
        vol_obj.data.materials.append(v_mat)
        _link_object_exclusive(vol_obj, col_vol)

    return {
        "scene_scale": s,
        "world_color": world_color,
        "world_strength": world_strength,
        "key_energy": key_watts,
        "back_energy": back_watts,
        "bounce_energy": bounce_watts,
        "vol_density": eff_density if add_volume else 0.0,
        "vol_anisotropy": vol_anisotropy if add_volume else 0.0,
        "has_gobo": gobo_obj is not None,
        "has_volume": vol_obj is not None,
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
      3. Masked anisotropic directional sun-wash blur (preserves Hero sharpness)
      4. Subtle `SCREEN` bokeh lens flare orbs + sun veil (graded next by GRP_05).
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
    s.default_value = 1.0
    s = iface.new_socket("ENABLE_DIR_BLUR", in_out="INPUT", socket_type="NodeSocketFloat")
    s.default_value = 1.0
    s = iface.new_socket("FLARE_STRENGTH", in_out="INPUT", socket_type="NodeSocketFloat")
    s.default_value = 0.10
    s = iface.new_socket("ENABLE_FLARE", in_out="INPUT", socket_type="NodeSocketFloat")
    s.default_value = 1.0
    iface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")

    nodes, links = ng.nodes, ng.links
    n_in = nodes.new("NodeGroupInput")
    n_in.location = (-980, 0)
    n_out = nodes.new("NodeGroupOutput")
    n_out.location = (1620, 0)

    # 1. Diagonal Streaks (Blender 5.3.1 socket name is 'Streaks Angle', NOT 'Angle Offset')
    sx, sy = float(sun_corner[0]), float(sun_corner[1])
    fx = -1.0 if sx > 0.5 else 1.0
    fy = -1.0 if sy < 0.5 else 1.0
    streak_angle = -0.35 * fx * fy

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
        n_streak.inputs["Streaks Angle"].default_value = streak_angle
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

    # 4. Subtle SCREEN bokeh lens flare orbs + upper-left sun veil (BEFORE Color Filter!)
    n_fl_fac = nodes.new("ShaderNodeMath")
    n_fl_fac.operation = "MULTIPLY"
    n_fl_fac.use_clamp = True
    n_fl_fac.location = (640, -180)
    links.new(n_in.outputs["FLARE_STRENGTH"], n_fl_fac.inputs[0])
    links.new(n_in.outputs["ENABLE_FLARE"], n_fl_fac.inputs[1])

    img_flared = _build_flare_orb_chain(
        nodes,
        links,
        n_dir_mix.outputs["Result"],
        n_fl_fac.outputs["Value"],
        render_width=render_width,
        sun_corner=sun_corner,
        x_offset=860,
    )
    links.new(img_flared, n_out.inputs["Image"])
    return ng


def _build_grp_05_color_balance(
    lift_rgba: tuple[float, float, float, float] = (0.985, 1.000, 1.008, 1.0),
    gamma_rgba: tuple[float, float, float, float] = (1.000, 1.002, 0.998, 1.0),
    bright: float = -0.5,
) -> bpy.types.NodeTree:
    ng = _fresh_comp_group("GRP_05_COLOR_BALANCE")
    iface = ng.interface
    iface.new_socket("Image", in_out="INPUT", socket_type="NodeSocketColor")
    s = iface.new_socket("CONTRAST", in_out="INPUT", socket_type="NodeSocketFloat")
    s.default_value = 3.0
    s = iface.new_socket("COLOR_BALANCE", in_out="INPUT", socket_type="NodeSocketColor")
    s.default_value = (1.045, 1.018, 0.962, 1.0)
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
        gamma_sock.default_value = gamma_rgba
    if gain_sock is not None:
        links.new(n_in.outputs["COLOR_BALANCE"], gain_sock)
    links.new(n_bc.outputs["Image"], n_cb.inputs["Image"])
    links.new(n_cb.outputs["Image"], n_out.inputs["Image"])
    return ng


def _build_flare_orb_chain(
    nodes,
    links,
    base_img,
    flare_fac_out,
    render_width: int = 1920,
    sun_corner: tuple[float, float] = (0.08, 0.90),
    x_offset: int = 0,
):
    """Build subtle SCREEN-blended bokeh lens flare orbs + sun veil mirrored to `sun_corner`."""
    scale_f = max(0.35, float(render_width) / 1280.0)
    sx, sy = float(sun_corner[0]), float(sun_corner[1])
    fx = -1.0 if sx > 0.5 else 1.0
    fy = -1.0 if sy < 0.5 else 1.0
    dx = sx - (0.08 if sx <= 0.5 else 0.92)
    dy = sy - (0.90 if sy >= 0.5 else 0.10)

    def _map_pos(ox: float, oy: float) -> tuple[float, float]:
        px = 0.5 + fx * (ox - 0.5) + dx
        py = 0.5 + fy * (oy - 0.5) + dy
        return (max(0.0, min(1.0, px)), max(0.0, min(1.0, py)))

    orbs = [
        # (base_pos_upper_left, size, blur_px, tint_rgba, weight)
        ((0.14, 0.72), (0.120, 0.285), 24.0 * scale_f, (0.76, 0.95, 0.82, 1.0), 0.48),
        ((0.24, 0.56), (0.062, 0.148), 14.0 * scale_f, (0.72, 0.92, 0.98, 1.0), 0.36),
        ((0.35, 0.42), (0.030, 0.072), 9.0 * scale_f,  (1.00, 0.93, 0.78, 1.0), 0.32),
        ((0.04, 0.96), (0.300, 0.460), 130.0 * scale_f, (1.00, 0.96, 0.86, 1.0), 0.65),
    ]
    cur = base_img
    for idx, (pos, sz, bpx, tint, weight) in enumerate(orbs):
        y = -340 - idx * 210
        n_ell = nodes.new("CompositorNodeEllipseMask")
        n_ell.location = (x_offset - 820, y)
        if "Position" in n_ell.inputs:
            n_ell.inputs["Position"].default_value = _map_pos(pos[0], pos[1])
        if "Size" in n_ell.inputs:
            n_ell.inputs["Size"].default_value = sz

        n_bl = nodes.new("CompositorNodeBlur")
        n_bl.location = (x_offset - 600, y)
        if "Size" in n_bl.inputs:
            n_bl.inputs["Size"].default_value = (bpx, bpx)
        links.new(n_ell.outputs["Mask"], n_bl.inputs["Image"])

        n_tint = nodes.new("ShaderNodeMix")
        n_tint.data_type = "RGBA"
        n_tint.blend_type = "MULTIPLY"
        n_tint.clamp_factor = True
        n_tint.location = (x_offset - 360, y)
        n_tint.inputs["Factor"].default_value = 1.0
        links.new(n_bl.outputs["Image"], n_tint.inputs["A"])
        n_tint.inputs["B"].default_value = tint

        n_wt = nodes.new("ShaderNodeMath")
        n_wt.operation = "MULTIPLY"
        n_wt.use_clamp = True
        n_wt.location = (x_offset - 140, y)
        links.new(flare_fac_out, n_wt.inputs[0])
        n_wt.inputs[1].default_value = float(weight)

        n_scr = nodes.new("ShaderNodeMix")
        n_scr.data_type = "RGBA"
        n_scr.blend_type = "SCREEN"
        n_scr.clamp_factor = True
        n_scr.location = (x_offset + 100 + idx * 140, 60)
        links.new(n_wt.outputs["Value"], n_scr.inputs["Factor"])
        links.new(cur, n_scr.inputs["A"])
        links.new(n_tint.outputs["Result"], n_scr.inputs["B"])
        cur = n_scr.outputs["Result"]
    return cur


def _build_grp_06_vignette_output(
    hero_center: tuple[float, float] = (0.5, 0.5),
    blur_px: float = 211.0,
) -> bpy.types.NodeTree:
    ng = _fresh_comp_group("GRP_06_VIGNETTE_OUTPUT")
    iface = ng.interface
    iface.new_socket("Image", in_out="INPUT", socket_type="NodeSocketColor")
    s = iface.new_socket("VIGNETTE_STRENGTH", in_out="INPUT", socket_type="NodeSocketFloat")
    s.default_value = 0.0
    s = iface.new_socket("ENABLE_VIGNETTE", in_out="INPUT", socket_type="NodeSocketFloat")
    s.default_value = 0.0
    iface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")

    nodes, links = ng.nodes, ng.links
    n_in = nodes.new("NodeGroupInput")
    n_in.location = (-520, 0)
    n_out = nodes.new("NodeGroupOutput")
    n_out.location = (980, 0)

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
    links.new(n_in.outputs["Image"], n_mix.inputs["A"])
    n_mix.inputs["B"].default_value = (0.25, 0.25, 0.28, 1.0)
    links.new(n_mix.outputs["Result"], n_out.inputs["Image"])
    return ng


def setup_comp_04_master(
    scene: bpy.types.Scene,
    preset: str = "cinematic_backlit",
    mist_color: tuple[float, float, float, float] = (0.663, 0.725, 0.710, 1.0),
    mist_strength: float | None = None,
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
    enable_mist: bool | None = None,
    enable_ao: bool | None = None,
    enable_glow: bool = True,
    enable_streaks: bool | None = None,
    enable_dir_blur: bool | None = None,
    enable_flare: bool | None = None,
    enable_vignette: bool = False,
) -> bpy.types.NodeTree:
    """Build full 6-module Blender 5.3.1 `COMP_04_ATMOSPHERIC_MASTER` with
    19 real wired control sockets (zero dummy sockets) and 2 presets:

    - `preset="cinematic_backlit"` (NEW DEFAULT — unified v3.0 standard):
      diagonal `Streaks`, `Fog Glow`, masked anisotropic sun-wash blur,
      delicate `SCREEN` bokeh lens flare orbs + sun veil, and clean Color
      Filter (`Bright=-0.5`, `Contrast=3.0`, cool `Lift`, neutral `Gamma`,
      warm `Gain`) applied AFTER the flare orbs. Defaults `enable_mist=False`
      and `enable_ao=False` to prevent double-fog washout & crushed crevices
      when 3D `VOL_Atmosphere_Box` is active (all sockets stay wired!).
    - `preset="clean"` (explicit opt-in): crisp neutral look with Mist & AO on
      and Streaks / DirBlur / Flare off.
    """
    is_fx = preset.lower().strip() == "cinematic_backlit"
    if enable_mist is None:
        enable_mist = not is_fx
    if mist_strength is None:
        mist_strength = 0.0 if is_fx else 0.25
    if enable_ao is None:
        enable_ao = not is_fx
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
    gamma_rgba = (1.000, 1.002, 0.998, 1.0) if is_fx else (1.0, 1.0, 1.0, 1.0)
    bright_val = -0.5 if is_fx else 0.0

    ensure_clean_passes_view_layer(scene)

    main_vl = next(
        (vl for vl in scene.view_layers if vl.name != "VL_CleanPasses"),
        scene.view_layers[0],
    )
    main_vl.use_pass_mist = True
    main_vl.use_pass_ambient_occlusion = True
    main_vl.use_pass_environment = True

    nt_name = "COMP_04_ATMOSPHERIC_MASTER"
    nt = _fresh_comp_group(nt_name)
    iface = nt.interface

    # Render-layer pass inputs (fed by COMP_04_SCENE_ROOT wrapper)
    iface.new_socket("Image", in_out="INPUT", socket_type="NodeSocketColor")
    iface.new_socket("Mist", in_out="INPUT", socket_type="NodeSocketFloat")
    iface.new_socket("AO", in_out="INPUT", socket_type="NodeSocketColor")
    iface.new_socket("Env", in_out="INPUT", socket_type="NodeSocketColor")
    iface.new_socket("Alpha", in_out="INPUT", socket_type="NodeSocketFloat")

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

    nodes, links = nt.nodes, nt.links

    n_in = nodes.new("NodeGroupInput")
    n_in.location = (-1320, -40)

    rw = int(scene.render.resolution_x)
    blur_px = max(16.0, float(rw) * 0.11)

    # Check whether VL_CleanPasses provides Environment pass
    root_nt = _fresh_comp_group("COMP_04_SCENE_ROOT")
    root_nt.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    r_nodes, r_links = root_nt.nodes, root_nt.links
    rl_main = r_nodes.new("CompositorNodeRLayers")
    rl_main.scene = scene
    rl_main.layer = main_vl.name
    rl_main.location = (-680, 220)

    rl_clean = r_nodes.new("CompositorNodeRLayers")
    rl_clean.scene = scene
    rl_clean.layer = "VL_CleanPasses"
    rl_clean.location = (-680, -180)

    env_sock = rl_clean.outputs.get("Env") or rl_clean.outputs.get("Environment")
    ao_sock = rl_clean.outputs.get("Ambient Occlusion") or rl_clean.outputs.get("AO")

    # Instantiate the 6 modular Node Groups inside COMP_04_ATMOSPHERIC_MASTER
    g02 = nodes.new("CompositorNodeGroup")
    g02.name = "GRP_02_SKY_MASK"
    g02.node_tree = _build_grp_02_sky_mask(has_env_pass=env_sock is not None)
    g02.location = (-620, -180)
    links.new(n_in.outputs["Env"], g02.inputs["Env"])
    links.new(n_in.outputs["Alpha"], g02.inputs["Alpha"])
    links.new(n_in.outputs["SKY_MASK_FEATHER"], g02.inputs["SKY_MASK_FEATHER"])

    g01 = nodes.new("CompositorNodeGroup")
    g01.name = "GRP_01_MIST_GRADING"
    g01.node_tree = _build_grp_01_mist_grading()
    g01.location = (-320, 220)
    links.new(n_in.outputs["Image"], g01.inputs["Image"])
    links.new(n_in.outputs["Mist"], g01.inputs["Mist"])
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
    links.new(n_in.outputs["AO"], g03.inputs["AO"])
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
    links.new(n_in.outputs["FLARE_STRENGTH"], g04.inputs["FLARE_STRENGTH"])
    links.new(n_in.outputs["ENABLE_FLARE"], g04.inputs["ENABLE_FLARE"])

    g05 = nodes.new("CompositorNodeGroup")
    g05.name = "GRP_05_COLOR_BALANCE"
    g05.node_tree = _build_grp_05_color_balance(lift_rgba=lift_rgba, gamma_rgba=gamma_rgba, bright=bright_val)
    g05.location = (580, 220)
    links.new(g04.outputs["Image"], g05.inputs["Image"])
    links.new(n_in.outputs["CONTRAST"], g05.inputs["CONTRAST"])
    links.new(n_in.outputs["COLOR_BALANCE"], g05.inputs["COLOR_BALANCE"])

    g06 = nodes.new("CompositorNodeGroup")
    g06.name = "GRP_06_VIGNETTE_OUTPUT"
    g06.node_tree = _build_grp_06_vignette_output(hero_center=hero_center, blur_px=blur_px)
    g06.location = (880, 220)
    links.new(g05.outputs["Image"], g06.inputs["Image"])
    links.new(n_in.outputs["VIGNETTE_STRENGTH"], g06.inputs["VIGNETTE_STRENGTH"])
    links.new(n_in.outputs["ENABLE_VIGNETTE"], g06.inputs["ENABLE_VIGNETTE"])

    n_out = nodes.new("NodeGroupOutput")
    n_out.location = (1180, 220)
    links.new(g06.outputs["Image"], n_out.inputs["Image"])

    # Wrap COMP_04_ATMOSPHERIC_MASTER inside COMP_04_SCENE_ROOT so ALL 19
    # control sockets live on a real CompositorNodeGroup instance (in Blender
    # 5.3.1, root NodeGroupInput silently evaluates to 0.0 instead of interface defaults!).
    master_node = r_nodes.new("CompositorNodeGroup")
    master_node.name = "COMP_04_MASTER"
    master_node.node_tree = nt
    master_node.location = (-200, 120)
    r_links.new(rl_main.outputs["Image"], master_node.inputs["Image"])
    r_links.new(rl_clean.outputs["Mist"], master_node.inputs["Mist"])
    if ao_sock is not None:
        r_links.new(ao_sock, master_node.inputs["AO"])
    else:
        master_node.inputs["AO"].default_value = (1.0, 1.0, 1.0, 1.0)
    if env_sock is not None:
        r_links.new(env_sock, master_node.inputs["Env"])
    else:
        master_node.inputs["Env"].default_value = (0.0, 0.0, 0.0, 1.0)
    r_links.new(rl_clean.outputs["Alpha"], master_node.inputs["Alpha"])

    # Explicitly assign all 19 control socket instance defaults
    ctrl_vals = {
        "MIST_STRENGTH": float(mist_strength),
        "MIST_COLOR": mist_color,
        "MIST_SATURATION": float(mist_saturation),
        "AO_STRENGTH": float(ao_strength),
        "SKY_MASK_FEATHER": float(sky_mask_feather),
        "GLOW_STRENGTH": float(glow_strength),
        "GLOW_THRESHOLD": float(glow_threshold),
        "STREAKS_STRENGTH": float(streaks_strength),
        "FLARE_STRENGTH": float(max(0.0, min(0.25, flare_strength))),
        "CONTRAST": float(contrast),
        "COLOR_BALANCE": color_balance,
        "VIGNETTE_STRENGTH": float(max(0.0, min(0.08, vignette_strength))),
        "ENABLE_MIST": 1.0 if enable_mist else 0.0,
        "ENABLE_AO": 1.0 if enable_ao else 0.0,
        "ENABLE_GLOW": 1.0 if enable_glow else 0.0,
        "ENABLE_STREAKS": 1.0 if enable_streaks else 0.0,
        "ENABLE_DIR_BLUR": 1.0 if enable_dir_blur else 0.0,
        "ENABLE_FLARE": 1.0 if enable_flare else 0.0,
        "ENABLE_VIGNETTE": 1.0 if enable_vignette else 0.0,
    }
    for k, v in ctrl_vals.items():
        if k in master_node.inputs:
            master_node.inputs[k].default_value = v

    r_out = r_nodes.new("NodeGroupOutput")
    r_out.location = (220, 120)
    r_links.new(master_node.outputs["Image"], r_out.inputs["Image"])
    scene.compositing_node_group = root_nt
    scene.render.use_compositing = True
    return root_nt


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
