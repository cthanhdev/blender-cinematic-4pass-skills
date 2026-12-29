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

    nt = getattr(scene, "compositing_node_group", None)
    if nt is None:
        results.append(_check_result("comp_04_tree", False, "scene.compositing_node_group is None."))
        return results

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

    # Check wired inputs (14 classic or 19 FX-upgraded sockets; zero dummy sockets)
    n_in = next((n for n in nt.nodes if n.type == "GROUP_INPUT"), None)
    if n_in is None:
        results.append(_check_result("comp_04_sockets", False, "No NodeGroupInput found in COMP_04."))
    else:
        unlinked = [s.name for s in n_in.outputs if s.name and not s.is_linked]
        linked_cnt = sum(1 for s in n_in.outputs if s.is_linked)
        results.append(
            _check_result(
                "comp_04_sockets",
                linked_cnt >= 14 and len(unlinked) == 0,
                f"linked={linked_cnt}, unlinked={unlinked}",
            )
        )

    # Report active optical FX sockets (Streaks / DirBlur / Flare)
    fx_names = ("ENABLE_STREAKS", "ENABLE_DIR_BLUR", "ENABLE_FLARE")
    fx_state = []
    for fname in fx_names:
        sock = next((s for s in nt.interface.items_tree if getattr(s, "in_out", "") == "INPUT" and s.name == fname), None)
        if sock is not None:
            fx_state.append(f"{fname}={float(sock.default_value):.0f}")
    if fx_state:
        results.append(_check_result("comp_04_optical_fx", True, ", ".join(fx_state)))

    # Enforce reference-lighting v2.3 no post-vignette rule
    if forbid_vignette:
        en_vig = next((s for s in nt.interface.items_tree if getattr(s, "in_out", "") == "INPUT" and s.name == "ENABLE_VIGNETTE"), None)
        if en_vig is not None:
            val = float(en_vig.default_value)
            results.append(
                _check_result(
                    "no_post_vignette",
                    val <= 0.01,
                    f"ENABLE_VIGNETTE={val:.2f} (reference-lighting v2.3 requires 0.0 by default; use 3D shadow blockers).",
                    severity="WARN" if val > 0.01 else "PASS",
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
