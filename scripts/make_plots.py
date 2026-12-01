"""Generate the analytical plots and design-intent drawings used in the README and docs.

All numbers come from src/pche (sizing and geometry), so the figures regenerate when parameters change.
"""
from __future__ import annotations

import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Wedge, FancyArrowPatch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from pche import Duty, Fluid, Geometry, CadParams, rate, sensitivity, trade_study  # noqa: E402
from pche.sizing import Assumptions, required_channel_metres  # noqa: E402

OUT = ROOT / "assets" / "plots"
OUT.mkdir(parents=True, exist_ok=True)
HOT, COLD, METAL = "#d6382f", "#2563c9", "#c9ced6"
HOT_L, COLD_L = "#f3a7a1", "#a6c4f2"
plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.grid": True, "grid.alpha": 0.25, "figure.dpi": 100})

duty, fluid, geom, cad = Duty(), Fluid(), Geometry(), CadParams()
base = rate(duty, fluid, geom)


def dim_arrow(ax, p0, p1, text, off=(0, 0), ha="center", va="bottom"):
    ax.add_patch(FancyArrowPatch(p0, p1, arrowstyle="<->", mutation_scale=9, lw=0.9, color="#222"))
    ax.text((p0[0] + p1[0]) / 2 + off[0], (p0[1] + p1[1]) / 2 + off[1], text, ha=ha, va=va, fontsize=9)


def cross_section() -> None:
    """Design-intent drawing of the channel array (generated from the CAD parameter table)."""
    fig, ax = plt.subplots(figsize=(10, 4.6))
    ax.set_aspect("equal")
    ax.grid(False)
    n_layers, n_ch = 6, 7
    tp, d, pitch = cad.tp, cad.d, cad.pitch
    width = n_ch * pitch
    for k in range(n_layers):
        z0 = k * tp
        hot = k % 2 == 0
        ax.add_patch(Rectangle((0, z0), width, tp, fc=METAL, ec="#555", lw=0.8))
        for j in range(n_ch):
            yc = pitch / 2 + j * pitch
            ax.add_patch(Wedge((yc, z0 + tp), d / 2, 180, 360, fc=HOT_L if hot else COLD_L,
                               ec=HOT if hot else COLD, lw=1.0))
    ax.text(width + 0.25, 0.5 * tp, "hot plate", color=HOT, va="center")
    ax.text(width + 0.25, 1.5 * tp, "cold plate", color=COLD, va="center")
    ax.set_xlim(-2.4, width + 3.0)
    ax.set_ylim(-1.3, n_layers * tp + 1.6)
    # dimensions on the top layer
    ztop = n_layers * tp
    dim_arrow(ax, (pitch / 2 - d / 2, ztop + 0.5), (pitch / 2 + d / 2, ztop + 0.5), f"d = {d} mm", off=(0, 0.12))
    dim_arrow(ax, (pitch / 2, ztop + 1.15), (pitch / 2 + pitch, ztop + 1.15), f"pitch = {pitch} mm", off=(0, 0.1))
    dim_arrow(ax, (-0.35, 0), (-0.35, tp), f"t = {tp} mm", off=(-0.3, 0), ha="right", va="center")
    ax.annotate(f"web under groove = t - d/2 = {tp - d / 2:.2f} mm", xy=(pitch / 2, tp - d / 2 - 0.0),
                xytext=(1.0, -0.95), fontsize=9, arrowprops=dict(arrowstyle="->", lw=0.8))
    ax.set_xlabel("Y across the plate (mm)")
    ax.set_ylabel("Z (mm)")
    ax.set_title("Channel cross-section: semicircular grooves, each closed by the flat underside of the next plate")
    fig.tight_layout()
    fig.savefig(OUT / "cross_section_schematic.png", dpi=200)
    plt.close(fig)


def plate_layouts() -> None:
    fig, axes = plt.subplots(2, 1, figsize=(12, 4.6), sharex=True)
    L, W, Wc, e, wh = cad.L, cad.W, cad.Wc, cad.e, cad.wh
    for ax, hot in zip(axes, (True, False)):
        ax.set_aspect("equal")
        ax.grid(False)
        ax.add_patch(Rectangle((-L / 2, -W / 2), L, W, fc=METAL, ec="#444"))
        x0, x1 = (-L / 2, L / 2) if hot else (-L / 2 + e, L / 2 - e)
        for j in range(cad.n_ch):
            y = -Wc / 2 + cad.pitch / 2 + j * cad.pitch
            ax.plot([x0, x1], [y, y], color=HOT if hot else COLD, lw=1.0)
        if not hot:
            for xa in (-L / 2 + e - wh, L / 2 - e):
                ax.add_patch(Rectangle((xa, -Wc / 2), wh, W / 2 + Wc / 2, fc=COLD_L, ec=COLD, lw=1.0))
        ax.set_ylim(-W / 2 - 6, W / 2 + 12)
        ax.set_title(("Hot plate: full-length channels, open at both X faces (headers on X faces)" if hot else
                      "Cold plate: channels stop 30 mm short; 8 mm manifold slots run out to the +Y face"),
                      fontsize=10, loc="left")
        ax.set_ylabel("Y (mm)")
    arrowkw = dict(arrowstyle="-|>", mutation_scale=14, lw=1.6)
    axes[0].add_patch(FancyArrowPatch((-L / 2 + 20, W / 2 + 6), (L / 2 - 20, W / 2 + 6), color=HOT, **arrowkw))
    axes[0].text(0, W / 2 + 8, "hot flow  60 to 40 C", color=HOT, ha="center", fontsize=9)
    axes[1].add_patch(FancyArrowPatch((L / 2 - 20, W / 2 + 6), (-L / 2 + 20, W / 2 + 6), color=COLD, **arrowkw))
    axes[1].text(0, W / 2 + 8, "cold flow  30 to 50 C (counter-current)", color=COLD, ha="center", fontsize=9)
    axes[1].set_xlabel("X along the core (mm)")
    fig.tight_layout()
    fig.savefig(OUT / "plate_layouts.png", dpi=200)
    plt.close(fig)


def trade_plot() -> None:
    lengths = [200, 250, 300, 400, 500, 600, 700, 800, 1000, 1200]
    fig, (a, b) = plt.subplots(1, 2, figsize=(11, 4.2))
    cols = {1.0: "#7a3db8", 1.5: "#1b9e77", 2.0: "#e08a00"}
    for d_mm, c in cols.items():
        rows = [r for r in trade_study(duty, fluid, (d_mm,), lengths)]
        a.plot([r["L_mm"] for r in rows], [r["N_per_stream"] for r in rows], "-o", ms=3, color=c, label=f"d = {d_mm} mm")
        b.plot([r["L_mm"] for r in rows], [r["dp_Pa"] / 1e3 for r in rows], "-o", ms=3, color=c, label=f"d = {d_mm} mm")
    # fouled requirement for the chosen diameter
    fa = Assumptions(R_foul_each=1e-4)
    NL = required_channel_metres(duty, fluid, 1.5, 1.2, fa)
    a.plot(lengths, [NL / (L * 1e-3) for L in lengths], "--", color=cols[1.5], label="d = 1.5 mm, fouling 1e-4 m2K/W per side")
    a.scatter([geom.length_mm], [geom.n_total], marker="*", s=220, color="k", zorder=5, label="chosen design (L=600, N=280)")
    b.scatter([geom.length_mm], [base.dp_hot_Pa / 1e3], marker="*", s=220, color="k", zorder=5)
    a.set_yscale("log"); a.set_xlabel("channel length L (mm)"); a.set_ylabel("channels per stream N (minimum for 5 kW)")
    b.set_yscale("log"); b.set_xlabel("channel length L (mm)"); b.set_ylabel("channel pressure drop per side (kPa)")
    a.set_title("Required N x L is fixed by the duty (laminar h)", fontsize=10)
    b.set_title("Longer, fewer channels trade pressure drop for compactness", fontsize=10)
    a.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(OUT / "trade_study.png", dpi=200)
    plt.close(fig)


def sensitivity_plot() -> None:
    rows = sensitivity(duty, fluid, geom)
    rows = sorted(rows, key=lambda r: r["Q_rated_W"])
    fig, ax = plt.subplots(figsize=(10, 4.6))
    y = range(len(rows))
    cols = [("#2f8f4e" if r["Q_rated_W"] >= duty.Q_W else "#c0392b") for r in rows]
    ax.barh(list(y), [r["Q_rated_W"] / 1e3 for r in rows], color=cols, height=0.65)
    ax.axvline(duty.Q_W / 1e3, color="k", lw=1.4, ls="--")
    ax.text(duty.Q_W / 1e3 + 0.01, -0.85, "duty 5.00 kW", fontsize=9, va="center")
    ax.set_yticks(list(y)); ax.set_yticklabels([r["case"] for r in rows], fontsize=9)
    for i, r in enumerate(rows):
        ax.text(r["Q_rated_W"] / 1e3 + 0.01, i, f'{r["Q_rated_W"] / 1e3:.2f} kW ({r["dQ_pct"]:+.1f}%)', va="center", fontsize=8)
    ax.set_xlim(4.2, 5.9); ax.set_ylim(-1.2, len(rows) - 0.4)
    ax.set_xlabel("rated duty of the 600 mm x 280-channel core (kW)")
    ax.set_title("Rated duty under changed assumptions (base-case margin is only +0.9 %)", loc="left")
    ax.grid(axis="y", visible=False)
    fig.tight_layout()
    fig.savefig(OUT / "sensitivity.png", dpi=200)
    plt.close(fig)


def temperature_profile() -> None:
    import numpy as np
    x = np.linspace(0, geom.length_mm, 200)
    C = base.m_hot * fluid.cp
    Th = duty.T_hot_in - base.Q_rated_W / C * x / geom.length_mm
    Tc = duty.T_cold_in + base.Q_rated_W / C * (1 - x / geom.length_mm)
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.plot(x, Th, color=HOT, lw=2, label="hot stream")
    ax.plot(x, Tc, color=COLD, lw=2, label="cold stream (flows right to left)")
    ax.fill_between(x, Tc, Th, color="#bbb", alpha=0.35)
    ax.text(geom.length_mm / 2, (Th[100] + Tc[100]) / 2, f"dT = {Th[0] - Tc[0]:.1f} K (constant, balanced counter-flow)",
            ha="center", va="center", fontsize=9)
    ax.set_xlabel("distance from hot inlet (mm)"); ax.set_ylabel("bulk temperature (C)")
    ax.set_title("Analytical bulk-temperature profile at rated duty")
    ax.legend(loc="center right", fontsize=9)
    fig.tight_layout()
    fig.savefig(OUT / "temperature_profile.png", dpi=200)
    plt.close(fig)


if __name__ == "__main__":
    for fn in (cross_section, plate_layouts, trade_plot, sensitivity_plot, temperature_profile):
        fn()
        print("ok", fn.__name__)
