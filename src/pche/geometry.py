"""Closed-form body volumes of the PCHE CAD model.

These formulas are an independent check on the CAD: the same parameter table
is fed to SolidCraft (feature tree) and to CadQuery (script), and both must
reproduce the analytic volume.
"""
from __future__ import annotations

import math
from dataclasses import dataclass


@dataclass(frozen=True)
class CadParams:
    """CAD parameter table (millimetres). Names match the SolidCraft parameters."""

    d: float = 1.5          # channel diameter
    pitch: float = 2.0      # channel pitch
    tp: float = 1.2         # plate thickness
    L: float = 600.0        # core length (X)
    W: float = 60.0         # plate width (Y)
    n_ch: int = 20          # channels per plate
    n_side: int = 14        # plates per stream
    e: float = 30.0         # cold-plate end margin
    wh: float = 8.0         # cold manifold slot width (X)
    hp: float = 0.6         # cold manifold slot depth
    tcap: float = 3.0       # cap / base / cover wall
    hd: float = 15.0        # header plenum depth
    nz_od: float = 21.3     # nozzle OD (DN15)
    nz_id: float = 16.1     # nozzle ID
    nz_len: float = 25.0    # nozzle length

    @property
    def Wc(self) -> float:
        return self.n_ch * self.pitch

    @property
    def H(self) -> float:
        return 2 * self.n_side * self.tp

    @property
    def capL(self) -> float:
        return self.hd + self.tcap

    @property
    def wp(self) -> float:
        """Cold header plenum width (X)."""
        return self.nz_id + 2.0


def groove_area(p: CadParams) -> float:
    """Half-disc cross-section of one channel (circle centred on the plate face)."""
    return math.pi * p.d**2 / 8.0


def hot_plate_volume(p: CadParams) -> float:
    return p.L * p.W * p.tp - p.n_ch * groove_area(p) * p.L


def cold_plate_volume(p: CadParams) -> float:
    pockets = 2.0 * p.wh * (p.Wc / 2.0 + p.W / 2.0) * p.hp
    grooves = p.n_ch * groove_area(p) * (p.L - 2.0 * p.e)
    return p.L * p.W * p.tp - pockets - grooves


def _nozzle_net(p: CadParams) -> float:
    boss = math.pi * (p.nz_od / 2.0) ** 2 * p.nz_len
    bore = math.pi * (p.nz_id / 2.0) ** 2 * (p.nz_len + p.tcap)
    return boss - bore


def hot_cap_volume(p: CadParams) -> float:
    outer = p.capL * (p.W + 2 * p.tcap) * (p.H + 2 * p.tcap)
    plenum = p.hd * p.W * p.H
    return outer - plenum + _nozzle_net(p)


def cold_cap_volume(p: CadParams) -> float:
    outer = (p.wp + 2 * p.tcap) * p.capL * (p.H + 2 * p.tcap)
    plenum = p.wp * p.hd * p.H
    return outer - plenum + _nozzle_net(p)


def end_plate_volume(p: CadParams) -> float:
    """Base plate or cover plate."""
    return p.L * p.W * p.tcap


def total_volume(p: CadParams) -> float:
    return (p.n_side * (hot_plate_volume(p) + cold_plate_volume(p))
            + 2 * end_plate_volume(p) + 2 * hot_cap_volume(p) + 2 * cold_cap_volume(p))


def core_volume(p: CadParams) -> float:
    """Plates plus base and cover only (no headers)."""
    return p.n_side * (hot_plate_volume(p) + cold_plate_volume(p)) + 2 * end_plate_volume(p)


def body_count(p: CadParams) -> int:
    return 2 * p.n_side + 2 + 4
