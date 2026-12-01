# Printed-circuit heat exchanger for HVAC heat recovery

Analytical sizing, parametric CAD and an independent verification of a 5 kW water-to-water printed-circuit heat exchanger (PCHE), with an honest design review and a pre-registered CFD plan.

[![ci](https://github.com/REPLACE-USER/pche-hvac-heat-exchanger/actions/workflows/ci.yml/badge.svg)](https://github.com/REPLACE-USER/pche-hvac-heat-exchanger/actions/workflows/ci.yml)
[![Open the sizing explorer](https://img.shields.io/badge/live-sizing%20explorer-2563c9)](https://REPLACE-USER.github.io/pche-hvac-heat-exchanger/site/)
[![Open in Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/REPLACE-USER/pche-hvac-heat-exchanger/blob/main/notebooks/sizing.ipynb)
[![license: MIT](https://img.shields.io/badge/license-MIT-lightgrey)](LICENSE)

![hero](assets/renders/01_iso_hero.png)

<p align="center"><img src="assets/renders/turntable.gif" width="640" alt="turntable animation of the heat exchanger core"></p>

> **Status.** Sized analytically and modelled in CAD; **not yet validated by CFD, FEA or test.** CFD is the next step and its predictions are written down in advance in [`cfd/targets.json`](cfd/targets.json). Built with AI assistance under my supervision; the [AI section](#how-ai-helped) is specific about what that means.

## At a glance

| | |
|---|---|
| Duty | 5 kW, water to water, counter-flow |
| Streams | hot 60 to 40 C, cold 30 to 50 C, 0.0598 kg/s each |
| Channels | semicircular, d = 1.5 mm, pitch 2.0 mm, 20 per plate, 14 plates per stream (280 channels per stream) |
| Core | 600 mm x 60 mm plates, 28 plates (33.6 mm stack), 316L, 34 bodies, 9.58 kg |
| Flow regime | laminar, Re = 372, thermal entry length 11 % of channel |
| Rated duty (analytical) | 5.04 kW, +0.9 % (UA margin +2.7 %) |
| Channel pressure drop | 3.3 kPa per side (headers not included) |
| Verification | CAD volume equal across closed form, CadQuery and SolidCraft to about 1e-15 |
| Biggest finding | the CAD as drawn is about 2.7 % short of the duty (see [design review](docs/design-review.md)) |

## Gallery

| | |
|---|---|
| ![cold side](assets/renders/02_iso_cold_side.png) <br> Cold-side view with the manifold slots and headers | ![exploded](assets/renders/07_exploded.png) <br> Exploded: alternating hot and cold plates, end plates, header caps |
| ![section](assets/renders/09_section_zoom.png) <br> Section through the channel array | ![header](assets/renders/06_header_closeup.png) <br> Hot header cap and DN15 nozzle |
| ![top](assets/renders/03_top.png) <br> Top view | ![end](assets/renders/05_end_view.png) <br> End view |

## How it was sized

The full derivation is in [`docs/01-sizing-method.md`](docs/01-sizing-method.md); the executable version is [`notebooks/sizing.ipynb`](notebooks/sizing.ipynb). In short:

1. **Energy balance.** $\dot m = Q/(c_p \Delta T) = 0.0598$ kg/s per side. Both capacity rates are equal, so $C_r = 1$ and the stream-to-stream difference is a constant 10 K: $\Delta T_{lm} = 10$ K and $UA_{req} = 500$ W/K.
2. **Channel hydraulics.** A semicircular groove has $D_h = \pi d/(\pi+2) = 0.917$ mm, giving $V = 0.244$ m/s and $Re = 372$, firmly laminar.
3. **Heat transfer.** Fully developed laminar flow has constant $Nu$, so $h = Nu\,k/D_h = 2085$ W/m²K with $Nu = 3.0$.
4. **Overall conductance.** $1/U = 2/h + t_{web}/k_w$ with a 0.85 mm conduction path in 316L gives $U = 984$ W/m²K; with half the flat lid counted as area, $UA = 513.5$ W/K.
5. **Rating.** $NTU = 2.054$, $\varepsilon = NTU/(1+NTU) = 0.673$, $Q = \varepsilon C_{min}(T_{h,in}-T_{c,in}) = 5.04$ kW.
6. **Pressure drop.** $\Delta p = f_D (L/D_h)\rho V^2/2$ with $f\!\cdot\!Re = 15.767$ gives 3.3 kPa per side.

The neat consequence of constant $Nu$: the duty fixes only the **total channel length** $N \times L \approx 164$ m per stream, so channel count and plate length trade freely, and diameter mostly decides pressure drop ($\propto d^{-4}$).

![trade study](assets/plots/trade_study.png)

<details>
<summary>Temperature profile and channel geometry</summary>

![temperature profile](assets/plots/temperature_profile.png)
![cross section](assets/plots/cross_section_schematic.png)
![plate layouts](assets/plots/plate_layouts.png)

</details>

## Design review: where this design is weak

I would rather show the weak points than have a reviewer find them. Details in [`docs/design-review.md`](docs/design-review.md).

![sensitivity](assets/plots/sensitivity.png)

* The +0.9 % margin is inside the uncertainty of the assumptions; the Nusselt number and the flat-lid area share each move the duty by 7 to 9 %.
* **The CAD cold channels are 540 mm, but the sizing assumes 600 mm**, so the as-drawn core is about 2.7 % short. Revision B (660 mm plates) fixes it and is the first change planned.
* Fouling of 1e-4 m²K/W per side takes the core 5 % below the duty; 17 plates per stream instead of 14 recovers it.
* The 0.45 mm web and 0.6 mm manifold slots are thin for manufacture and the slot pressure drop is unanalysed.
* At 5 kW, a brazed plate exchanger is the cheaper practical choice; PCHEs pay off at high pressure, temperature or with CO2. This is a PCHE design exercise, not a product recommendation.

## CAD and verification

The model is built from one 15-parameter table by three independent routes, and all three agree on total solid volume (1,199,396.7063 mm³) to about 1e-15 relative: SolidCraft (feature tree), CadQuery/OpenCascade ([`cad/build_cadquery.py`](cad/build_cadquery.py)) and closed-form formulas ([`src/pche/geometry.py`](src/pche/geometry.py)). A first build failed this check by 70 mm³, which exposed a nozzle-versus-cap interference that was fixed. Details in [`docs/02-cad-workflow.md`](docs/02-cad-workflow.md).

* STEP: [`cad/pche_hvac_5kw_cadquery.step`](cad/pche_hvac_5kw_cadquery.step) (opens in SolidWorks, Fusion, SpaceClaim)
* 3D in the browser: [`cad/stl/pche_demo_core.stl`](cad/stl/pche_demo_core.stl) (reduced core, rendered by GitHub) and the full model in the [live explorer](https://REPLACE-USER.github.io/pche-hvac-heat-exchanger/site/)

## Try it

| | |
|---|---|
| **Sizing explorer** (browser, no install): sliders for geometry and assumptions, instant duty margin and pressure drop | [`site/`](site/index.html) |
| **Notebook**: derivation with outputs, trade study, fouling revision, interactive widgets | [`notebooks/sizing.ipynb`](notebooks/sizing.ipynb) |
| **Library**: `from pche import rate, sensitivity, trade_study` | [`src/pche/`](src/pche) |

```bash
git clone https://github.com/REPLACE-USER/pche-hvac-heat-exchanger
cd pche-hvac-heat-exchanger
pip install numpy matplotlib pytest
python -m pytest -q                       # sizing, geometry, JS-port parity
python scripts/make_plots.py              # regenerate figures
python scripts/make_targets.py            # regenerate cfd/targets.json
pip install cadquery trimesh pyvista imageio
python cad/build_cadquery.py              # regenerate STEP, GLB, volume check
python scripts/render_views.py            # regenerate renders (needs a display or xvfb)
```

The browser calculator is a JavaScript port of the Python model; a test (`tests/test_js_port.py`) checks the two agree to 1e-9.

## How AI helped

I built this with Claude (Anthropic) driving the CAD tool and writing code, while I set the scope, chose between options, reviewed the results and decided what to publish. I am stating that plainly because how engineers work with AI is part of the skill set.

* **What the AI did:** scripted the parametric CAD, wrote the sizing library, tests, plots and renders, and surfaced weaknesses in its own output.
* **What I did:** defined the problem and scope, reviewed the model in SolidWorks, and decided what stays in. [Fill in what you checked yourself.]
* **How the output was kept honest:** independent CAD rebuild and exact volume checks, hand-calculable predictions fixed before any CFD, a logged record of every failure and fix, and a design review that found a real inconsistency.

Details: [`docs/04-ai-workflow.md`](docs/04-ai-workflow.md) and [`ai-log/`](ai-log/README.md).

## Roadmap

- [ ] Revision B: 660 mm plates, re-run checks
- [ ] Conjugate CFD of a hot/cold plate pair in ANSYS Fluent against [`cfd/targets.json`](cfd/targets.json)
- [ ] Feed CFD-derived Nu and area share back into the sizing model
- [ ] Native SolidWorks rebuild with a design table
- [ ] Manifold and header pressure drop
- [ ] Mechanical check (pressure, thermal stress, bonding allowance)
- [ ] CO2 heat-pump case, where a PCHE is the realistic product

## Repository layout

```
.
├── src/pche/            sizing.py (rating, trade study, sensitivity), geometry.py (closed-form volumes)
├── tests/               unit tests, CAD volume checks, JS-port parity
├── notebooks/sizing.ipynb
├── cad/                 CadQuery build, STEP, GLB, STL, volume check, parameter table
├── scripts/             plots, renders, notebook and targets builders
├── assets/              renders and plots used in this README
├── cfd/                 validation plan and pre-registered predictions
├── docs/                method, CAD workflow, design review, AI workflow, interview notes
├── ai-log/              failures and fixes
└── site/                browser sizing explorer (GitHub Pages)
```

## Limitations

First-pass model: laminar, fully developed, constant-property water, straight channels. It ignores maldistribution, axial conduction, header losses and mechanical design. Treat the numbers as a sizing estimate until the CFD comparison is done. The constants for the semicircular duct come from Shah and London and are flagged for verification against the book.

## References

Shah and London, *Laminar Flow Forced Convection in Ducts* (1978); Kays and London, *Compact Heat Exchangers*; Incropera et al., *Fundamentals of Heat and Mass Transfer*.

## License

MIT, see [LICENSE](LICENSE).
