"""Render the multi-angle gallery, exploded view, section views and a turntable GIF.

Geometry comes from cad/build_cadquery.py (same parameter table as the SolidCraft model).
Run under a virtual display:   xvfb-run -a python scripts/render_views.py
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np
import pyvista as pv
import trimesh

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "cad"))
from build_cadquery import GROUP_COLOURS, build  # noqa: E402
from pche.geometry import CadParams  # noqa: E402

OUT = ROOT / "assets" / "renders"
OUT.mkdir(parents=True, exist_ok=True)
P = CadParams()
CENTRE = (0.0, 20.0, P.H / 2)             # visual centre (cold nozzles stick out to +Y)


def to_mesh(solid, offset=(0, 0, 0), tol=0.03, ang=0.35) -> pv.PolyData:
    v, f = solid.tessellate(tol, ang)
    tm = trimesh.Trimesh(np.array([[c.x, c.y, c.z] for c in v]) + np.array(offset), np.array(f), process=True)
    return pv.wrap(tm)


def hexcol(g):
    return tuple(GROUP_COLOURS[g][:3])


def new_plotter(size=(1600, 900)):
    pl = pv.Plotter(off_screen=True, window_size=list(size))
    pl.set_background("white", top="#e4eaf2")
    try:
        pl.enable_anti_aliasing("ssaa")
    except Exception:
        pass
    return pl


def add_parts(pl, parts, offsets=None, clip=None, opacity=None):
    for name, group, solid in parts:
        off = (offsets or {}).get(name, (0, 0, 0))
        m = to_mesh(solid, off)
        if clip is not None:
            try:
                m = m.clip_closed_surface(normal=clip[0], origin=clip[1])
            except Exception:
                continue
            if m.n_points == 0:
                continue
        col = hexcol(group)
        if clip is not None:
            # cut faces keep the body colour; interior walls are darkened so voids read as voids
            ctr = m.cell_centers().points
            on_cut = np.abs(ctr @ np.array(clip[0], float) - float(np.dot(clip[0], clip[1]))) < 1e-3
            cut, rest = m.extract_cells(np.where(on_cut)[0]), m.extract_cells(np.where(~on_cut)[0])
            if cut.n_cells:
                pl.add_mesh(cut, color=col, smooth_shading=False, lighting=False)
            if rest.n_cells:
                pl.add_mesh(rest, color=tuple(0.38 * c for c in col), smooth_shading=True)
            continue
        pl.add_mesh(m, color=col, smooth_shading=True, split_sharp_edges=True,
                    specular=0.4, specular_power=20, opacity=opacity if opacity else 1.0)


def cam(eye, focal, up=(0, 0, 1), angle=30.0, parallel=None):
    c = pv.Camera()
    c.position, c.focal_point, c.up = eye, focal, up
    c.view_angle = angle
    if parallel:
        c.parallel_projection = True
        c.parallel_scale = parallel
    return c


def snap(pl, camera, name, crop=False, margin=70):
    pl.camera = camera
    pl.render()
    pl.screenshot(str(OUT / name))
    if crop:
        from PIL import Image
        im = Image.open(OUT / name).convert("RGB")
        a = np.asarray(im).astype(int)
        bg = np.median(a, axis=1, keepdims=True)           # vertical gradient: constant along each row
        mask = np.abs(a - bg).sum(axis=2) > 30
        ys, xs = np.where(mask)
        h, w = mask.shape
        box = (max(xs.min() - margin, 0), max(ys.min() - margin, 0), min(xs.max() + margin, w), min(ys.max() + margin, h))
        im.crop(box).save(OUT / name)
    print("wrote", name)


def main() -> None:
    parts = build(P)

    # 1. hero isometric
    pl = new_plotter((2800, 1330))
    add_parts(pl, parts)
    snap(pl, cam((-520, -760, 430), (0, 12, 14), angle=28), "01_iso_hero.png", crop=True)
    # 2. opposite iso (shows the cold headers and their nozzles)
    snap(pl, cam((470, 770, 420), (0, 18, 14), angle=28), "02_iso_cold_side.png", crop=True)
    pl.close()

    # 3-5. orthographic top / front / end views
    for name, eye, up, scale in [
        ("03_top.png", (0, 20, 800), (0, 1, 0), 120),
        ("04_front.png", (0, -800, 17), (0, 0, 1), 120),
    ]:
        pl = new_plotter((1600, 520))
        add_parts(pl, parts)
        snap(pl, cam(eye, (0, 20, 17), up, parallel=scale), name)
        pl.close()
    pl = new_plotter((1000, 800))
    add_parts(pl, parts)
    snap(pl, cam((900, 20, 17), (0, 20, 17), parallel=62), "05_end_view.png")
    pl.close()

    # 6. header close-up (hot inlet cap + cold header)
    pl = new_plotter()
    add_parts(pl, parts)
    snap(pl, cam((-470, -90, 95), (-285, 8, 17), angle=34), "06_header_closeup.png")
    pl.close()

    # 7. exploded: plates spread in Z, caps pulled out
    off = {}
    for i in range(P.n_side):
        # parts are already placed at 2*tp*i by build(); the offset below only adds the explode gap
        off[f"HotPlate_{i+1:02d}"] = (0, 0, 5.0 * i)
        off[f"ColdPlate_{i+1:02d}"] = (0, 0, 5.0 * i + 2.5)
    off["BasePlate"] = (0, 0, -8)
    off["CoverPlate"] = (0, 0, 5.0 * (P.n_side - 1) + 2.5 + 6)
    off["HotCapIn"] = (-45, 0, 0)
    off["HotCapOut"] = (45, 0, 0)
    off["ColdCapIn"] = (0, 45, 0)
    off["ColdCapOut"] = (0, 45, 0)
    pl = new_plotter((2400, 1350))
    add_parts(pl, parts, offsets=off)
    snap(pl, cam((-640, -600, 420), (0, 25, 42), angle=30), "07_exploded.png", crop=True)
    pl.close()

    # 8. cut-away at mid-length: channel array in section (looking along -X)
    pl = new_plotter((1600, 700))
    add_parts(pl, parts, clip=((-1, 0, 0), (0, 0, 0)))
    snap(pl, cam((400, 0, 17), (0, 0, 17), parallel=24), "08_section_channels.png")
    pl.close()
    # 9. zoom: a few channels, hot plate (red) grooves closed by the cold plate (blue) above
    pl = new_plotter((1600, 900))
    add_parts(pl, parts, clip=((-1, 0, 0), (0, 0, 0)))
    snap(pl, cam((400, -12, 3.2), (0, -12, 3.2), parallel=5.2), "09_section_zoom.png")
    pl.close()

    # 10. turntable GIF
    import imageio.v2 as imageio
    frames = []
    n = 48
    pl = new_plotter((960, 540))
    add_parts(pl, parts)
    for k in range(n):
        az = 2 * math.pi * k / n - 2.2
        r, el = 760.0, math.radians(26)
        eye = (CENTRE[0] + r * math.cos(az) * math.cos(el), CENTRE[1] + r * math.sin(az) * math.cos(el),
               CENTRE[2] + r * math.sin(el))
        pl.camera = cam(eye, (0, 20, 14), angle=32)
        pl.render()
        frames.append(pl.screenshot(return_img=True))
    pl.close()
    imageio.mimsave(str(OUT / "turntable.gif"), frames, duration=0.09, loop=0)
    print("wrote turntable.gif", len(frames))


if __name__ == "__main__":
    main()
