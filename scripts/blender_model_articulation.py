"""Blender 5.3.1 Model Articulation & Non-Rigid Deformation Tools.

Solves the rigid "rotate X/Y/Z only" problem by adding real articulation and
non-rigid deformation via pure Blender 5.3.1 Data API (zero mouse/UI hacks):
1. `add_joint_chain_rig` + `pose_joint_chain`: builds a multi-joint `Armature`
   along any mesh's primary axis and assigns smooth distance-based Vertex Group
   weights in Python (works even on non-manifold `.glb` scans), enabling
   multi-angle joint bending while preserving mesh continuity (Zero-Tear).
2. `add_lattice_deform`: FFD Lattice cage for soft global bending/leaning of
   roofs, walls, statues, and rocks without tearing geometry or stretching UVs.
3. `deform_along_curve`: bends walls, bridges, roots, vines, or dragon/creature
   bodies along a 3D spline path.
4. `add_rock_shape_variation`: World-space procedural `DISPLACE` so duplicated
   rocks/ruins have genuinely different silhouettes instead of rotated clones.
"""

from __future__ import annotations

import math
from typing import Callable, Sequence

import bpy
from mathutils import Euler, Vector


# ---------------------------------------------------------------------------
# 1. Multi-Joint Armature Chain (Pure Python Smooth Weighting)
# ---------------------------------------------------------------------------

def _detect_primary_axis(obj: bpy.types.Object) -> int:
    """Return local axis index (0=X, 1=Y, 2=Z) with the largest bounding span."""
    corners = [Vector(c) for c in obj.bound_box]
    spans = [
        max(c[i] for c in corners) - min(c[i] for c in corners)
        for i in range(3)
    ]
    return max(range(3), key=lambda i: spans[i])


def add_joint_chain_rig(
    obj: bpy.types.Object,
    num_bones: int = 5,
    axis: str = "AUTO",
    falloff_sharpness: float = 2.0,
    armature_name: str | None = None,
    collection: bpy.types.Collection | None = None,
) -> bpy.types.Object:
    """Create a connected `num_bones` joint chain `Armature` inside `obj` and
    assign smooth Vertex Group weights directly in Python.

    Parameters
    ----------
    obj : bpy.types.Object
        Target MESH object to articulate.
    num_bones : int
        Number of connected joints along the primary axis (>= 2).
    axis : str
        `'AUTO'` (longest bbox axis), `'X'`, `'Y'`, or `'Z'`.
    falloff_sharpness : float
        Controls blend smoothness between neighboring joints (1.5=soft, 3.0=crisp).
    """
    if obj.type != "MESH" or obj.data is None:
        raise ValueError(f"Expected MESH object, got {obj.type}")
    num_bones = max(2, int(num_bones))

    axis_map = {"X": 0, "Y": 1, "Z": 2}
    ax_idx = _detect_primary_axis(obj) if axis.upper() == "AUTO" else axis_map[axis.upper()]

    corners = [Vector(c) for c in obj.bound_box]
    c_min = Vector((min(c.x for c in corners), min(c.y for c in corners), min(c.z for c in corners)))
    c_max = Vector((max(c.x for c in corners), max(c.y for c in corners), max(c.z for c in corners)))
    center = 0.5 * (c_min + c_max)

    start_val = c_min[ax_idx]
    end_val = c_max[ax_idx]
    span = max(1e-4, end_val - start_val)

    arm_name = armature_name or f"RIG_{obj.name}_Joints"
    arm_data = bpy.data.armatures.new(arm_name)
    arm_obj = bpy.data.objects.new(arm_name, arm_data)
    arm_obj.matrix_world = obj.matrix_world.copy()

    target_col = collection or (obj.users_collection[0] if obj.users_collection else bpy.context.scene.collection)
    target_col.objects.link(arm_obj)

    # Create connected bone chain in Edit Mode (safe in headless --background)
    view_layer = bpy.context.view_layer
    prev_active = view_layer.objects.active
    view_layer.objects.active = arm_obj
    bpy.ops.object.mode_set(mode="EDIT")
    try:
        ebones = arm_data.edit_bones
        prev_eb = None
        for i in range(num_bones):
            t0 = i / num_bones
            t1 = (i + 1) / num_bones
            head = center.copy()
            tail = center.copy()
            head[ax_idx] = start_val + t0 * span
            tail[ax_idx] = start_val + t1 * span

            eb = ebones.new(f"Joint_{i:02d}")
            eb.head = head
            eb.tail = tail
            if prev_eb is not None:
                eb.parent = prev_eb
                eb.use_connect = True
            prev_eb = eb
    finally:
        bpy.ops.object.mode_set(mode="OBJECT")
        view_layer.objects.active = prev_active

    # Assign smooth Gaussian-like Vertex Group weights in pure Data API
    bone_names = [f"Joint_{i:02d}" for i in range(num_bones)]
    vgroups = []
    for bname in bone_names:
        vg = obj.vertex_groups.get(bname)
        if vg is None:
            vg = obj.vertex_groups.new(name=bname)
        vgroups.append(vg)

    # Precompute bone centers in normalized [0..1] space along axis
    bone_centers = [(i + 0.5) / num_bones for i in range(num_bones)]
    sigma = max(1e-4, 1.0 / (num_bones * max(0.5, falloff_sharpness * 0.55)))

    for v in obj.data.vertices:
        t = (v.co[ax_idx] - start_val) / span
        raw_weights = [
            math.exp(-0.5 * ((t - bc) / sigma) ** 2)
            for bc in bone_centers
        ]
        total = sum(raw_weights)
        if total <= 1e-9:
            # Fallback to nearest bone
            nearest = min(range(num_bones), key=lambda idx: abs(t - bone_centers[idx]))
            vgroups[nearest].add([v.index], 1.0, "REPLACE")
        else:
            for idx, w in enumerate(raw_weights):
                nw = w / total
                if nw > 1e-3:
                    vgroups[idx].add([v.index], nw, "REPLACE")

    # Bind via Armature modifier
    mod = obj.modifiers.get("ARM_JointChain")
    if mod is None:
        mod = obj.modifiers.new("ARM_JointChain", "ARMATURE")
    mod.object = arm_obj
    mod.use_vertex_groups = True
    return arm_obj


def pose_joint_chain(
    arm_obj: bpy.types.Object,
    joint_rotations_deg: Sequence[tuple[float, float, float]],
) -> None:
    """Pose each bone in `arm_obj` by `(rx, ry, rz)` degrees in local bone space.

    Allows multi-angle bending (S-curves, organic branches, curved tails/necks)
    without rotating the mesh rigidly as a single block.
    """
    if arm_obj.type != "ARMATURE":
        raise ValueError(f"Expected ARMATURE object, got {arm_obj.type}")
    for idx, rot_deg in enumerate(joint_rotations_deg):
        bname = f"Joint_{idx:02d}"
        pb = arm_obj.pose.bones.get(bname)
        if pb is None:
            continue
        pb.rotation_mode = "XYZ"
        pb.rotation_euler = Euler(
            (math.radians(rot_deg[0]), math.radians(rot_deg[1]), math.radians(rot_deg[2])),
            "XYZ",
        )


# ---------------------------------------------------------------------------
# 2. Lattice FFD Soft Deformation (Zero-Tear Global Bend)
# ---------------------------------------------------------------------------

def add_lattice_deform(
    obj: bpy.types.Object,
    resolution: tuple[int, int, int] = (3, 3, 3),
    bend_fn: Callable[[float, float, float], tuple[float, float, float]] | None = None,
    lattice_name: str | None = None,
    collection: bpy.types.Collection | None = None,
) -> bpy.types.Object:
    """Attach a 3D FFD `Lattice` matching `obj`'s bounding box and displace
    lattice control points via `bend_fn(u, v, w)` where `u, v, w in [0, 1]`.

    Returns the created Lattice object. Preserves 100% mesh continuity & UVs.
    """
    corners = [Vector(c) for c in obj.bound_box]
    c_min = Vector((min(c.x for c in corners), min(c.y for c in corners), min(c.z for c in corners)))
    c_max = Vector((max(c.x for c in corners), max(c.y for c in corners), max(c.z for c in corners)))
    center_local = 0.5 * (c_min + c_max)
    dims = Vector((
        max(1e-3, c_max.x - c_min.x),
        max(1e-3, c_max.y - c_min.y),
        max(1e-3, c_max.z - c_min.z),
    ))

    lat_name = lattice_name or f"LAT_{obj.name}"
    lat_data = bpy.data.lattices.new(lat_name)
    lat_data.points_u, lat_data.points_v, lat_data.points_w = (
        max(2, resolution[0]),
        max(2, resolution[1]),
        max(2, resolution[2]),
    )
    lat_data.interpolation_type_u = "KEY_BSPLINE"
    lat_data.interpolation_type_v = "KEY_BSPLINE"
    lat_data.interpolation_type_w = "KEY_BSPLINE"

    lat_obj = bpy.data.objects.new(lat_name, lat_data)
    lat_obj.matrix_world = obj.matrix_world.copy()
    lat_obj.location = obj.matrix_world @ center_local
    lat_obj.scale = (
        obj.scale.x * dims.x,
        obj.scale.y * dims.y,
        obj.scale.z * dims.z,
    )

    target_col = collection or (obj.users_collection[0] if obj.users_collection else bpy.context.scene.collection)
    target_col.objects.link(lat_obj)

    if bend_fn is not None:
        nu, nv, nw = lat_data.points_u, lat_data.points_v, lat_data.points_w
        idx = 0
        for kw in range(nw):
            w = kw / max(1, nw - 1)
            for kv in range(nv):
                v = kv / max(1, nv - 1)
                for ku in range(nu):
                    u = ku / max(1, nu - 1)
                    dx, dy, dz = bend_fn(u, v, w)
                    pt = lat_data.points[idx]
                    pt.co_deform.x += dx
                    pt.co_deform.y += dy
                    pt.co_deform.z += dz
                    idx += 1

    mod = obj.modifiers.get("LAT_Deform")
    if mod is None:
        mod = obj.modifiers.new("LAT_Deform", "LATTICE")
    mod.object = lat_obj
    return lat_obj


# ---------------------------------------------------------------------------
# 3. Curve Path Deformation (Walls, Bridges, Roots, Vines, Dragons)
# ---------------------------------------------------------------------------

def deform_along_curve(
    obj: bpy.types.Object,
    points: Sequence[tuple[float, float, float]],
    deform_axis: str = "POS_X",
    curve_name: str | None = None,
    collection: bpy.types.Collection | None = None,
) -> bpy.types.Object:
    """Create a smooth NURBS/POLY curve from `points` and attach a `CURVE`
    modifier to `obj` so it bends naturally along the path.
    """
    if len(points) < 2:
        raise ValueError("deform_along_curve requires at least 2 control points.")

    cname = curve_name or f"CRV_Deform_{obj.name}"
    cdata = bpy.data.curves.new(cname, type="CURVE")
    cdata.dimensions = "3D"
    spline = cdata.splines.new("NURBS")
    spline.points.add(len(points) - 1)
    for idx, pt in enumerate(points):
        spline.points[idx].co = (pt[0], pt[1], pt[2], 1.0)
    spline.use_endpoint_u = True

    cobj = bpy.data.objects.new(cname, cdata)
    target_col = collection or (obj.users_collection[0] if obj.users_collection else bpy.context.scene.collection)
    target_col.objects.link(cobj)

    mod = obj.modifiers.get("CRV_PathDeform")
    if mod is None:
        mod = obj.modifiers.new("CRV_PathDeform", "CURVE")
    mod.object = cobj
    mod.deform_axis = deform_axis
    return cobj


# ---------------------------------------------------------------------------
# 4. World-Space Rock / Ruin Silhouette Variation (No Rotated Clones)
# ---------------------------------------------------------------------------

def add_rock_shape_variation(
    obj: bpy.types.Object,
    strength: float = 0.15,
    noise_scale: float = 1.5,
    tex_name: str = "TEX_RockShapeVar_Clouds",
    modifier_name: str = "DISP_RockVariation",
) -> bpy.types.DisplaceModifier:
    """Attach a `DISPLACE` modifier driven by World-space (`GLOBAL`) procedural
    Clouds noise so every copy of a rock/ruin mesh gets a genuinely distinct
    3D silhouette based on its world location instead of looking like a rotated clone.
    """
    tex = bpy.data.textures.get(tex_name)
    if tex is None:
        tex = bpy.data.textures.new(tex_name, type="CLOUDS")
        tex.noise_scale = noise_scale
        tex.noise_depth = 3

    mod = obj.modifiers.get(modifier_name)
    if mod is None:
        mod = obj.modifiers.new(modifier_name, "DISPLACE")
    mod.texture = tex
    mod.texture_coords = "GLOBAL"
    mod.strength = float(strength)
    mod.mid_level = 0.5
    return mod
