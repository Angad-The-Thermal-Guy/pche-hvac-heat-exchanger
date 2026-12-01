"""Write cfd/targets.json: analytical predictions registered BEFORE any CFD run."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from dataclasses import asdict  # noqa: E402
from pche import Duty, Fluid, Geometry, rate, sensitivity  # noqa: E402
from pche.sizing import FRE_SEMICIRCLE, NU_H1_SEMICIRCLE, NU_T_SEMICIRCLE  # noqa: E402

duty, fluid, geom = Duty(), Fluid(), Geometry()
r = rate(duty, fluid, geom)
sens = sensitivity(duty, fluid, geom)
band = [s["Q_rated_W"] for s in sens if not s["case"].startswith("Fouling")]

targets = {
    "status": "ANALYTICAL PREDICTIONS ONLY - registered before any CFD run; not validated",
    "operating_point": asdict(duty),
    "fluid_constant_properties_45C": asdict(fluid),
    "geometry_mm": asdict(geom),
    "predictions": {
        "mass_flow_per_side_kg_s": r.m_hot,
        "channel_velocity_m_s": r.V_hot,
        "Reynolds": r.Re_hot,
        "hydraulic_diameter_mm": r.Dh_mm,
        "fanning_f_Re_fully_developed": FRE_SEMICIRCLE,
        "Nu_fully_developed_wall_T": NU_T_SEMICIRCLE,
        "Nu_fully_developed_heat_flux": NU_H1_SEMICIRCLE,
        "h_W_m2K": r.h,
        "U_W_m2K": r.U,
        "UA_W_K": r.UA,
        "NTU": r.NTU,
        "effectiveness": r.eps,
        "Q_rated_W": r.Q_rated_W,
        "T_hot_out_C": r.T_hot_out_rated,
        "T_cold_out_C": r.T_cold_out_rated,
        "channel_pressure_drop_kPa_each_side": r.dp_hot_Pa / 1e3,
        "thermal_entry_length_mm": r.thermal_entry_mm,
    },
    "prediction_band": {
        "Q_rated_W_min_excluding_fouling": min(band),
        "Q_rated_W_max_excluding_fouling": max(band),
        "note": "band spans the Nu, flat-side-area and wall-path sensitivity cases; see docs/design-review.md",
    },
    "what_to_compare_in_cfd": [
        "channel-mean Nu and f.Re versus fully developed values (CFD should show a developing-flow benefit near the inlet)",
        "bulk outlet temperatures and rated duty versus the prediction and the sensitivity band",
        "channel pressure drop (exclude header and manifold losses, which this model does not include)",
        "equivalent Nu or effective flat-side area that closes the energy balance",
    ],
}
(ROOT / "cfd" / "targets.json").write_text(json.dumps(targets, indent=2))
print(json.dumps(targets["predictions"], indent=2))
