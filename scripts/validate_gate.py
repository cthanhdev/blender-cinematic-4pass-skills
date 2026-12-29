"""Automated 4-Pass Gate Validator for Blender 5.3.1 (`scripts/validate_gate.py`).

Replaces "prompt-only reminders" with hard, objective PASS/FAIL checks before
presenting Gate #2 (`CLAY + MIST`) or `FINAL` (`RAW + COMP + Breakdown 2x2`).

Usage inside Blender Python / MCP:
    import sys; sys.path.insert(0, r"C:\\Users\\CThanhDev\\Documents\\03-Creative\\Blender\\scripts")
    import validate_gate
    report = validate_gate.run_gate_check(bpy.context.scene, gate="final", project_dir=r"...")
    print(validate_gate.format_report(report))

Usage via Blender CLI:
    blender.exe --background scene.blend --python scripts/validate_gate.py -- --gate gate2 --project-dir "01_Projects\\MyScene"
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from typing import Any

import bpy


def _check_result(check_id: str, passed: bool, detail: str, severity: str = "FAIL") -> dict[str, Any]:
    return {
        "id": check_id,
        "status": "PASS" if passed else severity,
        "passed": bool(passed),
        "detail": detail,
    }


def _iter_collection_tree(col: bpy.types.Collection):
    yield col
    for child in col.children:
        yield from _iter_collection_tree(child)


def _check_aspect_239(scene: bpy.types.Scene) -> dict[str, Any]:
    rx = int(scene.render.resolution_x)
    ry = int(scene.render.resolution_y)
    ratio = rx / max(1, ry)
    ok = abs(ratio - 2.39) <= 0.03
    return _check_result(
        "aspect_239",
        ok,
        f"{rx}x{ry} (ratio={ratio:.3f}; target Cine 2.39:1)",
    )


def _check_camera_sensor(scene: bpy.types.Scene) -> dict[str, Any]:
    cam = scene.camera
    if cam is None or cam.data is None:
        return _check_result("active_camera", False, "No active camera assigned.")
    sw = float(cam.data.sensor_width)
    sf = str(cam.data.sensor_fit)
    ok = sf in ("HORIZONTAL", "AUTO") and abs(sw - 36.0) <= 0.1
    return _check_result(
        "active_camera",
        ok,
        f"camera={cam.name}, sensor_fit={sf}, sensor_width={sw:.1f}mm (target HORIZONTAL 36.0mm)",
        severity="WARN" if not ok else "PASS",
    )


def _check_assets_source_hidden(scene: bpy.types.Scene) -> dict[str, Any]:
    src_col = bpy.data.collections.get("Assets_Source")
    if src_col is None:
        return _check_result("assets_source_hidden", True, "No Assets_Source collection present.")
    leaked: list[str] = []
    for col in _iter_collection_tree(src_col):
        if not col.hide_render:
            leaked.append(f"collection:{col.name}")
        for obj in col.objects:
            if obj.type == "MESH" and not obj.hide_render:
                leaked.append(f"object:{obj.name}")
    ok = len(leaked) == 0
    detail = "All Assets_Source collections/meshes hidden from render." if ok else f"Leaked into render: {', '.join(leaked[:8])}"
    return _check_result("assets_source_hidden", ok, detail)


def _check_cycles_safety(scene: bpy.types.Scene, require_mist_bounces: bool = True) -> list[dict[str, Any]]:
    results: list[dict[str, Any]] = []
    if scene.render.engine != "CYCLES":
        results.append(
            _check_result(
                "render_engine",
                True,
                f"Current engine={scene.render.engine} (Cycles checks skipped).",
                severity="WARN",
            )
        )
        return results

    cyc = scene.cycles
    if require_mist_bounces:
        tb = int(cyc.transparent_max_bounces)
        tb_ok = tb >= 32
        tb_sev = "FAIL" if tb < 16 else ("WARN" if tb < 32 else "PASS")
        results.append(
            _check_result(
                "transparent_max_bounces",
                tb_ok,
                f"transparent_max_bounces={tb} (max-quality target >= 32, min >= 16 for alpha leaves/mist)",
                severity=tb_sev,
            )
        )

    # Ensure textures are NOT artificially throttled/downscaled
    use_simp = bool(scene.render.use_simplify)
    tex_lim = str(getattr(cyc, "texture_limit_render", "OFF"))
    tex_ok = (not use_simp) and (tex_lim == "OFF")
    results.append(
        _check_result(
            "no_texture_throttle",
            tex_ok,
            f"use_simplify={use_simp}, texture_limit_render={tex_lim} (target False / OFF for full native 4K-8K textures)",
            severity="WARN" if not tex_ok else "PASS",
        )
    )

    # Check if volume_step_rate / volume_max_steps were customized while volume_biased=False
    biased = bool(getattr(cyc, "volume_biased", False))
    sr = float(getattr(cyc, "volume_step_rate", 1.0))
    ms = int(getattr(cyc, "volume_max_steps", 1024))
    has_vol_tuning = (abs(sr - 1.0) > 1e-3) or (ms < 1024)
    if has_vol_tuning and not biased:
        results.append(
            _check_result(
                "volume_biased_sync",
                False,
                f"volume_step_rate={sr}, volume_max_steps={ms} have NO effect while volume_biased=False in Blender 5.3!",
                severity="WARN",
            )
        )
    else:
        results.append(
            _check_result(
                "volume_biased_sync",
                True,
                f"volume_biased={biased}, step_rate={sr}, max_steps={ms}",
            )
        )
    return results


def _check_mist_config(scene: bpy.types.Scene) -> dict[str, Any]:
    main_vl = next((vl for vl in scene.view_layers if vl.name != "VL_CleanPasses"), scene.view_layers[0])
    use_mist = bool(main_vl.use_pass_mist)
    w_mist = bool(scene.world and scene.world.mist_settings.use_mist)
    show_mist = bool(scene.camera and scene.camera.data.show_mist)
    ok = use_mist and w_mist
    detail = f"view_layer.use_pass_mist={use_mist}, world.mist.use_mist={w_mist}, camera.show_mist={show_mist}"
    if scene.world:
        ms = scene.world.mist_settings
        detail += f", start={ms.start:.1f}, depth={ms.depth:.1f}, falloff={ms.falloff}"
    return _check_result("mist_pass_config", ok, detail)


def _check_comp_04(scene: bpy.types.Scene, forbid_vignette: bool = True) -> list[dict[str, Any]]:
    results: list[dict[str, Any]] = []
    vl_clean = scene.view_layers.get("VL_CleanPasses")
    results.append(
        _check_result(
            "vl_clean_passes",
            vl_clean is not None and vl_clean.use_pass_mist and vl_clean.use_pass_ambient_occlusion,
            "VL_CleanPasses present with Mist + AO passes." if vl_clean else "VL_CleanPasses missing!",
        )
    )

    root_nt = getattr(scene, "compositing_node_group", None)
    if root_nt is None:
        results.append(_check_result("comp_04_tree", False, "scene.compositing_node_group is None."))
        return results

    results.append(
        _check_result(
            "compositing_enabled",
            bool(scene.render.use_compositing),
            f"scene.render.use_compositing={bool(scene.render.use_compositing)} (must be True for final COMP_04 render).",
        )
    )

    # Detect wrapped COMP_04_SCENE_ROOT -> COMP_04_MASTER (prevents Blender 5.3.1 root NodeGroupInput=0 bug!)
    master_node = root_nt.nodes.get("COMP_04_MASTER")
    if master_node is not None and master_node.type == "GROUP" and master_node.node_tree is not None:
        nt = master_node.node_tree
        has_root_in = any(n.type == "GROUP_INPUT" for n in root_nt.nodes)
        results.append(
            _check_result(
                "no_root_group_input_bug",
                not has_root_in,
                "COMP_04_MASTER wrapped in COMP_04_SCENE_ROOT (all 19 control sockets evaluated live)."
                if not has_root_in
                else "Root compositor still uses NodeGroupInput (silently drops defaults to 0.0 in Blender 5.3.1!).",
            )
        )
        root_out = next((n for n in root_nt.nodes if n.type == "GROUP_OUTPUT"), None)
        missing_pass_links = [
            nm for nm in ("Image", "Mist")
            if nm not in master_node.inputs or not master_node.inputs[nm].is_linked
        ]
        out_linked = bool(root_out and "Image" in root_out.inputs and root_out.inputs["Image"].is_linked)
        wiring_ok = (not missing_pass_links) and out_linked
        results.append(
            _check_result(
                "comp_04_root_wiring",
                wiring_ok,
                "COMP_04_MASTER Image/Mist inputs and root Output linked."
                if wiring_ok
                else f"missing_pass_links={missing_pass_links}, root_output_linked={out_linked}",
            )
        )
    else:
        nt = root_nt
        has_root_in = any(n.type == "GROUP_INPUT" for n in root_nt.nodes)
        if has_root_in:
            results.append(
                _check_result(
                    "no_root_group_input_bug",
                    False,
                    "Root scene.compositing_node_group uses NodeGroupInput directly (Blender 5.3.1 evaluates defaults as 0.0!). Wrap in COMP_04_SCENE_ROOT via setup_comp_04_master().",
                )
            )

    def _get_ctrl_val(name: str):
        if master_node is not None and name in master_node.inputs:
            return float(master_node.inputs[name].default_value)
        sock = next((s for s in nt.interface.items_tree if getattr(s, "in_out", "") == "INPUT" and s.name == name), None)
        return float(sock.default_value) if sock is not None else None

    expected = {
        "GRP_01_MIST_GRADING",
        "GRP_02_SKY_MASK",
        "GRP_03_AO_INTEGRATION",
        "GRP_04_ATMOSPHERIC_GLOW",
        "GRP_05_COLOR_BALANCE",
        "GRP_06_VIGNETTE_OUTPUT",
    }
    actual = {n.name for n in nt.nodes if n.type == "GROUP"}
    missing = sorted(expected - actual)
    results.append(
        _check_result(
            "comp_04_modules",
            len(missing) == 0,
            "All 6 GRP_01..GRP_06 modules present." if not missing else f"Missing modules: {', '.join(missing)}",
        )
    )

    # Check wired inputs (exclude pass inputs Image/Mist/AO/Env/Alpha if wrapped)
    pass_inputs = {"Image", "Mist", "AO", "Env", "Alpha"}
    n_in = next((n for n in nt.nodes if n.type == "GROUP_INPUT"), None)
    if n_in is None:
        results.append(_check_result("comp_04_sockets", False, "No NodeGroupInput found in COMP_04."))
    else:
        unlinked = [s.name for s in n_in.outputs if s.name and not s.is_linked]
        ctrl_linked = sum(1 for s in n_in.outputs if s.name and s.name not in pass_inputs and s.is_linked)
        results.append(
            _check_result(
                "comp_04_sockets",
                ctrl_linked >= 14 and len(unlinked) == 0,
                f"linked={ctrl_linked}, unlinked={unlinked}",
            )
        )

    # Report active optical FX sockets (Streaks / DirBlur / Flare)
    fx_names = ("ENABLE_STREAKS", "ENABLE_DIR_BLUR", "ENABLE_FLARE")
    fx_state = []
    for fname in fx_names:
        val = _get_ctrl_val(fname)
        if val is not None:
            fx_state.append(f"{fname}={val:.0f}")
    if fx_state:
        results.append(_check_result("comp_04_optical_fx", True, ", ".join(fx_state)))

    # Enforce no double-fog washout when 3D Volume Scatter box is active
    # (check COL_Volumetrics recursively plus any active volume-only mesh in scene)
    def _is_vol_only_mat(mat) -> bool:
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

    vol_col = bpy.data.collections.get("COL_Volumetrics")
    has_vol_in_col = bool(
        vol_col
        and any(
            o.type == "MESH" and not o.hide_render
            for c in _iter_collection_tree(vol_col)
            for o in c.objects
        )
    )
    has_vol_anywhere = any(
        o.type == "MESH"
        and not o.hide_render
        and o.material_slots
        and all(s.material is not None and _is_vol_only_mat(s.material) for s in o.material_slots)
        for o in scene.objects
    )
    has_vol_mesh = has_vol_in_col or has_vol_anywhere
    en_mist = _get_ctrl_val("ENABLE_MIST")
    mist_str = _get_ctrl_val("MIST_STRENGTH")
    if has_vol_mesh and en_mist is not None and mist_str is not None:
        double_fog = en_mist > 0.5 and mist_str > 0.10
        results.append(
            _check_result(
                "no_double_fog",
                not double_fog,
                f"has_3d_vol={has_vol_mesh}, ENABLE_MIST={en_mist:.0f}, MIST_STRENGTH={mist_str:.2f}"
                + (" (WARN: double fog lifts dark shadows into flat grey milk! Set ENABLE_MIST=0 when 3D volume box is active.)" if double_fog else ""),
                severity="WARN" if double_fog else "PASS",
            )
        )

    # Enforce reference-lighting v3.0 no post-vignette rule
    if forbid_vignette:
        en_vig = _get_ctrl_val("ENABLE_VIGNETTE")
        if en_vig is not None:
            results.append(
                _check_result(
                    "no_post_vignette",
                    en_vig <= 0.01,
                    f"ENABLE_VIGNETTE={en_vig:.2f} (reference-lighting v3.0 requires 0.0 by default; use 3D shadow blockers/dark framing leaves).",
                    severity="WARN" if en_vig > 0.01 else "PASS",
                )
            )
    return results


def _check_mist_image_stats(mist_path: str, is_diorama: bool = False) -> dict[str, Any]:
    if not os.path.isfile(mist_path):
        return _check_result("mist_image_stats", False, f"Missing file: {mist_path}")
    import numpy as np

    im = bpy.data.images.load(mist_path, check_existing=False)
    try:
        w, h = im.size
        buf = np.empty(w * h * 4, dtype=np.float32)
        im.pixels.foreach_get(buf)
        luma = buf.reshape((h, w, 4))[:, :, 0]
        p10, p50, p90 = (float(np.percentile(luma, q)) for q in (10, 50, 90))
        pct_white = float(np.mean(luma >= 0.999) * 100.0)
        # Span check: avoid flat compressed Mist
        spread = p90 - p10
        ok = spread >= 0.30
        note = f"p10={p10:.3f}, p50={p50:.3f}, p90={p90:.3f}, spread={spread:.3f}, white_1.0={pct_white:.1f}%"
        if not is_diorama and pct_white > 35.0:
            ok = False
            note += " | WARN: >35% pure white 1.000 (check Rule #4 horizon!)"
        return _check_result("mist_image_stats", ok, note)
    finally:
        bpy.data.images.remove(im)


def _check_output_files(project_dir: str, required: tuple[str, ...]) -> dict[str, Any]:
    renders_dir = os.path.join(project_dir, "renders")
    missing = [f for f in required if not os.path.isfile(os.path.join(renders_dir, f))]
    ok = len(missing) == 0
    detail = f"All {len(required)} files exist in renders\\." if ok else f"Missing in renders\\: {', '.join(missing)}"
    return _check_result("output_files", ok, detail)


def run_gate_check(
    scene: bpy.types.Scene,
    gate: str = "gate2",
    project_dir: str | None = None,
    is_diorama: bool = False,
) -> dict[str, Any]:
    """Run automated PASS/FAIL checks for `gate2` (CLAY+MIST) or `final`."""
    gate_norm = gate.lower().strip()
    checks: list[dict[str, Any]] = [
        _check_aspect_239(scene),
        _check_camera_sensor(scene),
        _check_assets_source_hidden(scene),
        _check_mist_config(scene),
    ]
    checks.extend(_check_cycles_safety(scene, require_mist_bounces=True))

    if gate_norm == "final":
        checks.extend(_check_comp_04(scene, forbid_vignette=True))

    if project_dir:
        req = (
            ("01_clay.png", "02_mist.png")
            if gate_norm == "gate2"
            else ("01_clay.png", "02_mist.png", "03_raw.png", "04_comp.png", "00_breakdown_4pass.png")
        )
        checks.append(_check_output_files(project_dir, req))
        mist_path = os.path.join(project_dir, "renders", "02_mist.png")
        if os.path.isfile(mist_path):
            checks.append(_check_mist_image_stats(mist_path, is_diorama=is_diorama))

    fails = [c for c in checks if c["status"] == "FAIL"]
    warns = [c for c in checks if c["status"] == "WARN"]
    return {
        "gate": gate_norm,
        "overall": "FAIL" if fails else ("PASS_WITH_WARN" if warns else "PASS"),
        "fail_count": len(fails),
        "warn_count": len(warns),
        "checks": checks,
    }


def format_report(report: dict[str, Any]) -> str:
    lines = [
        f"=== GATE VALIDATION: {report['gate'].upper()} -> {report['overall']} "
        f"(fail={report['fail_count']}, warn={report['warn_count']}) ==="
    ]
    for c in report["checks"]:
        lines.append(f"[{c['status']:4s}] {c['id']}: {c['detail']}")
    return "\n".join(lines)


def _parse_cli_args() -> argparse.Namespace:
    argv = sys.argv
    if "--" in argv:
        argv = argv[argv.index("--") + 1 :]
    else:
        argv = []
    parser = argparse.ArgumentParser(description="Validate Blender 4-Pass Gate conditions.")
    parser.add_argument("--gate", default="gate2", choices=["gate2", "final"])
    parser.add_argument("--project-dir", default=None)
    parser.add_argument("--diorama", action="store_true")
    parser.add_argument("--json", action="store_true")
    return parser.parse_args(argv)


if __name__ == "__main__":
    args = _parse_cli_args()
    rep = run_gate_check(
        bpy.context.scene,
        gate=args.gate,
        project_dir=args.project_dir,
        is_diorama=args.diorama,
    )
    if args.json:
        print(json.dumps(rep, indent=2, ensure_ascii=False))
    else:
        print(format_report(rep))
    if rep["overall"] == "FAIL":
        sys.exit(2)
