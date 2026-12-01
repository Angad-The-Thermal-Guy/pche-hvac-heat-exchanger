"""Analytical sizing and rating of a counter-flow printed-circuit heat exchanger (PCHE).

Scope
-----
Single-phase water on both sides, laminar, hydrodynamically and thermally
fully developed flow in semicircular channels, straight counter-flow core.
Everything is SI inside the functions; geometry is given in millimetres to
match the CAD parameter table.

The model is deliberately simple and every assumption is an explicit argument,
so it can be stressed in a sensitivity study (see ``sensitivity``) and later
compared against CFD (see ``cfd/``).

References (verify the constants against your own copy of the sources)
----------------------------------------------------------------------
- Shah, R.K. and London, A.L., Laminar Flow Forced Convection in Ducts, 1978
  (semicircular duct: f.Re and Nu).
- Incropera et al., Fundamentals of Heat and Mass Transfer (LMTD and
  effectiveness-NTU relations).
- Kays, W.M. and London, A.L., Compact Heat Exchangers.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, asdict, replace

# --- Laminar fully developed constants for a semicircular duct -------------
FRE_SEMICIRCLE = 15.767   # Fanning friction factor x Re
NU_T_SEMICIRCLE = 3.0     # constant wall temperature (conservative default)
NU_H1_SEMICIRCLE = 4.089  # constant axial heat flux

K_316L = 14.9             # W/m.K, 316L stainless steel near room temperature


@dataclass(frozen=True)
class Fluid:
    """Constant-property fluid (default: liquid water at about 45 C)."""

    rho: float = 990.0     # kg/m3
    mu: float = 5.96e-4    # Pa.s
    k: float = 0.637       # W/m.K
    cp: float = 4180.0     # J/kg.K

    @property
    def Pr(self) -> float:
        return self.cp * self.mu / self.k


@dataclass(frozen=True)
class Duty:
    """Thermal duty (hot stream cools, cold stream heats)."""

    Q_W: float = 5000.0
    T_hot_in: float = 60.0
    T_hot_out: float = 40.0
    T_cold_in: float = 30.0
    T_cold_out: float = 50.0

    def lmtd(self) -> float:
        """Log-mean temperature difference for counter-flow."""
        dT1 = self.T_hot_in - self.T_cold_out
        dT2 = self.T_hot_out - self.T_cold_in
        if dT1 <= 0 or dT2 <= 0:
            raise ValueError("temperature cross: counter-flow duty is infeasible")
        if math.isclose(dT1, dT2, rel_tol=1e-9):
            return dT1
        return (dT1 - dT2) / math.log(dT1 / dT2)


@dataclass(frozen=True)
class Geometry:
    """Channel and core geometry in millimetres."""

    d_mm: float = 1.5            # channel (semicircle) diameter
    pitch_mm: float = 2.0        # channel pitch within a plate
    t_plate_mm: float = 1.2      # plate thickness
    length_mm: float = 600.0     # channel length (heat transfer length)
    n_ch: int = 20               # channels per plate
    n_side: int = 14             # plates per stream

    @property
    def n_total(self) -> int:
        """Channels per stream."""
        return self.n_ch * self.n_side


def channel_section(d_m: float) -> tuple[float, float, float]:
    """Area, wetted perimeter and hydraulic diameter of a semicircle of diameter d."""
    area = math.pi * d_m**2 / 8.0
    perimeter = math.pi * d_m / 2.0 + d_m
    return area, perimeter, 4.0 * area / perimeter


def effectiveness_counterflow(ntu: float, cr: float) -> float:
    """Effectiveness of a counter-flow exchanger."""
    if math.isclose(cr, 1.0, rel_tol=1e-9):
        return ntu / (1.0 + ntu)
    e = math.exp(-ntu * (1.0 - cr))
    return (1.0 - e) / (1.0 - cr * e)


@dataclass(frozen=True)
class Assumptions:
    """Modelling choices that the sensitivity study varies."""

    Nu: float = NU_T_SEMICIRCLE
    flat_fraction: float = 0.5     # share of the flat (lid) side counted as heat transfer area
    wall_extra_mm: float = 0.4     # allowance added to (t_plate - d/2) for the conduction path
    k_wall: float = K_316L
    R_foul_each: float = 0.0       # m2.K/W per side, on the effective-area basis


@dataclass(frozen=True)
class Rating:
    m_hot: float
    m_cold: float
    LMTD: float
    A_channel_mm2: float
    Dh_mm: float
    V_hot: float
    Re_hot: float
    Re_cold: float
    h: float
    t_web_mm: float
    U: float
    A_eff_m2: float
    UA: float
    UA_required: float
    NTU: float
    eps: float
    Q_rated_W: float
    margin_UA_pct: float
    margin_Q_pct: float
    T_hot_out_rated: float
    T_cold_out_rated: float
    dp_hot_Pa: float
    dp_cold_Pa: float
    thermal_entry_mm: float

    def as_dict(self) -> dict:
        return asdict(self)


def rate(duty: Duty = Duty(), fluid: Fluid = Fluid(), geom: Geometry = Geometry(),
         assume: Assumptions = Assumptions()) -> Rating:
    """Rate a given geometry: effectiveness-NTU for duty, LMTD for the area margin."""
    d = geom.d_mm * 1e-3
    L = geom.length_mm * 1e-3
    A_ch, P_wet, Dh = channel_section(d)
    N = geom.n_total

    m_hot = duty.Q_W / (fluid.cp * (duty.T_hot_in - duty.T_hot_out))
    m_cold = duty.Q_W / (fluid.cp * (duty.T_cold_out - duty.T_cold_in))

    V_hot = m_hot / (N * fluid.rho * A_ch)
    V_cold = m_cold / (N * fluid.rho * A_ch)
    Re_hot = fluid.rho * V_hot * Dh / fluid.mu
    Re_cold = fluid.rho * V_cold * Dh / fluid.mu

    h = assume.Nu * fluid.k / Dh                       # same on both sides (laminar, fully developed)
    t_web = (geom.t_plate_mm - geom.d_mm / 2.0 + assume.wall_extra_mm) * 1e-3
    U = 1.0 / (2.0 / h + t_web / assume.k_wall + 2.0 * assume.R_foul_each)

    P_eff = math.pi * d / 2.0 + assume.flat_fraction * d
    A_eff = N * P_eff * L
    UA = U * A_eff

    C_hot, C_cold = m_hot * fluid.cp, m_cold * fluid.cp
    C_min, C_max = min(C_hot, C_cold), max(C_hot, C_cold)
    NTU = UA / C_min
    eps = effectiveness_counterflow(NTU, C_min / C_max)
    Q_rated = eps * C_min * (duty.T_hot_in - duty.T_cold_in)

    lmtd = duty.lmtd()
    UA_req = duty.Q_W / lmtd

    def dp(Re: float, V: float) -> float:
        f_darcy = 4.0 * FRE_SEMICIRCLE / Re
        return f_darcy * (L / Dh) * fluid.rho * V**2 / 2.0

    return Rating(
        m_hot=m_hot, m_cold=m_cold, LMTD=lmtd, A_channel_mm2=A_ch * 1e6, Dh_mm=Dh * 1e3,
        V_hot=V_hot, Re_hot=Re_hot, Re_cold=Re_cold, h=h, t_web_mm=t_web * 1e3, U=U,
        A_eff_m2=A_eff, UA=UA, UA_required=UA_req, NTU=NTU, eps=eps, Q_rated_W=Q_rated,
        margin_UA_pct=100.0 * (UA / UA_req - 1.0), margin_Q_pct=100.0 * (Q_rated / duty.Q_W - 1.0),
        T_hot_out_rated=duty.T_hot_in - Q_rated / C_hot,
        T_cold_out_rated=duty.T_cold_in + Q_rated / C_cold,
        dp_hot_Pa=dp(Re_hot, V_hot), dp_cold_Pa=dp(Re_cold, V_cold),
        thermal_entry_mm=0.05 * Re_hot * fluid.Pr * Dh * 1e3,
    )


def required_channel_metres(duty: Duty, fluid: Fluid, d_mm: float, t_plate_mm: float,
                            assume: Assumptions = Assumptions()) -> float:
    """Total channel length per stream (N x L, metres) the LMTD method requires.

    Because laminar fully developed h does not depend on velocity, the product
    N x L is fixed by the duty, d and the wall; N and L can then be traded freely.
    """
    d = d_mm * 1e-3
    Dh = channel_section(d)[2]
    h = assume.Nu * fluid.k / Dh
    t_web = (t_plate_mm - d_mm / 2.0 + assume.wall_extra_mm) * 1e-3
    U = 1.0 / (2.0 / h + t_web / assume.k_wall + 2.0 * assume.R_foul_each)
    A_req = duty.Q_W / (U * duty.lmtd())
    P_eff = math.pi * d / 2.0 + assume.flat_fraction * d
    return A_req / P_eff


def trade_study(duty: Duty, fluid: Fluid, diameters_mm=(1.0, 1.5, 2.0), lengths_mm=(200, 300, 400, 500, 600, 800, 1000),
                t_plate_over_d: float = 0.8, assume: Assumptions = Assumptions()) -> list[dict]:
    """For each diameter and length: required channels per stream and channel pressure drop."""
    rows = []
    for d_mm in diameters_mm:
        t_plate = t_plate_over_d * d_mm
        NL = required_channel_metres(duty, fluid, d_mm, t_plate, assume)
        d = d_mm * 1e-3
        A_ch, _, Dh = channel_section(d)
        m_hot = duty.Q_W / (fluid.cp * (duty.T_hot_in - duty.T_hot_out))
        for L_mm in lengths_mm:
            N = math.ceil(NL / (L_mm * 1e-3))
            V = m_hot / (N * fluid.rho * A_ch)
            Re = fluid.rho * V * Dh / fluid.mu
            dp = 4.0 * FRE_SEMICIRCLE / Re * (L_mm * 1e-3 / Dh) * fluid.rho * V**2 / 2.0
            rows.append(dict(d_mm=d_mm, t_plate_mm=t_plate, L_mm=L_mm, N_per_stream=N, V=V, Re=Re, dp_Pa=dp))
    return rows


def sensitivity(duty: Duty = Duty(), fluid: Fluid = Fluid(), geom: Geometry = Geometry()) -> list[dict]:
    """One-at-a-time assumption changes around the base case, on rated duty."""
    base_a = Assumptions()
    base = rate(duty, fluid, geom, base_a)
    cases = [
        ("Base case", base_a),
        ("Nu = 4.089 (constant heat flux)", replace(base_a, Nu=NU_H1_SEMICIRCLE)),
        ("Nu = 2.5 (pessimistic)", replace(base_a, Nu=2.5)),
        ("Flat side not counted (flat_fraction 0)", replace(base_a, flat_fraction=0.0)),
        ("Flat side fully counted (flat_fraction 1)", replace(base_a, flat_fraction=1.0)),
        ("Conduction path +0.4 mm", replace(base_a, wall_extra_mm=0.8)),
        ("Conduction path -0.4 mm", replace(base_a, wall_extra_mm=0.0)),
        ("k_wall = 16.3 W/m.K", replace(base_a, k_wall=16.3)),
        ("Fouling 1e-4 m2K/W per side", replace(base_a, R_foul_each=1e-4)),
        ("Fouling 5e-5 m2K/W per side", replace(base_a, R_foul_each=5e-5)),
    ]
    # Geometry check: the cold plates in the CAD stop their channels `e` = 30 mm short of each end
    # (solid margin plus manifold slot), so the counter-current length is 540 mm, not 600 mm.
    short = replace(geom, length_mm=geom.length_mm - 60.0)
    runs = [(label, geom, a) for label, a in cases]
    runs.append(("Active length 540 mm (cold channels as drawn in CAD)", short, base_a))
    out = []
    for label, g, a in runs:
        r = rate(duty, fluid, g, a)
        out.append(dict(case=label, Q_rated_W=r.Q_rated_W, dQ_pct=100.0 * (r.Q_rated_W / base.Q_rated_W - 1.0),
                        margin_Q_pct=r.margin_Q_pct, UA=r.UA, U=r.U, eps=r.eps))
    return out
