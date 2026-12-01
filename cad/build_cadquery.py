"""Rebuild the PCHE in CadQuery (OpenCascade) from the same parameter table as the SolidCraft model.

Purpose
-------
1. Independent cross-check of the SolidCraft feature tree: two CAD kernels, one parameter table,
   volumes compared against the closed-form values in ``pche.geometry``.
2. Produce neutral interchange and viewer files: STEP, a colour-coded GLB for the web viewer,
   and a reduced-size STL (GitHub's interactive STL viewer chokes on very large meshes).

Usage
-----
    python cad/build_cadquery.py                # full model -> cad/*.step, cad/glb/*.glb, volume_check.json
    python cad/build_cadquery.py --demo-stl     # also write the reduced demo core STL
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import cadquery as cq

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from pche.geometry import CadParams, total_volume, core_volume  # noqa: E402

GROUP_COLOURS = {          # RGBA 0..1
    "hot": (0.86, 0.22, 0.18, 1.0),
    "cold": (0.15, 0.40, 0.80, 1.0),
    "end": (0.62, 0.64, 0.67, 1.0),
    "hot_cap": (0.95, 0.55, 0.12, 1.0),
    "cold_cap": (0.10, 0.65, 0.65, 1.0),
}


def _box(x0, x1, y0, y1, z0, z1) -> cq.Workplane:
    return cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))


def _grooves(p: CadParams, x0: float, length: float, z_top: float) -> cq.Workplane:
    ys = [-p.Wc / 2 + p.pitch / 2 + i * p.pitch for i in range(p.n_ch)]
    return (cq.Workplane("YZ", origin=(x0, 0, 0))
            .pushPoints([(y, z_top) for y in ys]).circle(p.d / 2).extrude(length))


def hot_plate(p: CadParams) -> cq.Workplane:
    plate = _box(-p.L / 2, p.L / 2, -p.W / 2, p.W / 2, 0, p.tp)
    return plate.cut(_grooves(p, -p.L / 2, p.L, p.tp))


def cold_plate(p: CadParams) -> cq.Workplane:
    z0, z1 = p.tp, 2 * p.tp
    plate = _box(-p.L / 2, p.L / 2, -p.W / 2, p.W / 2, z0, z1)
    y0, y1 = -p.Wc / 2, p.W / 2 + 1.0
    for xa in (-p.L / 2 + p.e - p.wh, p.L / 2 - p.e):
        plate = plate.cut(_box(xa, xa + p.wh, y0, y1, z1 - p.hp, z1 + 1.0))
    return plate.cut(_grooves(p, -p.L / 2 + p.e, p.L - 2 * p.e, z1))


def hot_cap_in(p: CadParams) -> cq.Workplane:
    xo = -p.L / 2 - p.capL
    cap = _box(xo, -p.L / 2, -p.W / 2 - p.tcap, p.W / 2 + p.tcap, -p.tcap, p.H + p.tcap)
    cap = cap.cut(_box(-p.L / 2 - p.hd, -p.L / 2, -p.W / 2, p.W / 2, 0, p.H))
    boss = (cq.Workplane("YZ", origin=(xo - p.nz_len, 0, 0)).center(0, p.H / 2)
            .circle(p.nz_od / 2).extrude(p.nz_len))
    cap = cap.union(boss)
    bore = (cq.Workplane("YZ", origin=(xo - p.nz_len - 1.0, 0, 0)).center(0, p.H / 2)
            .circle(p.nz_id / 2).extrude(p.nz_len + 1.0 + p.tcap + 1.0))
    return cap.cut(bore)


def cold_cap_in(p: CadParams) -> cq.Workplane:
    xc = p.L / 2 - p.e + p.wh / 2
    hw = p.wp / 2 + p.tcap
    yo = p.W / 2 + p.capL
    cap = _box(xc - hw, xc + hw, p.W / 2, yo, -p.tcap, p.H + p.tcap)
    cap = cap.cut(_box(xc - p.wp / 2, xc + p.wp / 2, p.W / 2 - 1.0, p.W / 2 + p.hd, 0, p.H))
    boss = (cq.Workplane("XZ", origin=(0, yo, 0)).center(xc, p.H / 2)
            .circle(p.nz_od / 2).extrude(-p.nz_len))                 # XZ normal is -Y: negative goes +Y
    cap = cap.union(boss)
    bore = (cq.Workplane("XZ", origin=(0, yo + p.nz_len + 1.0, 0)).center(xc, p.H / 2)
            .circle(p.nz_id / 2).extrude(p.nz_len + 1.0 + p.tcap + 1.0))
    return cap.cut(bore)


def build(p: CadParams) -> list[tuple[str, str, cq.Shape]]:
    """Return [(name, group, solid)] for every body, matching the SolidCraft body list."""
    parts: list[tuple[str, str, cq.Shape]] = []
    hp, cp = hot_plate(p).val(), cold_plate(p).val()
    for i in range(p.n_side):
        dz = 2 * p.tp * i
        parts.append((f"HotPlate_{i+1:02d}", "hot", hp.moved(cq.Location(cq.Vector(0, 0, dz)))))
        parts.append((f"ColdPlate_{i+1:02d}", "cold", cp.moved(cq.Location(cq.Vector(0, 0, dz)))))
    parts.append(("BasePlate", "end", _box(-p.L / 2, p.L / 2, -p.W / 2, p.W / 2, -p.tcap, 0).val()))
    parts.append(("CoverPlate", "end", _box(-p.L / 2, p.L / 2, -p.W / 2, p.W / 2, p.H, p.H + p.tcap).val()))
    hci, cci = hot_cap_in(p).val(), cold_cap_in(p).val()
    parts.append(("HotCapIn", "hot_cap", hci))
    parts.append(("HotCapOut", "hot_cap", hci.mirror("YZ")))
    parts.append(("ColdCapIn", "cold_cap", cci))
    parts.append(("ColdCapOut", "cold_cap", cci.mirror("YZ")))
    return parts


def write_step(parts, path: Path) -> None:
    assy = cq.Assembly(name="PCHE_HVAC_5kW")
    for name, group, solid in parts:
        assy.add(cq.Workplane(obj=solid), name=name, color=cq.Color(*GROUP_COLOURS[group]))
    assy.save(str(path))


def write_glb(parts, path: Path, tol: float = 0.03, ang: float = 0.35) -> int:
    import numpy as np
    import trimesh
    scene = trimesh.Scene()
    tris = 0
    for name, group, solid in parts:
        v, f = solid.tessellate(tol, ang)
        verts = np.array([[c.x, c.y, c.z] for c in v])
        mesh = trimesh.Trimesh(verts, np.array(f), process=True)
        rgba = (np.array(GROUP_COLOURS[group]) * 255).astype(np.uint8)
        mesh.visual = trimesh.visual.ColorVisuals(mesh, face_colors=np.tile(rgba, (len(mesh.faces), 1)))
        scene.add_geometry(mesh, node_name=name, geom_name=name)
        tris += len(mesh.faces)
    scene.export(str(path))
    return tris


def write_stl(parts, path: Path, tol: float = 0.03, ang: float = 0.35) -> int:
    import numpy as np
    import trimesh
    meshes = []
    for _, _, solid in parts:
        v, f = solid.tessellate(tol, ang)
        meshes.append(trimesh.Trimesh(np.array([[c.x, c.y, c.z] for c in v]), np.array(f)))
    merged = trimesh.util.concatenate(meshes)
    merged.export(str(path))
    return len(merged.faces)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--demo-stl", action="store_true", help="also write the reduced demo core STL")
    ap.add_argument("--out", default=str(ROOT / "cad"))
    args = ap.parse_args()
    out = Path(args.out)
    (out / "glb").mkdir(parents=True, exist_ok=True)
    (out / "stl").mkdir(parents=True, exist_ok=True)

    p = CadParams()
    parts = build(p)
    vol_cq = sum(s.Volume() for _, _, s in parts)
    report = {
        "parameters_mm": {k: getattr(p, k) for k in p.__dataclass_fields__},
        "bodies": len(parts),
        "volume_mm3": {
            "analytic_closed_form": total_volume(p),
            "cadquery_opencascade": vol_cq,
            "solidcraft_v0_49_0": 1199396.7063105183,
        },
        "relative_difference": {
            "cadquery_vs_analytic": vol_cq / total_volume(p) - 1.0,
            "solidcraft_vs_analytic": 1199396.7063105183 / total_volume(p) - 1.0,
        },
        "core_volume_mm3_analytic": core_volume(p),
        "mass_kg_316L_at_7990": total_volume(p) * 1e-9 * 7990.0,
    }
    (out / "volume_check.json").write_text(json.dumps(report, indent=2))
    write_step(parts, out / "pche_hvac_5kw_cadquery.step")
    tris = write_glb(parts, out / "glb" / "pche_hvac_5kw.glb")
    report["glb_triangles"] = tris
    print(json.dumps(report, indent=2))

    if args.demo_stl:
        demo = CadParams(L=150, W=40, n_ch=10, n_side=7, e=22)
        dparts = build(demo)
        n = write_stl(dparts, out / "stl" / "pche_demo_core.stl")
        print(f"demo STL: {n} triangles, {len(dparts)} bodies")


if __name__ == "__main__":
    main()
