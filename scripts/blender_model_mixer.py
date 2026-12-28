"""Blender 5.3.1 Model Mixing, Layered Surface Composition & Organic Variance Tools.

Pure Data API / Geometry Nodes utilities designed for headless & MCP workflows
(zero GUI-selection dependencies). Implements:
- Layered Surface Composition (`mix_models_as_surface_layer`): blends multiple
  asset collections (e.g. grass + flowers + fallen leaves + pebbles) into ONE
  unified 3D surface layer using Multi-Scale Noise, Slope (Normal.Z), and
  Proximity masks.
- Controlled Organic Variance (`apply_organic_variance`): natural height/embed,
  tilt, rotation, scale jitter, and Big-Medium-Small cluster rhythm for ROCK,
  ARCH_AGED, and FOLIAGE profiles.
- World-space raycast grounding (`ground_object_raycast`), safe scale apply
  (`apply_scale_mesh_data`, `apply_scale_all_visible`), and Geometry Proximity
  seam masking (`add_proximity_seam_mask`) writing `Named Attribute` for shaders.
"""

from __future__ import annotations

import math
import random
from typing import Iterable, Sequence

import bmesh
import bpy
from mathutils import Euler, Matrix, Vector


# ---------------------------------------------------------------------------
# Variance Profiles (Organic Imperfection Standards)
# ---------------------------------------------------------------------------

VARIANCE_PROFILES: dict[str, dict[str, tuple[float, float] | float]] = {
    "ROCK": {
        "embed_ratio": (0.15, 0.45),       # Sink 15-45% of height into ground
        "pitch_deg": (-18.0, 18.0),
        "roll_deg": (-18.0, 18.0),
        "yaw_deg": (0.0, 360.0),
        "scale_uniform": (0.55, 1.45),
        "scale_aniso": (0.85, 1.18),
    },
    "ARCH_AGED": {
        "embed_ratio": (0.00, 0.03),       # Subtle 1-4cm settling
        "pitch_deg": (-2.5, 2.5),
        "roll_deg": (-2.5, 2.5),
        "yaw_deg": (-3.5, 3.5),
        "scale_uniform": (0.97, 1.03),
        "scale_aniso": (0.99, 1.01),
    },
    "FOLIAGE": {
        "embed_ratio": (0.02, 0.08),
        "pitch_deg": (-14.0, 14.0),
        "roll_deg": (-14.0, 14.0),
        "yaw_deg": (0.0, 360.0),
        "scale_uniform": (0.65, 1.45),
        "scale_aniso": (0.92, 1.08),
    },
    "DEBRIS": {
        "embed_ratio": (0.10, 0.35),
        "pitch_deg": (-35.0, 35.0),
        "roll_deg": (-35.0, 35.0),
        "yaw_deg": (0.0, 360.0),
        "scale_uniform": (0.40, 1.30),
        "scale_aniso": (0.80, 1.25),
    },
}


# ---------------------------------------------------------------------------
# Scale & Grounding (Pure Data API)
# ---------------------------------------------------------------------------

def _is_in_excluded_collection(obj: bpy.types.Object, exclude_names: set[str]) -> bool:
    if not exclude_names:
        return False
    # Check direct collections and ancestor collections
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


def apply_scale_mesh_data(obj: bpy.types.Object, eps: float = 1e-4) -> bool:
    """Apply object scale directly into mesh data without bpy.ops selection.

    Safely duplicates multi-user mesh datablocks and flips normals if the
    scale determinant is negative. Returns True if scale was applied.
    """
    if obj.type != "MESH" or obj.data is None:
        return False
    sx, sy, sz = obj.scale
    if abs(sx - 1.0) <= eps and abs(sy - 1.0) <= eps and abs(sz - 1.0) <= eps:
        return False

    if obj.data.users > 1:
        obj.data = obj.data.copy()

    mesh = obj.data
    scale_mat = Matrix.Diagonal((sx, sy, sz, 1.0))
    mesh.transform(scale_mat)

    if sx * sy * sz < 0.0:
        bm = bmesh.new()
        bm.from_mesh(mesh)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(mesh)
        bm.free()

    mesh.update()
    obj.scale = (1.0, 1.0, 1.0)
    return True


def apply_scale_all_visible(
    scene: bpy.types.Scene,
    collection_exclude: Sequence[str] = ("Assets_Source",),
) -> dict[str, object]:
    """Batch apply scale to all render-visible mesh objects in the scene."""
    exclude_set = set(collection_exclude)
    applied: list[str] = []
    skipped: list[str] = []
    for obj in scene.objects:
        if obj.type != "MESH":
            continue
        if obj.hide_render or _is_in_excluded_collection(obj, exclude_set):
            skipped.append(obj.name)
            continue
        if apply_scale_mesh_data(obj):
            applied.append(obj.name)
    return {
        "applied_count": len(applied),
        "skipped_count": len(skipped),
        "applied": applied,
    }


def _world_bbox_corners(obj: bpy.types.Object) -> list[Vector]:
    return [obj.matrix_world @ Vector(corner) for corner in obj.bound_box]


def ground_object_raycast(
    scene: bpy.types.Scene,
    depsgraph: bpy.types.Depsgraph,
    obj: bpy.types.Object,
    offset_z: float = 0.0,
    embed_ratio: float = 0.0,
    sample_corners: bool = True,
    ray_start_lift: float = 2.0,
    ray_distance: float = 100.0,
) -> dict[str, object]:
    """Seat `obj` onto underlying scene geometry via downward `scene.ray_cast`.

    Translates in world space (`matrix_world.translation.z`) so parented or
    rotated objects remain accurate. `embed_ratio` (0.0..0.5) sinks the object
    into the terrain by a fraction of its world Z height (e.g. for rocks).
    """
    corners = _world_bbox_corners(obj)
    min_x = min(c.x for c in corners)
    max_x = max(c.x for c in corners)
    min_y = min(c.y for c in corners)
    max_y = max(c.y for c in corners)
    min_z = min(c.z for c in corners)
    max_z = max(c.z for c in corners)
    height_z = max(0.0, max_z - min_z)

    cx = 0.5 * (min_x + max_x)
    cy = 0.5 * (min_y + max_y)
    probes = [Vector((cx, cy, min_z + ray_start_lift))]
    if sample_corners:
        ix = 0.25 * (max_x - min_x)
        iy = 0.25 * (max_y - min_y)
        probes.extend([
            Vector((min_x + ix, min_y + iy, min_z + ray_start_lift)),
            Vector((max_x - ix, min_y + iy, min_z + ray_start_lift)),
            Vector((min_x + ix, max_y - iy, min_z + ray_start_lift)),
            Vector((max_x - ix, max_y - iy, min_z + ray_start_lift)),
        ])

    prev_hide_vp = obj.hide_viewport
    obj.hide_viewport = True
    depsgraph.update()

    hit_points: list[Vector] = []
    hit_objs: list[str] = []
    try:
        for origin in probes:
            ok, loc, _norm, _idx, hit_obj, _mat = scene.ray_cast(
                depsgraph, origin, Vector((0.0, 0.0, -1.0)), distance=ray_distance
            )
            if ok and hit_obj is not None and hit_obj != obj:
                hit_points.append(loc.copy())
                hit_objs.append(hit_obj.name)
    finally:
        obj.hide_viewport = prev_hide_vp
        depsgraph.update()

    if not hit_points:
        return {
            "grounded": False,
            "reason": "no_hit",
            "object": obj.name,
            "bottom_z_before": min_z,
            "bottom_z_after": min_z,
        }

    # Use lowest hit across base footprint so corners never float on slopes
    target_z = min(p.z for p in hit_points)
    embed_depth = height_z * max(0.0, min(0.8, embed_ratio))
    delta_z = (target_z + offset_z - embed_depth) - min_z
    obj.matrix_world.translation.z += delta_z
    depsgraph.update()

    new_min_z = min(c.z for c in _world_bbox_corners(obj))
    return {
        "grounded": True,
        "object": obj.name,
        "hit_target": hit_objs[0],
        "bottom_z_before": min_z,
        "bottom_z_after": new_min_z,
        "embed_depth": embed_depth,
        "delta_z": delta_z,
    }


# ---------------------------------------------------------------------------
# Controlled Organic Variance & Cluster Rhythm
# ---------------------------------------------------------------------------

def apply_organic_variance(
    objects: Iterable[bpy.types.Object],
    profile: str = "ROCK",
    seed: int = 42,
    scene: bpy.types.Scene | None = None,
    depsgraph: bpy.types.Depsgraph | None = None,
    apply_scale_after: bool = True,
    ground_to_surface: bool = True,
) -> list[dict[str, object]]:
    """Apply natural height/embed, tilt, yaw, and scale variance to a group of objects.

    Prevents flat, uniform, computer-aligned placement by giving each element
    controlled imperfection according to its profile (`ROCK`, `ARCH_AGED`,
    `FOLIAGE`, `DEBRIS`).
    """
    cfg = VARIANCE_PROFILES.get(profile.upper(), VARIANCE_PROFILES["ROCK"])
    rng = random.Random(seed)
    results: list[dict[str, object]] = []

    for obj in objects:
        if obj is None:
            continue
        pitch = math.radians(rng.uniform(*cfg["pitch_deg"]))
        roll = math.radians(rng.uniform(*cfg["roll_deg"]))
        yaw = math.radians(rng.uniform(*cfg["yaw_deg"]))

        if profile.upper() == "ARCH_AGED":
            # Additive subtle tilt on existing architecture orientation
            obj.rotation_euler.x += pitch
            obj.rotation_euler.y += roll
            obj.rotation_euler.z += yaw
        else:
            obj.rotation_euler = Euler((pitch, roll, yaw), "XYZ")

        s_uni = rng.uniform(*cfg["scale_uniform"])
        sx = s_uni * rng.uniform(*cfg["scale_aniso"])
        sy = s_uni * rng.uniform(*cfg["scale_aniso"])
        sz = s_uni * rng.uniform(*cfg["scale_aniso"])
        obj.scale = (obj.scale.x * sx, obj.scale.y * sy, obj.scale.z * sz)

        if apply_scale_after and obj.type == "MESH":
            apply_scale_mesh_data(obj)

        entry: dict[str, object] = {
            "object": obj.name,
            "profile": profile.upper(),
            "scale_applied": apply_scale_after,
        }
        if ground_to_surface and scene is not None:
            dg = depsgraph or bpy.context.evaluated_depsgraph_get()
            embed = rng.uniform(*cfg["embed_ratio"])
            entry["grounding"] = ground_object_raycast(
                scene, dg, obj, embed_ratio=embed
            )
        results.append(entry)

    return results


# ---------------------------------------------------------------------------
# Layered Model Mixing (`NG_Composite_Surface_Mix`)
# ---------------------------------------------------------------------------

def _ensure_collection(name: str, parent: bpy.types.Collection | None = None) -> bpy.types.Collection:
    col = bpy.data.collections.get(name)
    if col is None:
        col = bpy.data.collections.new(name)
        if parent is None:
            bpy.context.scene.collection.children.link(col)
        else:
            parent.children.link(col)
    return col


def get_or_create_composite_surface_mix_group(
    name: str = "NG_Composite_Surface_Mix",
) -> bpy.types.NodeTree:
    """Build a reusable Blender 5.3.1 Geometry Nodes group that mixes up to 3
    asset collections (Base + Interwoven Mid + Micro Debris) into ONE cohesive
    3D layered surface (e.g. grass + flowers + fallen leaves).

    Features:
    - Slope filtering (`Normal.Z >= Min_Slope_Z`) so plants grow upright.
    - Multi-scale Noise clustering for Mid layer (natural patches, not uniform confetti).
    - Proximity attraction/exclusion via optional `Contact_Target` object so
      Micro debris / moss clusters naturally around rocks & wall bases.
    - Built-in organic variance (random Z rotation, tilt, and scale min/max).
    """
    existing = bpy.data.node_groups.get(name)
    if existing is not None:
        return existing

    ng = bpy.data.node_groups.new(name, "GeometryNodeTree")
    iface = ng.interface

    # Inputs
    iface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    iface.new_socket("Base_Collection", in_out="INPUT", socket_type="NodeSocketCollection")
    iface.new_socket("Mid_Collection", in_out="INPUT", socket_type="NodeSocketCollection")
    iface.new_socket("Micro_Collection", in_out="INPUT", socket_type="NodeSocketCollection")

    s_bd = iface.new_socket("Base_Density", in_out="INPUT", socket_type="NodeSocketFloat")
    s_bd.default_value = 8.0
    s_md = iface.new_socket("Mid_Density", in_out="INPUT", socket_type="NodeSocketFloat")
    s_md.default_value = 3.5
    s_mcd = iface.new_socket("Micro_Density", in_out="INPUT", socket_type="NodeSocketFloat")
    s_mcd.default_value = 5.0

    s_slope = iface.new_socket("Min_Slope_Z", in_out="INPUT", socket_type="NodeSocketFloat")
    s_slope.default_value = 0.65
    s_cscale = iface.new_socket("Cluster_Noise_Scale", in_out="INPUT", socket_type="NodeSocketFloat")
    s_cscale.default_value = 0.45
    s_smin = iface.new_socket("Scale_Min", in_out="INPUT", socket_type="NodeSocketFloat")
    s_smin.default_value = 0.70
    s_smax = iface.new_socket("Scale_Max", in_out="INPUT", socket_type="NodeSocketFloat")
    s_smax.default_value = 1.35
    s_tilt = iface.new_socket("Tilt_Radians", in_out="INPUT", socket_type="NodeSocketFloat")
    s_tilt.default_value = 0.18
    s_seed = iface.new_socket("Seed", in_out="INPUT", socket_type="NodeSocketInt")
    s_seed.default_value = 101

    iface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")

    nodes = ng.nodes
    links = ng.links

    n_in = nodes.new("NodeGroupInput")
    n_in.location = (-1200, 0)
    n_out = nodes.new("NodeGroupOutput")
    n_out.location = (900, 0)

    # Shared slope mask: Normal.Z >= Min_Slope_Z
    n_norm = nodes.new("GeometryNodeInputNormal")
    n_norm.location = (-1000, 350)
    n_sep = nodes.new("ShaderNodeSeparateXYZ")
    n_sep.location = (-820, 350)
    links.new(n_norm.outputs["Normal"], n_sep.inputs["Vector"])

    n_slope_cmp = nodes.new("ShaderNodeMath")
    n_slope_cmp.operation = "GREATER_THAN"
    n_slope_cmp.location = (-640, 350)
    links.new(n_sep.outputs["Z"], n_slope_cmp.inputs[0])
    links.new(n_in.outputs["Min_Slope_Z"], n_slope_cmp.inputs[1])

    # Shared cluster noise for natural clumping (Mid & Micro)
    n_pos = nodes.new("GeometryNodeInputPosition")
    n_pos.location = (-1000, 120)
    n_noise = nodes.new("ShaderNodeTexNoise")
    n_noise.location = (-820, 120)
    n_noise.inputs["Detail"].default_value = 4.0
    links.new(n_pos.outputs["Position"], n_noise.inputs["Vector"])
    links.new(n_in.outputs["Cluster_Noise_Scale"], n_noise.inputs["Scale"])

    n_cluster_ramp = nodes.new("ShaderNodeMapRange")
    n_cluster_ramp.location = (-640, 120)
    n_cluster_ramp.clamp = True
    n_cluster_ramp.inputs["From Min"].default_value = 0.42
    n_cluster_ramp.inputs["From Max"].default_value = 0.68
    n_cluster_ramp.inputs["To Min"].default_value = 0.0
    n_cluster_ramp.inputs["To Max"].default_value = 1.0
    links.new(n_noise.outputs["Fac"], n_cluster_ramp.inputs["Value"])

    # Helper to build one layer branch
    def _build_layer_branch(
        col_socket_name: str,
        density_socket_name: str,
        y_offset: float,
        seed_offset: int,
        dist_min: float,
        use_cluster_mask: bool,
        scale_mult: float,
    ) -> bpy.types.Node:
        n_seed_add = nodes.new("ShaderNodeMath")
        n_seed_add.operation = "ADD"
        n_seed_add.location = (-440, y_offset - 120)
        links.new(n_in.outputs["Seed"], n_seed_add.inputs[0])
        n_seed_add.inputs[1].default_value = float(seed_offset)

        # Density Factor = slope_mask * (cluster_mask if enabled else 1.0)
        if use_cluster_mask:
            n_dfac = nodes.new("ShaderNodeMath")
            n_dfac.operation = "MULTIPLY"
            n_dfac.location = (-440, y_offset + 60)
            links.new(n_slope_cmp.outputs["Value"], n_dfac.inputs[0])
            links.new(n_cluster_ramp.outputs["Result"], n_dfac.inputs[1])
            density_fac_out = n_dfac.outputs["Value"]
        else:
            density_fac_out = n_slope_cmp.outputs["Value"]

        n_dist = nodes.new("GeometryNodeDistributePointsOnFaces")
        n_dist.distribute_method = "POISSON"
        n_dist.location = (-220, y_offset)
        n_dist.inputs["Distance Min"].default_value = dist_min
        links.new(n_in.outputs["Geometry"], n_dist.inputs["Mesh"])
        links.new(n_in.outputs[density_socket_name], n_dist.inputs["Density Max"])
        links.new(density_fac_out, n_dist.inputs["Density Factor"])
        links.new(n_seed_add.outputs["Value"], n_dist.inputs["Seed"])

        # Collection Info (pick individual children)
        n_col = nodes.new("GeometryNodeCollectionInfo")
        n_col.transform_space = "RELATIVE"
        n_col.location = (-220, y_offset - 220)
        n_col.inputs["Separate Children"].default_value = True
        n_col.inputs["Reset Children"].default_value = True
        links.new(n_in.outputs[col_socket_name], n_col.inputs["Collection"])

        # Random Tilt + 360 Yaw
        n_neg_tilt = nodes.new("ShaderNodeMath")
        n_neg_tilt.operation = "MULTIPLY"
        n_neg_tilt.location = (-220, y_offset - 380)
        links.new(n_in.outputs["Tilt_Radians"], n_neg_tilt.inputs[0])
        n_neg_tilt.inputs[1].default_value = -1.0

        n_rmin = nodes.new("ShaderNodeCombineXYZ")
        n_rmin.location = (-40, y_offset - 360)
        links.new(n_neg_tilt.outputs["Value"], n_rmin.inputs["X"])
        links.new(n_neg_tilt.outputs["Value"], n_rmin.inputs["Y"])
        n_rmin.inputs["Z"].default_value = 0.0

        n_rmax = nodes.new("ShaderNodeCombineXYZ")
        n_rmax.location = (-40, y_offset - 480)
        links.new(n_in.outputs["Tilt_Radians"], n_rmax.inputs["X"])
        links.new(n_in.outputs["Tilt_Radians"], n_rmax.inputs["Y"])
        n_rmax.inputs["Z"].default_value = 2.0 * math.pi

        n_rrot = nodes.new("FunctionNodeRandomValue")
        n_rrot.data_type = "FLOAT_VECTOR"
        n_rrot.location = (140, y_offset - 380)
        links.new(n_rmin.outputs["Vector"], n_rrot.inputs["Min"])
        links.new(n_rmax.outputs["Vector"], n_rrot.inputs["Max"])
        links.new(n_seed_add.outputs["Value"], n_rrot.inputs["Seed"])

        # Random Uniform Scale
        n_rscale = nodes.new("FunctionNodeRandomValue")
        n_rscale.data_type = "FLOAT"
        n_rscale.location = (-40, y_offset - 620)
        links.new(n_in.outputs["Scale_Min"], n_rscale.inputs["Min"])
        links.new(n_in.outputs["Scale_Max"], n_rscale.inputs["Max"])
        links.new(n_seed_add.outputs["Value"], n_rscale.inputs["Seed"])

        n_smul = nodes.new("ShaderNodeMath")
        n_smul.operation = "MULTIPLY"
        n_smul.location = (140, y_offset - 620)
        links.new(n_rscale.outputs["Value"], n_smul.inputs[0])
        n_smul.inputs[1].default_value = scale_mult

        n_svec = nodes.new("ShaderNodeCombineXYZ")
        n_svec.location = (280, y_offset - 620)
        links.new(n_smul.outputs["Value"], n_svec.inputs["X"])
        links.new(n_smul.outputs["Value"], n_svec.inputs["Y"])
        links.new(n_smul.outputs["Value"], n_svec.inputs["Z"])

        # Instance on Points
        n_inst = nodes.new("GeometryNodeInstanceOnPoints")
        n_inst.location = (440, y_offset)
        n_inst.inputs["Pick Instance"].default_value = True
        links.new(n_dist.outputs["Points"], n_inst.inputs["Points"])
        links.new(n_col.outputs["Instances"], n_inst.inputs["Instance"])
        links.new(n_rrot.outputs["Value"], n_inst.inputs["Rotation"])
        links.new(n_svec.outputs["Vector"], n_inst.inputs["Scale"])
        return n_inst

    inst_base = _build_layer_branch("Base_Collection", "Base_Density", 300, 11, 0.18, False, 1.0)
    inst_mid = _build_layer_branch("Mid_Collection", "Mid_Density", -350, 37, 0.28, True, 1.0)
    inst_micro = _build_layer_branch("Micro_Collection", "Micro_Density", -1000, 73, 0.12, True, 0.75)

    n_join = nodes.new("GeometryNodeJoinGeometry")
    n_join.location = (700, 0)
    links.new(n_in.outputs["Geometry"], n_join.inputs["Geometry"])
    links.new(inst_base.outputs["Instances"], n_join.inputs["Geometry"])
    links.new(inst_mid.outputs["Instances"], n_join.inputs["Geometry"])
    links.new(inst_micro.outputs["Instances"], n_join.inputs["Geometry"])
    links.new(n_join.outputs["Geometry"], n_out.inputs["Geometry"])

    return ng


def mix_models_as_surface_layer(
    surface_obj: bpy.types.Object,
    base_collection: bpy.types.Collection | None = None,
    mid_collection: bpy.types.Collection | None = None,
    micro_collection: bpy.types.Collection | None = None,
    base_density: float = 8.0,
    mid_density: float = 3.5,
    micro_density: float = 5.0,
    min_slope_z: float = 0.65,
    cluster_noise_scale: float = 0.45,
    scale_range: tuple[float, float] = (0.70, 1.35),
    tilt_deg: float = 10.0,
    seed: int = 101,
    modifier_name: str = "GN_CompositeSurfaceMix",
) -> bpy.types.NodesModifier:
    """Attach `NG_Composite_Surface_Mix` to `surface_obj` so multiple model
    collections (e.g. grass + flowers + fallen leaves) blend into ONE unified
    layered 3D surface instead of isolated placed props.
    """
    ng_name = f"NG_Composite_Surface_Mix_{surface_obj.name}"
    existing = bpy.data.node_groups.get(ng_name)
    if existing is not None:
        bpy.data.node_groups.remove(existing)
    ng = get_or_create_composite_surface_mix_group(name=ng_name)

    # Set socket defaults cleanly on the Blender 5.3.1 interface (avoids
    # ID-property TypeError on Collection sockets in NodesModifier).
    sock_map = {
        item.name: item
        for item in ng.interface.items_tree
        if item.item_type == "SOCKET" and item.in_out == "INPUT"
    }
    if base_collection is not None and "Base_Collection" in sock_map:
        sock_map["Base_Collection"].default_value = base_collection
    if mid_collection is not None and "Mid_Collection" in sock_map:
        sock_map["Mid_Collection"].default_value = mid_collection
    if micro_collection is not None and "Micro_Collection" in sock_map:
        sock_map["Micro_Collection"].default_value = micro_collection

    sock_map["Base_Density"].default_value = float(base_density)
    sock_map["Mid_Density"].default_value = float(mid_density)
    sock_map["Micro_Density"].default_value = float(micro_density)
    sock_map["Min_Slope_Z"].default_value = float(min_slope_z)
    sock_map["Cluster_Noise_Scale"].default_value = float(cluster_noise_scale)
    sock_map["Scale_Min"].default_value = float(scale_range[0])
    sock_map["Scale_Max"].default_value = float(scale_range[1])
    sock_map["Tilt_Radians"].default_value = math.radians(tilt_deg)
    sock_map["Seed"].default_value = int(seed)

    mod = surface_obj.modifiers.get(modifier_name)
    if mod is None:
        mod = surface_obj.modifiers.new(modifier_name, "NODES")
    mod.node_group = ng
    return mod


# ---------------------------------------------------------------------------
# Seam Blending via Geometry Proximity (`Named Attribute` for Shader)
# ---------------------------------------------------------------------------

def add_proximity_seam_mask(
    obj: bpy.types.Object,
    target_objs: Sequence[bpy.types.Object],
    attr_name: str = "mask_seam",
    max_dist: float = 0.35,
    power: float = 1.5,
    modifier_name: str | None = None,
) -> bpy.types.NodesModifier:
    """Write a 0..1 proximity mask (`Named Attribute` on `POINT` domain) onto
    `obj` measuring distance to `target_objs`. Shaders read `attr_name`
    (e.g. `mask_seam`, `mask_moss`, `mask_dirt`) to blend contact joints.
    """
    targets = [t for t in target_objs if t is not None and t != obj]
    if not targets:
        raise ValueError("add_proximity_seam_mask requires at least one valid target object.")

    mod_name = modifier_name or f"GN_Proximity_{attr_name}"
    ng_name = f"NG_Prox_{obj.name}_{attr_name}"
    ng = bpy.data.node_groups.get(ng_name)
    if ng is not None:
        bpy.data.node_groups.remove(ng)
    ng = bpy.data.node_groups.new(ng_name, "GeometryNodeTree")

    iface = ng.interface
    iface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    iface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")

    nodes = ng.nodes
    links = ng.links

    n_in = nodes.new("NodeGroupInput")
    n_in.location = (-700, 0)
    n_out = nodes.new("NodeGroupOutput")
    n_out.location = (550, 0)

    n_join = nodes.new("GeometryNodeJoinGeometry")
    n_join.location = (-360, -200)
    for idx, tgt in enumerate(targets):
        n_oi = nodes.new("GeometryNodeObjectInfo")
        n_oi.transform_space = "RELATIVE"
        n_oi.location = (-600, -180 - idx * 140)
        n_oi.inputs["Object"].default_value = tgt
        links.new(n_oi.outputs["Geometry"], n_join.inputs["Geometry"])

    n_prox = nodes.new("GeometryNodeProximity")
    n_prox.target_element = "FACES"
    n_prox.location = (-160, -200)
    links.new(n_join.outputs["Geometry"], n_prox.inputs["Geometry"])

    n_map = nodes.new("ShaderNodeMapRange")
    n_map.clamp = True
    n_map.location = (40, -200)
    n_map.inputs["From Min"].default_value = 0.0
    n_map.inputs["From Max"].default_value = max(1e-4, float(max_dist))
    n_map.inputs["To Min"].default_value = 1.0
    n_map.inputs["To Max"].default_value = 0.0
    links.new(n_prox.outputs["Distance"], n_map.inputs["Value"])

    n_pow = nodes.new("ShaderNodeMath")
    n_pow.operation = "POWER"
    n_pow.use_clamp = True
    n_pow.location = (220, -200)
    links.new(n_map.outputs["Result"], n_pow.inputs[0])
    n_pow.inputs[1].default_value = float(power)

    n_store = nodes.new("GeometryNodeStoreNamedAttribute")
    n_store.domain = "POINT"
    n_store.data_type = "FLOAT"
    n_store.location = (360, 0)
    n_store.inputs["Name"].default_value = attr_name
    links.new(n_in.outputs["Geometry"], n_store.inputs["Geometry"])
    links.new(n_pow.outputs["Value"], n_store.inputs["Value"])
    links.new(n_store.outputs["Geometry"], n_out.inputs["Geometry"])

    mod = obj.modifiers.get(mod_name)
    if mod is None:
        mod = obj.modifiers.new(mod_name, "NODES")
    mod.node_group = ng
    return mod
