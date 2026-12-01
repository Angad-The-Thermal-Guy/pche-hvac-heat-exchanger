import math

import pytest

from pche.sizing import (Assumptions, Duty, Fluid, Geometry, NU_H1_SEMICIRCLE, channel_section,
                         effectiveness_counterflow, rate, required_channel_metres, sensitivity)


def test_balanced_counterflow_duty_basics():
    duty = Duty()
    assert duty.lmtd() == pytest.approx(10.0)
    r = rate()
    assert r.m_hot == pytest.approx(5000 / (4180 * 20))          # 0.0598 kg/s
    assert r.m_hot == pytest.approx(r.m_cold)


def test_semicircle_section():
    area, perimeter, dh = channel_section(1.5e-3)
    assert area * 1e6 == pytest.approx(0.8836, abs=1e-3)           # pi d^2 / 8
    assert dh * 1e3 == pytest.approx(0.917, abs=1e-3)              # pi d / (pi + 2)


def test_design_point_matches_hand_calculation():
    r = rate()
    assert r.Re_hot == pytest.approx(372, abs=1)
    assert r.h == pytest.approx(2085, abs=2)
    assert r.U == pytest.approx(984, abs=2)
    assert r.UA == pytest.approx(513, abs=2)
    assert r.NTU == pytest.approx(2.05, abs=0.01)
    assert r.eps == pytest.approx(0.673, abs=0.001)
    assert r.Q_rated_W == pytest.approx(5040, abs=10)
    assert r.dp_hot_Pa == pytest.approx(3280, abs=30)
    assert r.thermal_entry_mm == pytest.approx(67, abs=1)


def test_margins_are_positive_and_ordered():
    r = rate()
    assert r.margin_UA_pct > r.margin_Q_pct > 0                    # Q saturates with NTU


def test_effectiveness_limits():
    assert effectiveness_counterflow(0.0, 0.5) == pytest.approx(0.0)
    assert effectiveness_counterflow(50.0, 0.5) == pytest.approx(1.0, abs=1e-6)
    assert effectiveness_counterflow(2.0, 1.0) == pytest.approx(2.0 / 3.0)
    # continuity at Cr -> 1
    assert effectiveness_counterflow(2.0, 0.999999) == pytest.approx(2.0 / 3.0, abs=1e-5)


def test_lmtd_and_ntu_methods_agree_when_sized_exactly():
    """If UA equals the LMTD requirement exactly, the rated duty equals the target duty."""
    duty, fluid = Duty(), Fluid()
    r0 = rate(duty, fluid, Geometry())
    L_exact = Geometry().length_mm * r0.UA_required / r0.UA
    r1 = rate(duty, fluid, Geometry(length_mm=L_exact))
    assert r1.Q_rated_W == pytest.approx(duty.Q_W, rel=1e-9)


def test_required_channel_metres_matches_rating():
    duty, fluid = Duty(), Fluid()
    NL = required_channel_metres(duty, fluid, 1.5, 1.2)
    g = Geometry()
    r = rate(duty, fluid, g)
    assert NL == pytest.approx(g.n_total * g.length_mm * 1e-3 * r.UA_required / r.UA, rel=1e-9)


def test_temperature_cross_is_rejected():
    with pytest.raises(ValueError):
        Duty(T_hot_in=60, T_hot_out=50, T_cold_in=30, T_cold_out=61).lmtd()


def test_sensitivity_directions():
    rows = {r["case"]: r for r in sensitivity()}
    assert rows["Base case"]["dQ_pct"] == pytest.approx(0.0)
    assert rows["Nu = 4.089 (constant heat flux)"]["dQ_pct"] > 0
    assert rows["Fouling 1e-4 m2K/W per side"]["dQ_pct"] < 0
    # documented finding: heavy fouling consumes the margin
    assert rows["Fouling 1e-4 m2K/W per side"]["margin_Q_pct"] < 0
    assert NU_H1_SEMICIRCLE > 3.0


def test_cad_active_length_finding():
    """The CAD cold channels are 540 mm long: the as-drawn core falls short of 5 kW (design-review finding)."""
    rows = {r["case"]: r for r in sensitivity()}
    row = rows["Active length 540 mm (cold channels as drawn in CAD)"]
    assert row["margin_Q_pct"] < 0
    assert row["Q_rated_W"] == pytest.approx(rate(geom=Geometry(length_mm=540)).Q_rated_W, rel=1e-12)
