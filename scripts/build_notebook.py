"""Build and execute notebooks/sizing.ipynb (static outputs embedded so GitHub renders results).

The final interactive-explorer cell is added AFTER execution, so it stays un-run in the saved file
(widgets need a live kernel: open in Colab or Binder).
"""
from pathlib import Path

import nbformat as nbf
from nbclient import NotebookClient

ROOT = Path(__file__).resolve().parents[1]
NB = ROOT / "notebooks" / "sizing.ipynb"

md, code = nbf.v4.new_markdown_cell, nbf.v4.new_code_cell
cells = [
    md("""# PCHE sizing walk-through (HVAC water-to-water heat recovery, 5 kW)

This notebook is the single source of truth for the analytical design. It uses the `pche` package in `src/`
and reproduces every number quoted in the README. Run it top to bottom; the final cell is an interactive
explorer (needs a live kernel: Colab or Binder).

**Scope and honesty note.** Laminar, fully developed, constant-property water on both sides, straight
counter-flow channels. Nothing here is CFD-validated yet (see `cfd/`). The sensitivity section exists to show
how much the answer depends on the assumptions."""),
    code("""import sys, pathlib, subprocess
root = pathlib.Path('..').resolve()
if not (root / 'src' / 'pche').exists():          # e.g. Google Colab: fetch the repository first
    subprocess.run(['git', 'clone', '--depth', '1', 'https://github.com/REPLACE-USER/pche-hvac-heat-exchanger', '/content/pche'], check=True)
    root = pathlib.Path('/content/pche')
sys.path.insert(0, str(root / 'src'))
import math
import pandas as pd
import matplotlib.pyplot as plt
from pche import Duty, Fluid, Geometry, CadParams, rate, sensitivity, trade_study
from pche.sizing import Assumptions, channel_section, required_channel_metres, FRE_SEMICIRCLE
from pche.geometry import total_volume, core_volume
duty, fluid, geom = Duty(), Fluid(), Geometry()
print(duty); print(fluid); print(geom)"""),
    md(r"""## 1. Duty and flow rates

Energy balance on each stream, $\dot m = \dfrac{Q}{c_p\,\Delta T}$, with $Q = 5\,\text{kW}$, $c_p = 4180\,\text{J/kgK}$ and
$\Delta T = 20\,\text{K}$ on both sides:

$$\dot m_h = \dot m_c = \frac{5000}{4180 \times 20} = 0.0598\ \text{kg/s}$$

Both streams have the same capacity rate, $C_r = 1$ (balanced counter-flow), so the temperature difference between
the streams is constant along the core. The log-mean temperature difference is then simply that constant value."""),
    code("""r = rate(duty, fluid, geom)
print(f"m_dot hot/cold = {r.m_hot:.4f} / {r.m_cold:.4f} kg/s")
print(f"dT1 = {duty.T_hot_in-duty.T_cold_out:.1f} K, dT2 = {duty.T_hot_out-duty.T_cold_in:.1f} K, LMTD = {duty.lmtd():.2f} K")
print(f"required UA = Q/LMTD = {r.UA_required:.1f} W/K ; required NTU = {r.UA_required/(r.m_hot*fluid.cp):.2f} ; required eps = {20/30:.3f}")"""),
    md(r"""## 2. Channel geometry (semicircle of diameter $d$)

$$A = \frac{\pi d^2}{8},\qquad P = \frac{\pi d}{2} + d,\qquad D_h = \frac{4A}{P} = \frac{\pi d}{\pi + 2}$$

For $d = 1.5$ mm this gives $A = 0.884\ \text{mm}^2$ and $D_h = 0.917$ mm."""),
    code("""A, P, Dh = channel_section(geom.d_mm*1e-3)
print(f"A = {A*1e6:.4f} mm2, P = {P*1e3:.3f} mm, Dh = {Dh*1e3:.4f} mm")
print(f"channels per stream N = {geom.n_ch} x {geom.n_side} = {geom.n_total}")"""),
    md(r"""## 3. Flow regime

Velocity and Reynolds number, with the flow split equally over $N$ channels:

$$V = \frac{\dot m}{N\rho A} = 0.244\ \text{m/s},\qquad Re = \frac{\rho V D_h}{\mu} \approx 372 \ (\text{laminar})$$

The thermal entry length $L_{th} \approx 0.05\,Re\,Pr\,D_h \approx 67$ mm is about 11 % of the 600 mm channel, so a
fully developed Nusselt number is a conservative choice (the developing region transfers heat better)."""),
    code("""print(f"V = {r.V_hot:.4f} m/s,  Re = {r.Re_hot:.0f},  Pr = {fluid.Pr:.2f}")
print(f"thermal entry length = {r.thermal_entry_mm:.1f} mm = {100*r.thermal_entry_mm/geom.length_mm:.1f} % of L")"""),
    md(r"""## 4. Heat transfer coefficient and overall U

Laminar, fully developed flow gives a constant Nusselt number, so $h$ does not depend on velocity:

$$h = \frac{Nu\,k}{D_h} = \frac{3.0 \times 0.637}{0.917\times10^{-3}} \approx 2085\ \text{W/m}^2\text{K}$$

$Nu = 3.0$ is the constant-wall-temperature value for a semicircular duct (the constant-heat-flux value is 4.09).
The thermal circuit from hot fluid to cold fluid is two convection resistances in series with one conduction
resistance through the web between the grooves:

$$\frac{1}{U} = \frac{1}{h_h} + \frac{t_{web}}{k_w} + \frac{1}{h_c},\qquad t_{web} = \left(t_p - \frac d2\right) + 0.4\ \text{mm} = 0.85\ \text{mm}$$

with $k_w = 14.9$ W/mK for 316L. Effective heat transfer area per channel length is
$P_{eff} = \pi d/2 + 0.5\,d$ (the flat lid is counted at half weight to avoid double counting the shared wall)."""),
    code("""print(f"h = {r.h:.0f} W/m2K,  t_web = {r.t_web_mm:.2f} mm,  U = {r.U:.0f} W/m2K")
print(f"A_eff = {r.A_eff_m2:.4f} m2 ,  UA = {r.UA:.1f} W/K")
print(f"resistance split: convection {100*(2/r.h)/(1/r.U):.0f} %, wall {100*(r.t_web_mm*1e-3/14.9)/(1/r.U):.0f} %")"""),
    md(r"""## 5. Rating: effectiveness-NTU and the LMTD cross-check

$$NTU = \frac{UA}{C_{min}},\qquad \varepsilon = \frac{NTU}{1+NTU}\ (C_r = 1),\qquad Q = \varepsilon\,C_{min}\,(T_{h,in}-T_{c,in})$$

The LMTD method asks the opposite question (how much UA does the duty need?), so the two margins differ:
the duty saturates with NTU, so a 2.7 % UA margin is only a 0.9 % duty margin."""),
    code("""print(f"NTU = {r.NTU:.3f},  eps = {r.eps:.4f},  rated Q = {r.Q_rated_W/1e3:.3f} kW")
print(f"outlets at rated Q: hot {r.T_hot_out_rated:.2f} C, cold {r.T_cold_out_rated:.2f} C")
print(f"UA margin = {r.margin_UA_pct:+.1f} %,  duty margin = {r.margin_Q_pct:+.1f} %")"""),
    md(r"""## 6. Pressure drop (channels only)

Darcy friction factor for laminar flow in a semicircle, $f_D = 4\,(f\!\cdot\!Re)_{Fanning}/Re$ with $(f\!\cdot\!Re)=15.767$:

$$\Delta p = f_D\,\frac{L}{D_h}\,\frac{\rho V^2}{2} \approx 3.3\ \text{kPa per side}$$

Header, manifold, nozzle and entrance/exit losses are **not** included."""),
    code("""print(f"dp hot = {r.dp_hot_Pa/1e3:.2f} kPa, dp cold = {r.dp_cold_Pa/1e3:.2f} kPa")"""),
    md("""## 7. Sensitivity of the rated duty to the modelling assumptions"""),
    code("""sens = pd.DataFrame(sensitivity(duty, fluid, geom))
sens['Q_rated_kW'] = (sens.Q_rated_W/1e3).round(3)
sens[['case','Q_rated_kW','dQ_pct','margin_Q_pct']].round(1)"""),
    md("""**Reading the table.** The base case clears the duty by +0.9 %, which is inside the uncertainty of every
assumption below it. The flat-side area treatment (about 9 % swing) and the Nusselt number (about 6 to 9 %) dominate;
the conduction-path allowance and the wall conductivity barely matter. Fouling of 1e-4 m2K/W per side takes the
core 5 % *below* the duty.\n\n**Geometry finding (last row).** The sizing assumes 600 mm of counter-current channel, but in the CAD the cold plates
stop their channels 30 mm short at each end (solid margin plus manifold slot), so only 540 mm is active. The as-drawn core
is then about 2.7 % *short* of 5 kW. A revision with 660 mm plates restores the sized performance (section 9). The
remaining open questions are what the CFD plan in `cfd/` is meant to resolve."""),
    code("""for L_active in (540, 600, 660):
    q = rate(duty, fluid, Geometry(length_mm=L_active))
    print(f"active length {L_active} mm: Q = {q.Q_rated_W/1e3:.3f} kW, margin {q.margin_Q_pct:+.1f} %")
print("Revision B proposal: 660 mm plates (600 mm active cold channels, 30 mm end margins kept).")"""),
    md("""## 8. Trade study: diameter, channel count and length

For laminar flow $h \\propto 1/d$ and the wetted perimeter $\\propto d$, so the heat transfer per metre of channel is
almost independent of diameter: the required total channel length $N\\!\\times\\!L$ is set by the duty, not by $d$.
Diameter then mostly controls pressure drop. Smaller channels cost much more pressure drop for the same duty."""),
    code("""rows = pd.DataFrame(trade_study(duty, fluid, (1.0, 1.5, 2.0), (300, 450, 600, 750, 900)))
rows['dp_kPa'] = (rows.dp_Pa/1e3).round(2)
rows.pivot(index='L_mm', columns='d_mm', values=['N_per_stream','dp_kPa'])"""),
    code("""from IPython.display import Image
Image(filename=str(root / 'assets' / 'plots' / 'trade_study.png'))"""),
    md("""## 9. Fouling-robust revision

If the loop is not clean (fouling 1e-4 m2K/W per side), what has to change to recover a positive margin?"""),
    code("""fouled = Assumptions(R_foul_each=1e-4)
out = []
for n in range(14, 21):
    q = rate(duty, fluid, Geometry(n_side=n), fouled)
    out.append(dict(plates_per_side=n, stack_mm=round(2*n*geom.t_plate_mm,1), Q_kW=round(q.Q_rated_W/1e3,3), margin_pct=round(q.margin_Q_pct,1), dp_kPa=round(q.dp_hot_Pa/1e3,2)))
print(pd.DataFrame(out).to_string(index=False))
print()
for L in (600, 650, 700, 750):
    q = rate(duty, fluid, Geometry(length_mm=L), fouled)
    print(f"L = {L} mm: Q = {q.Q_rated_W/1e3:.3f} kW, margin {q.margin_Q_pct:+.1f} %, dp = {q.dp_hot_Pa/1e3:.2f} kPa")"""),
    md("""With fouling, 17 plates per stream (34 plates, 40.8 mm stack) restores a +1.4 % duty margin; lengthening the channels to about 700 mm only just reaches the duty (0.0 %) and costs pressure drop.
Adding plates lowers the pressure drop (more parallel channels); adding length raises it."""),
    md("""## 10. Cross-check against the CAD

The CAD parameter table feeds closed-form volume formulas (`pche.geometry`). SolidCraft's feature tree and an
independent CadQuery/OpenCascade script both reproduce the analytic volume (see `cad/volume_check.json`)."""),
    code("""import json
chk = json.load(open(root / 'cad' / 'volume_check.json'))
print(json.dumps(chk['volume_mm3'], indent=2))
print(json.dumps(chk['relative_difference'], indent=2))
p = CadParams()
print(f"total {total_volume(p):.1f} mm3, core {core_volume(p):.1f} mm3, mass (316L, 7990 kg/m3) = {total_volume(p)*1e-9*7990:.2f} kg")
print(f"specific duty = {duty.Q_W/1e3/(total_volume(p)*1e-9*7990):.2f} kW/kg ; core volume duty density = {duty.Q_W/1e3/((p.L*p.W*(p.H+2*p.tcap))*1e-6):.1f} kW/L")"""),
]

nb = nbf.v4.new_notebook()
nb.cells = cells
nb.metadata["kernelspec"] = {"display_name": "Python 3", "language": "python", "name": "python3"}
NB.parent.mkdir(exist_ok=True)
client = NotebookClient(nb, timeout=180, kernel_name="python3", resources={"metadata": {"path": str(NB.parent)}})
client.execute()

interactive = [
    md("## 11. Interactive explorer (run in Colab or Binder)\n\nMove the sliders to see rated duty, margin and pressure drop update."),
    code("""import ipywidgets as w
from IPython.display import display

def explore(d_mm=1.5, pitch_mm=2.0, L_mm=600, n_ch=20, n_side=14, Nu=3.0, foul_1e5=0.0):
    g = Geometry(d_mm=d_mm, pitch_mm=pitch_mm, t_plate_mm=round(0.8*d_mm, 3), length_mm=L_mm, n_ch=int(n_ch), n_side=int(n_side))
    a = Assumptions(Nu=Nu, R_foul_each=foul_1e5*1e-5)
    q = rate(duty, fluid, g, a)
    print(f"Re = {q.Re_hot:.0f}  h = {q.h:.0f} W/m2K  U = {q.U:.0f}  UA = {q.UA:.0f} W/K  NTU = {q.NTU:.2f}  eps = {q.eps:.3f}")
    print(f"Q_rated = {q.Q_rated_W/1e3:.2f} kW  margin = {q.margin_Q_pct:+.1f} %   dp = {q.dp_hot_Pa/1e3:.2f} kPa   stack = {2*g.n_side*g.t_plate_mm:.1f} mm")
    print("MEETS DUTY" if q.margin_Q_pct >= 0 else "SHORT OF DUTY")

w.interact(explore, d_mm=w.FloatSlider(min=0.8, max=2.5, step=0.1, value=1.5),
           pitch_mm=w.FloatSlider(min=1.2, max=3.5, step=0.1, value=2.0),
           L_mm=w.IntSlider(min=200, max=1000, step=25, value=600),
           n_ch=w.IntSlider(min=5, max=40, value=20), n_side=w.IntSlider(min=4, max=30, value=14),
           Nu=w.FloatSlider(min=2.5, max=4.5, step=0.1, value=3.0),
           foul_1e5=w.FloatSlider(min=0, max=20, step=1, value=0, description='foul 1e-5'));"""),
]
nb.cells += interactive
nbf.write(nb, NB)
print("notebook written:", NB)
