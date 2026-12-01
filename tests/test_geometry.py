import math

import pytest

from pche.geometry import (CadParams, body_count, cold_cap_volume, cold_plate_volume, core_volume,
                           hot_cap_volume, hot_plate_volume, total_volume)

# Volumes measured by SolidCraft (headless, v0.49.0) on the finished feature tree.
SOLIDCRAFT_HOT_PLATE_MM3 = 32597.124794134448
SOLIDCRAFT_COLD_PLATE_MM3 = 33177.41  # from the stage check, hand value 33177.41
SOLIDCRAFT_CORE_MM3 = 1136843.519523976
SOLIDCRAFT_TOTAL_MM3 = 1199396.7063105183
SOLIDCRAFT_BODIES = 34


def test_plate_volumes_match_cad():
    p = CadParams()
    assert hot_plate_volume(p) == pytest.approx(SOLIDCRAFT_HOT_PLATE_MM3, rel=1e-8)
    assert cold_plate_volume(p) == pytest.approx(SOLIDCRAFT_COLD_PLATE_MM3, rel=1e-6)


def test_core_and_total_match_cad():
    p = CadParams()
    assert core_volume(p) == pytest.approx(SOLIDCRAFT_CORE_MM3, rel=1e-8)
    assert total_volume(p) == pytest.approx(SOLIDCRAFT_TOTAL_MM3, rel=1e-8)
    assert body_count(p) == SOLIDCRAFT_BODIES


def test_parameter_change_scaling():
    """The parameter test run in SolidCraft: n_side=10 gives a 24 mm stack; cover plate top at 27 mm."""
    p = CadParams(n_side=10, n_ch=16)
    assert p.H == pytest.approx(24.0)
    assert p.H + p.tcap == pytest.approx(27.0)
    # HotCapIn volume reported by SolidCraft for that parameter set
    assert hot_cap_volume(p) == pytest.approx(17247.856696635637, rel=1e-9)


def test_cold_cap_wider_than_nozzle():
    """Design-review fix: the first cold cap (14 mm) was narrower than the 21.3 mm nozzle."""
    p = CadParams()
    assert p.wp + 2 * p.tcap >= p.nz_od
    assert cold_cap_volume(p) > 0
