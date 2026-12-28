"""Blender 5.3.1 Multi-UV & Multi-Texture Layering Shader Library.

Solves stretched single-UV maps and flat single-texture materials (Rule #5)
100% natively in Blender 5.3.1 Shader Nodes without GUI-heavy addons:
- Dual-Space Multi-UV: combines `UVMap` (preserving hero baked details) with
  World-Space `BOX` Triplanar projection (`Geometry.Position` scaled in world
  meters, `Blend = 0.25–0.35`, zero stretch even after scaling or Lattice/Armature
  deformation) or a secondary UV channel (`UV_Detail`).
- 4-Layer Surface Depth (`NG_MultiUV_Layered_Master`):
  1. Layer A (Base material)
  2. Layer B (Overlay weathering/moss/dirt driven by `Normal.Z` slope + `World Z`
     height + multi-scale Noise breakup)
  3. Low-Zone Contact / Waterline (`Zone_Z`: darkens Base Color + lowers Roughness
     for wet contact OR adds moss/mud tint for dry wall bases)
  4. Seam/Vertex Mask (`mask_seam` Named Attribute written by `blender_model_mixer.py`)
     + Macro/Micro tiling breakup + mathematically valid Vector Normal blending.
- Foliage helper (`create_foliage_translucent_material`): `Principled BSDF` +
  `Translucent BSDF` with clean single-pass Alpha (never squaring opacity).
"""

from __future__ import annotations

import os

import bmesh
import bpy


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _load_image_safe(filepath: str, is_data: bool = False) -> bpy.types.Image | None:
    """Load an image supporting Blender-relative `//` paths and enforcing Non-Color."""
    if not filepath:
        return None
    resolved = os.path.abspath(bpy.path.abspath(filepath))
    if not os.path.isfile(resolved):
        return None
    img = bpy.data.images.load(resolved, check_existing=True)
    if is_data:
        img.colorspace_settings.name = "Non-Color"
    return img


def ensure_secondary_uv_channel(
    obj: bpy.types.Object,
    uv_name: str = "UV_Detail",
    box_scale: float = 1.0,
) -> bpy.types.MeshUVLoopLayer | None:
    """Ensure `obj` has a secondary non-stretched box-projected UV channel
    (`uv_name`) alongside its primary `UVMap`, so shaders can combine two UV
    maps simultaneously (hero baked UV + uniform-texel detail UV).
    """
    if obj.type != "MESH" or obj.data is None:
        return None
    mesh = obj.data
    uv_layer = mesh.uv_layers.get(uv_name)
    if uv_layer is None:
        uv_layer = mesh.uv_layers.new(name=uv_name)

    bm = bmesh.new()
    bm.from_mesh(mesh)
    uv_bm = bm.loops.layers.uv.get(uv_name)
    if uv_bm is None:
        uv_bm = bm.loops.layers.uv.new(uv_name)

    # Pure Data API triplanar/box UV projection based on face normal dominant axis
    scale = max(1e-4, float(box_scale))
    for face in bm.faces:
        nx, ny, nz = abs(face.normal.x), abs(face.normal.y), abs(face.normal.z)
        for loop in face.loops:
            co = loop.vert.co
            if nz >= nx and nz >= ny:
                u, v = co.x * scale, co.y * scale
            elif nx >= ny:
                u, v = co.y * scale, co.z * scale
            else:
                u, v = co.x * scale, co.z * scale
            loop[uv_bm].uv = (u, v)

    bm.to_mesh(mesh)
    bm.free()
    mesh.update()
    return mesh.uv_layers.get(uv_name)


# ---------------------------------------------------------------------------
# Master Multi-UV Layered Node Group (`NG_MultiUV_Layered_Master`)
# ---------------------------------------------------------------------------

def get_or_create_multi_uv_layered_group(
    name: str = "NG_MultiUV_Layered_Master",
) -> bpy.types.NodeTree:
    """Create or retrieve the reusable Blender 5.3.1 shader node group that
    blends Base (Layer A), Overlay (Layer B via Slope + Height + Noise),
    Low-Zone Contact/Waterline, Seam Proximity Attribute, Macro/Micro breakup,
    and properly normalized multi-layer Normal vectors.
    """
    existing = bpy.data.node_groups.get(name)
    if existing is not None:
        return existing

    ng = bpy.data.node_groups.new(name, "ShaderNodeTree")
    iface = ng.interface

    # Layer A (Base)
    s = iface.new_socket("Base_Color_A", in_out="INPUT", socket_type="NodeSocketColor")
    s.default_value = (0.35, 0.34, 0.32, 1.0)
    s = iface.new_socket("Roughness_A", in_out="INPUT", socket_type="NodeSocketFloat")
    s.default_value = 0.65
    iface.new_socket("Normal_A", in_out="INPUT", socket_type="NodeSocketVector")

    # Layer B (Overlay: moss, grass, dirt, dust, snow)
    s = iface.new_socket("Base_Color_B", in_out="INPUT", socket_type="NodeSocketColor")
    s.default_value = (0.16, 0.24, 0.11, 1.0)
    s = iface.new_socket("Roughness_B", in_out="INPUT", socket_type="NodeSocketFloat")
    s.default_value = 0.78
    iface.new_socket("Normal_B", in_out="INPUT", socket_type="NodeSocketVector")

    # Overlay Slope / Height / Noise controls
    s = iface.new_socket("Slope_Min", in_out="INPUT", socket_type="NodeSocketFloat")
    s.default_value = 0.35
    s = iface.new_socket("Slope_Max", in_out="INPUT", socket_type="NodeSocketFloat")
    s.default_value = 0.75
    s = iface.new_socket("Overlay_Noise_Scale", in_out="INPUT", socket_type="NodeSocketFloat")
    s.default_value = 0.8
    s = iface.new_socket("Overlay_Strength", in_out="INPUT", socket_type="NodeSocketFloat")
    s.default_value = 0.75

    # Low Zone (Contact / Waterline)
    s = iface.new_socket("Zone_Z", in_out="INPUT", socket_type="NodeSocketFloat")
    s.default_value = 0.0
    s = iface.new_socket("Zone_Height", in_out="INPUT", socket_type="NodeSocketFloat")
    s.default_value = 0.65
    s = iface.new_socket("Wet_Mode", in_out="INPUT", socket_type="NodeSocketFloat")
    s.default_value = 0.0  # 0 = dry dirt/moss base, 1 = wet waterline
    s = iface.new_socket("LowZone_Strength", in_out="INPUT", socket_type="NodeSocketFloat")
    s.default_value = 0.70

    # Seam Mask (driven by Geometry Proximity Named Attribute or external mask)
    s = iface.new_socket("Seam_Mask", in_out="INPUT", socket_type="NodeSocketFloat")
    s.default_value = 0.0
    s = iface.new_socket("Seam_Color", in_out="INPUT", socket_type="NodeSocketColor")
    s.default_value = (0.12, 0.15, 0.09, 1.0)

    # Tiling Breakup (Macro + Micro)
    s = iface.new_socket("Macro_Noise_Scale", in_out="INPUT", socket_type="NodeSocketFloat")
    s.default_value = 0.25
    s = iface.new_socket("Micro_Noise_Scale", in_out="INPUT", socket_type="NodeSocketFloat")
    s.default_value = 12.0
    s = iface.new_socket("Breakup_Strength", in_out="INPUT", socket_type="NodeSocketFloat")
    s.default_value = 0.25

    # Outputs
    iface.new_socket("Base_Color", in_out="OUTPUT", socket_type="NodeSocketColor")
    iface.new_socket("Roughness", in_out="OUTPUT", socket_type="NodeSocketFloat")
    iface.new_socket("Normal", in_out="OUTPUT", socket_type="NodeSocketVector")

    nodes = ng.nodes
    links = ng.links

    n_in = nodes.new("NodeGroupInput")
    n_in.location = (-1400, 0)
    n_out = nodes.new("NodeGroupOutput")
    n_out.location = (1300, 0)

    # Geometry (World Position & Normal)
    n_geo = nodes.new("ShaderNodeNewGeometry")
    n_geo.location = (-1350, 480)

    n_sep_norm = nodes.new("ShaderNodeSeparateXYZ")
    n_sep_norm.location = (-1120, 560)
    links.new(n_geo.outputs["Normal"], n_sep_norm.inputs["Vector"])

    n_sep_pos = nodes.new("ShaderNodeSeparateXYZ")
    n_sep_pos.location = (-1120, 380)
    links.new(n_geo.outputs["Position"], n_sep_pos.inputs["Vector"])

    # --- 1. Overlay Mask (Slope + Noise Breakup) ---
    n_ov_noise = nodes.new("ShaderNodeTexNoise")
    n_ov_noise.location = (-1120, 180)
    n_ov_noise.inputs["Detail"].default_value = 6.0
    n_ov_noise.inputs["Roughness"].default_value = 0.6
    links.new(n_geo.outputs["Position"], n_ov_noise.inputs["Vector"])
    links.new(n_in.outputs["Overlay_Noise_Scale"], n_ov_noise.inputs["Scale"])

    # Center noise around 0: (Fac - 0.5) * 0.45
    n_ov_nsub = nodes.new("ShaderNodeMath")
    n_ov_nsub.operation = "SUBTRACT"
    n_ov_nsub.location = (-920, 180)
    links.new(n_ov_noise.outputs["Fac"], n_ov_nsub.inputs[0])
    n_ov_nsub.inputs[1].default_value = 0.5

    n_ov_nmul = nodes.new("ShaderNodeMath")
    n_ov_nmul.operation = "MULTIPLY"
    n_ov_nmul.location = (-740, 180)
    links.new(n_ov_nsub.outputs["Value"], n_ov_nmul.inputs[0])
    n_ov_nmul.inputs[1].default_value = 0.45

    n_slope_pert = nodes.new("ShaderNodeMath")
    n_slope_pert.operation = "ADD"
    n_slope_pert.location = (-560, 480)
    links.new(n_sep_norm.outputs["Z"], n_slope_pert.inputs[0])
    links.new(n_ov_nmul.outputs["Value"], n_slope_pert.inputs[1])

    n_slope_mr = nodes.new("ShaderNodeMapRange")
    n_slope_mr.clamp = True
    n_slope_mr.location = (-380, 480)
    links.new(n_slope_pert.outputs["Value"], n_slope_mr.inputs["Value"])
    links.new(n_in.outputs["Slope_Min"], n_slope_mr.inputs["From Min"])
    links.new(n_in.outputs["Slope_Max"], n_slope_mr.inputs["From Max"])

    n_ov_fac = nodes.new("ShaderNodeMath")
    n_ov_fac.operation = "MULTIPLY"
    n_ov_fac.use_clamp = True
    n_ov_fac.location = (-180, 480)
    links.new(n_slope_mr.outputs["Result"], n_ov_fac.inputs[0])
    links.new(n_in.outputs["Overlay_Strength"], n_ov_fac.inputs[1])

    # Blend Base A <-> Overlay B (Color, Roughness, Normalized Vector Normal)
    n_col_ab = nodes.new("ShaderNodeMix")
    n_col_ab.data_type = "RGBA"
    n_col_ab.clamp_factor = True
    n_col_ab.location = (80, 320)
    links.new(n_ov_fac.outputs["Value"], n_col_ab.inputs["Factor"])
    links.new(n_in.outputs["Base_Color_A"], n_col_ab.inputs["A"])
    links.new(n_in.outputs["Base_Color_B"], n_col_ab.inputs["B"])

    n_rgh_ab = nodes.new("ShaderNodeMix")
    n_rgh_ab.data_type = "FLOAT"
    n_rgh_ab.clamp_factor = True
    n_rgh_ab.location = (80, 80)
    links.new(n_ov_fac.outputs["Value"], n_rgh_ab.inputs["Factor"])
    links.new(n_in.outputs["Roughness_A"], n_rgh_ab.inputs["A"])
    links.new(n_in.outputs["Roughness_B"], n_rgh_ab.inputs["B"])

    n_nrm_mix = nodes.new("ShaderNodeMix")
    n_nrm_mix.data_type = "VECTOR"
    n_nrm_mix.clamp_factor = True
    n_nrm_mix.location = (80, -180)
    links.new(n_ov_fac.outputs["Value"], n_nrm_mix.inputs["Factor"])
    links.new(n_in.outputs["Normal_A"], n_nrm_mix.inputs["A"])
    links.new(n_in.outputs["Normal_B"], n_nrm_mix.inputs["B"])

    n_nrm_norm = nodes.new("ShaderNodeVectorMath")
    n_nrm_norm.operation = "NORMALIZE"
    n_nrm_norm.location = (320, -180)
    links.new(n_nrm_mix.outputs["Result"], n_nrm_norm.inputs[0])

    # --- 2. Seam Mask Blend (from Geometry Proximity Named Attribute) ---
    n_col_seam = nodes.new("ShaderNodeMix")
    n_col_seam.data_type = "RGBA"
    n_col_seam.clamp_factor = True
    n_col_seam.location = (320, 320)
    links.new(n_in.outputs["Seam_Mask"], n_col_seam.inputs["Factor"])
    links.new(n_col_ab.outputs["Result"], n_col_seam.inputs["A"])
    links.new(n_in.outputs["Seam_Color"], n_col_seam.inputs["B"])

    # --- 3. Low-Zone Contact / Waterline (World Z relative to Zone_Z) ---
    n_z_rel = nodes.new("ShaderNodeMath")
    n_z_rel.operation = "SUBTRACT"
    n_z_rel.location = (-860, -280)
    links.new(n_sep_pos.outputs["Z"], n_z_rel.inputs[0])
    links.new(n_in.outputs["Zone_Z"], n_z_rel.inputs[1])

    n_z_mr = nodes.new("ShaderNodeMapRange")
    n_z_mr.clamp = True
    n_z_mr.location = (-640, -280)
    links.new(n_z_rel.outputs["Value"], n_z_mr.inputs["Value"])
    n_z_mr.inputs["From Min"].default_value = 0.0
    links.new(n_in.outputs["Zone_Height"], n_z_mr.inputs["From Max"])
    n_z_mr.inputs["To Min"].default_value = 1.0
    n_z_mr.inputs["To Max"].default_value = 0.0

    n_lz_fac = nodes.new("ShaderNodeMath")
    n_lz_fac.operation = "MULTIPLY"
    n_lz_fac.use_clamp = True
    n_lz_fac.location = (-400, -280)
    links.new(n_z_mr.outputs["Result"], n_lz_fac.inputs[0])
    links.new(n_in.outputs["LowZone_Strength"], n_lz_fac.inputs[1])

    # Darken Base Color in Low Zone (Multiply ~0.48)
    n_col_low = nodes.new("ShaderNodeMix")
    n_col_low.data_type = "RGBA"
    n_col_low.blend_type = "MULTIPLY"
    n_col_low.clamp_factor = True
    n_col_low.clamp_result = True
    n_col_low.location = (560, 320)
    links.new(n_lz_fac.outputs["Value"], n_col_low.inputs["Factor"])
    links.new(n_col_seam.outputs["Result"], n_col_low.inputs["A"])
    n_col_low.inputs["B"].default_value = (0.48, 0.50, 0.45, 1.0)

    # Low Zone Roughness: Wet_Mode=1 -> 0.12 (glossy wet), Wet_Mode=0 -> 0.88 (mud/moss)
    n_rgh_target = nodes.new("ShaderNodeMix")
    n_rgh_target.data_type = "FLOAT"
    n_rgh_target.clamp_factor = True
    n_rgh_target.location = (320, 40)
    links.new(n_in.outputs["Wet_Mode"], n_rgh_target.inputs["Factor"])
    n_rgh_target.inputs["A"].default_value = 0.88
    n_rgh_target.inputs["B"].default_value = 0.12

    n_rgh_low = nodes.new("ShaderNodeMix")
    n_rgh_low.data_type = "FLOAT"
    n_rgh_low.clamp_factor = True
    n_rgh_low.location = (560, 80)
    links.new(n_lz_fac.outputs["Value"], n_rgh_low.inputs["Factor"])
    links.new(n_rgh_ab.outputs["Result"], n_rgh_low.inputs["A"])
    links.new(n_rgh_target.outputs["Result"], n_rgh_low.inputs["B"])

    # --- 4. Macro + Micro Noise Breakup (anti-tiling, physically clamped <= 1.0) ---
    n_macro = nodes.new("ShaderNodeTexNoise")
    n_macro.location = (-380, -560)
    n_macro.inputs["Detail"].default_value = 5.0
    links.new(n_geo.outputs["Position"], n_macro.inputs["Vector"])
    links.new(n_in.outputs["Macro_Noise_Scale"], n_macro.inputs["Scale"])

    n_micro = nodes.new("ShaderNodeTexNoise")
    n_micro.location = (-380, -760)
    n_micro.inputs["Detail"].default_value = 8.0
    links.new(n_geo.outputs["Position"], n_micro.inputs["Vector"])
    links.new(n_in.outputs["Micro_Noise_Scale"], n_micro.inputs["Scale"])

    n_brk_mix = nodes.new("ShaderNodeMix")
    n_brk_mix.data_type = "FLOAT"
    n_brk_mix.location = (-120, -640)
    n_brk_mix.inputs["Factor"].default_value = 0.35
    links.new(n_macro.outputs["Fac"], n_brk_mix.inputs["A"])
    links.new(n_micro.outputs["Fac"], n_brk_mix.inputs["B"])

    # Map 0..1 -> 0.78..1.18 modulation factor
    n_brk_mr = nodes.new("ShaderNodeMapRange")
    n_brk_mr.clamp = True
    n_brk_mr.location = (120, -640)
    links.new(n_brk_mix.outputs["Result"], n_brk_mr.inputs["Value"])
    n_brk_mr.inputs["From Min"].default_value = 0.2
    n_brk_mr.inputs["From Max"].default_value = 0.8
    n_brk_mr.inputs["To Min"].default_value = 0.78
    n_brk_mr.inputs["To Max"].default_value = 1.18

    n_col_final = nodes.new("ShaderNodeMix")
    n_col_final.data_type = "RGBA"
    n_col_final.blend_type = "MULTIPLY"
    n_col_final.clamp_factor = True
    n_col_final.clamp_result = True  # Keep PBR albedo strictly <= 1.0
    n_col_final.location = (860, 320)
    links.new(n_in.outputs["Breakup_Strength"], n_col_final.inputs["Factor"])
    links.new(n_col_low.outputs["Result"], n_col_final.inputs["A"])
    links.new(n_brk_mr.outputs["Result"], n_col_final.inputs["B"])

    # Modulate roughness slightly with micro breakup
    n_rgh_final = nodes.new("ShaderNodeMix")
    n_rgh_final.data_type = "FLOAT"
    n_rgh_final.clamp_factor = True
    n_rgh_final.clamp_result = True
    n_rgh_final.location = (860, 80)
    links.new(n_in.outputs["Breakup_Strength"], n_rgh_final.inputs["Factor"])
    links.new(n_rgh_low.outputs["Result"], n_rgh_final.inputs["A"])
    links.new(n_brk_mix.outputs["Result"], n_rgh_final.inputs["B"])

    links.new(n_col_final.outputs["Result"], n_out.inputs["Base_Color"])
    links.new(n_rgh_final.outputs["Result"], n_out.inputs["Roughness"])
    links.new(n_nrm_norm.outputs["Vector"], n_out.inputs["Normal"])

    return ng


def create_multi_uv_layered_material(
    name: str,
    base_albedo_path: str | None = None,
    base_rough_path: str | None = None,
    base_normal_path: str | None = None,
    overlay_albedo_path: str | None = None,
    overlay_rough_path: str | None = None,
    overlay_normal_path: str | None = None,
    use_primary_uv_for_base: bool = False,
    world_scale_a: float = 0.5,
    world_scale_b: float = 0.8,
    box_blend: float = 0.28,
    seam_attr_name: str = "mask_seam",
    zone_z: float = 0.0,
    zone_height: float = 0.65,
    wet_mode: bool = False,
    slope_range: tuple[float, float] = (0.35, 0.75),
    overlay_strength: float = 0.75,
) -> bpy.types.Material:
    """Create a complete Multi-UV + 4-Layer PBR material using `NG_MultiUV_Layered_Master`.

    - When `use_primary_uv_for_base=True`, Layer A samples `UVMap` (preserving
      baked/sculpted hero UV details) while Layer B samples World-Space `BOX`
      projection (0% UV stretch) — true Dual-Space Multi-UV layering.
    - When `use_primary_uv_for_base=False`, both layers use World-Space `BOX`
      Triplanar projection (`Geometry.Position` scaled in meters).
    """
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()

    nodes = nt.nodes
    links = nt.links

    n_out = nodes.new("ShaderNodeOutputMaterial")
    n_out.location = (900, 0)
    n_bsdf = nodes.new("ShaderNodeBsdfPrincipled")
    n_bsdf.location = (560, 0)
    links.new(n_bsdf.outputs["BSDF"], n_out.inputs["Surface"])

    n_grp = nodes.new("ShaderNodeGroup")
    n_grp.node_tree = get_or_create_multi_uv_layered_group()
    n_grp.location = (220, 0)

    n_grp.inputs["Slope_Min"].default_value = float(slope_range[0])
    n_grp.inputs["Slope_Max"].default_value = float(slope_range[1])
    n_grp.inputs["Overlay_Strength"].default_value = float(overlay_strength)
    n_grp.inputs["Zone_Z"].default_value = float(zone_z)
    n_grp.inputs["Zone_Height"].default_value = float(zone_height)
    n_grp.inputs["Wet_Mode"].default_value = 1.0 if wet_mode else 0.0

    # Coordinates: Primary UV + World-Space Scaled Position
    n_tc = nodes.new("ShaderNodeTexCoord")
    n_tc.location = (-1100, 320)

    n_geo = nodes.new("ShaderNodeNewGeometry")
    n_geo.location = (-1100, -40)

    n_vscale_a = nodes.new("ShaderNodeVectorMath")
    n_vscale_a.operation = "SCALE"
    n_vscale_a.location = (-860, 120)
    links.new(n_geo.outputs["Position"], n_vscale_a.inputs[0])
    n_vscale_a.inputs["Scale"].default_value = float(world_scale_a)

    n_vscale_b = nodes.new("ShaderNodeVectorMath")
    n_vscale_b.operation = "SCALE"
    n_vscale_b.location = (-860, -180)
    links.new(n_geo.outputs["Position"], n_vscale_b.inputs[0])
    n_vscale_b.inputs["Scale"].default_value = float(world_scale_b)

    coord_a = n_tc.outputs["UV"] if use_primary_uv_for_base else n_vscale_a.outputs["Vector"]
    proj_a = "FLAT" if use_primary_uv_for_base else "BOX"

    def _wire_image(path: str | None, is_data: bool, coord_out, proj: str, x: float, y: float):
        img = _load_image_safe(path, is_data=is_data) if path else None
        if img is None:
            return None
        t = nodes.new("ShaderNodeTexImage")
        t.image = img
        t.projection = proj
        if proj == "BOX":
            t.projection_blend = float(box_blend)
        t.location = (x, y)
        links.new(coord_out, t.inputs["Vector"])
        return t

    # Layer A
    ta_col = _wire_image(base_albedo_path, False, coord_a, proj_a, -520, 420)
    if ta_col:
        links.new(ta_col.outputs["Color"], n_grp.inputs["Base_Color_A"])

    ta_rgh = _wire_image(base_rough_path, True, coord_a, proj_a, -520, 180)
    if ta_rgh:
        links.new(ta_rgh.outputs["Color"], n_grp.inputs["Roughness_A"])

    ta_nrm = _wire_image(base_normal_path, True, coord_a, proj_a, -520, -60)
    if ta_nrm:
        nmap_a = nodes.new("ShaderNodeNormalMap")
        nmap_a.location = (-180, -60)
        links.new(ta_nrm.outputs["Color"], nmap_a.inputs["Color"])
        links.new(nmap_a.outputs["Normal"], n_grp.inputs["Normal_A"])
    else:
        links.new(n_geo.outputs["Normal"], n_grp.inputs["Normal_A"])

    # Layer B (Always World-Space BOX Triplanar — 0% UV stretch)
    tb_col = _wire_image(overlay_albedo_path, False, n_vscale_b.outputs["Vector"], "BOX", -520, -320)
    if tb_col:
        links.new(tb_col.outputs["Color"], n_grp.inputs["Base_Color_B"])

    tb_rgh = _wire_image(overlay_rough_path, True, n_vscale_b.outputs["Vector"], "BOX", -520, -560)
    if tb_rgh:
        links.new(tb_rgh.outputs["Color"], n_grp.inputs["Roughness_B"])

    tb_nrm = _wire_image(overlay_normal_path, True, n_vscale_b.outputs["Vector"], "BOX", -520, -800)
    if tb_nrm:
        nmap_b = nodes.new("ShaderNodeNormalMap")
        nmap_b.location = (-180, -800)
        links.new(tb_nrm.outputs["Color"], nmap_b.inputs["Color"])
        links.new(nmap_b.outputs["Normal"], n_grp.inputs["Normal_B"])
    else:
        links.new(n_geo.outputs["Normal"], n_grp.inputs["Normal_B"])

    # Seam Proximity Attribute
    n_attr = nodes.new("ShaderNodeAttribute")
    n_attr.attribute_name = seam_attr_name
    n_attr.location = (-180, -340)
    links.new(n_attr.outputs["Fac"], n_grp.inputs["Seam_Mask"])

    links.new(n_grp.outputs["Base_Color"], n_bsdf.inputs["Base Color"])
    links.new(n_grp.outputs["Roughness"], n_bsdf.inputs["Roughness"])
    links.new(n_grp.outputs["Normal"], n_bsdf.inputs["Normal"])
    return mat


# ---------------------------------------------------------------------------
# Translucent Foliage Shader (No Alpha Squaring)
# ---------------------------------------------------------------------------

def create_foliage_translucent_material(
    name: str,
    albedo_path: str | None = None,
    alpha_path: str | None = None,
    base_color: tuple[float, float, float, float] = (0.14, 0.28, 0.10, 1.0),
    translucency: float = 0.28,
    roughness: float = 0.42,
    desaturate: float = 0.85,
) -> bpy.types.Material:
    """Create a luminous, non-plastic foliage material with `Translucent BSDF`
    and clean single-pass Alpha masking (never wiring Alpha to both BSDF and Mix).
    """
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()

    nodes = nt.nodes
    links = nt.links

    n_out = nodes.new("ShaderNodeOutputMaterial")
    n_out.location = (820, 0)
    n_bsdf = nodes.new("ShaderNodeBsdfPrincipled")
    n_bsdf.location = (100, 120)
    n_bsdf.inputs["Roughness"].default_value = float(roughness)

    n_trans = nodes.new("ShaderNodeBsdfTranslucent")
    n_trans.location = (100, -140)

    n_hsv = nodes.new("ShaderNodeHueSaturation")
    n_hsv.location = (-180, 120)
    n_hsv.inputs["Saturation"].default_value = float(desaturate)
    n_hsv.inputs["Color"].default_value = base_color

    alpha_socket = None
    if albedo_path:
        img = _load_image_safe(albedo_path, is_data=False)
        if img is not None:
            t_alb = nodes.new("ShaderNodeTexImage")
            t_alb.image = img
            t_alb.location = (-500, 140)
            links.new(t_alb.outputs["Color"], n_hsv.inputs["Color"])
            if not alpha_path:
                alpha_socket = t_alb.outputs["Alpha"]

    if alpha_path:
        img_a = _load_image_safe(alpha_path, is_data=True)
        if img_a is not None:
            t_alp = nodes.new("ShaderNodeTexImage")
            t_alp.image = img_a
            t_alp.location = (-500, -160)
            alpha_socket = t_alp.outputs["Color"]

    links.new(n_hsv.outputs["Color"], n_bsdf.inputs["Base Color"])
    links.new(n_hsv.outputs["Color"], n_trans.inputs["Color"])

    n_mix_leaf = nodes.new("ShaderNodeMixShader")
    n_mix_leaf.location = (380, 40)
    n_mix_leaf.inputs["Fac"].default_value = float(translucency)
    links.new(n_bsdf.outputs["BSDF"], n_mix_leaf.inputs[1])
    links.new(n_trans.outputs["BSDF"], n_mix_leaf.inputs[2])

    if alpha_socket is not None:
        n_tr = nodes.new("ShaderNodeBsdfTransparent")
        n_tr.location = (380, -160)
        n_mix_a = nodes.new("ShaderNodeMixShader")
        n_mix_a.location = (600, 0)
        links.new(alpha_socket, n_mix_a.inputs["Fac"])
        links.new(n_tr.outputs["BSDF"], n_mix_a.inputs[1])
        links.new(n_mix_leaf.outputs["Shader"], n_mix_a.inputs[2])
        links.new(n_mix_a.outputs["Shader"], n_out.inputs["Surface"])
    else:
        links.new(n_mix_leaf.outputs["Shader"], n_out.inputs["Surface"])

    return mat
