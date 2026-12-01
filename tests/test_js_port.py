"""Cross-check the JavaScript port (site/pche.js) against the Python model. Skipped when node is absent."""
import json
import math
import shutil
import subprocess
from dataclasses import replace
from pathlib import Path

import pytest

from pche import Assumptions, Duty, Fluid, Geometry, rate

ROOT = Path(__file__).resolve().parents[1]
CASES = [
    dict(geom=dict(), assume=dict()),
    dict(geom=dict(d_mm=2.0, t_plate_mm=1.6, length_mm=800, n_ch=12, n_side=10), assume=dict(Nu=3.5)),
    dict(geom=dict(n_side=17), assume=dict(R_foul=1e-4)),
    dict(geom=dict(length_mm=300), assume=dict(flat_fraction=1.0)),
]


@pytest.mark.skipif(shutil.which("node") is None, reason="node not installed")
def test_js_matches_python():
    js = f"""
    const P = require({json.dumps(str(ROOT / 'site' / 'pche.js'))});
    const cases = {json.dumps(CASES)};
    const D = P.defaults;
    console.log(JSON.stringify(cases.map(c => P.rate(D.duty, D.fluid, Object.assign({{}}, D.geom, c.geom), Object.assign({{}}, D.assume, c.assume)))));
    """
    out = json.loads(subprocess.run(["node", "-e", js], capture_output=True, text=True, check=True).stdout)
    for case, r_js in zip(CASES, out):
        g = Geometry(**{k: v for k, v in case["geom"].items()})
        a = case["assume"]
        r_py = rate(Duty(), Fluid(), g, Assumptions(Nu=a.get("Nu", 3.0), flat_fraction=a.get("flat_fraction", 0.5),
                                                    R_foul_each=a.get("R_foul", 0.0)))
        for k_js, v_py in (("Q", r_py.Q_rated_W), ("UA", r_py.UA), ("Re", r_py.Re_hot), ("h", r_py.h),
                           ("dp_hot", r_py.dp_hot_Pa), ("eps", r_py.eps), ("marginQ", r_py.margin_Q_pct)):
            assert math.isclose(r_js[k_js], v_py, rel_tol=1e-9, abs_tol=1e-9), (case, k_js)
