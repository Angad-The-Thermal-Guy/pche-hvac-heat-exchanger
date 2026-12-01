# CAD workflow

## Layout

The core is a stack of 28 plates (14 hot, 14 cold, alternating), a base plate and a cover plate, with a hot header cap at each X end and a cold header cap on the +Y face near each X end: 28 + 2 + 4 = 34 bodies.

| Plate | Channels | Ends |
|---|---|---|
| Hot | 20 semicircular grooves, full 600 mm length | open at both X faces into the hot header caps |
| Cold | 20 grooves, 540 mm long, starting 30 mm from each end | 8 mm wide, 0.6 mm deep manifold slots connect the groove ends to the +Y face, where the cold header caps sit |

Each groove is closed by the flat underside of the next plate, which is how a diffusion-bonded PCHE stack is closed.

![plates](../assets/plots/plate_layouts.png)
![cross section](../assets/plots/cross_section_schematic.png)

## One parameter table, three consumers

A single table of 15 dimensions (see [`cad/README.md`](../cad/README.md)) feeds:

1. **SolidCraft** (the parametric CAD tool used to build the model): named parameters, solid primitives, rectangular patterns and a timeline, run headless through scripted commands. The model was saved as native and STEP.
2. **CadQuery / OpenCascade**: [`cad/build_cadquery.py`](../cad/build_cadquery.py), an independent rebuild from the same table. It writes the STEP, the GLB for the web viewer and a reduced demo STL.
3. **Closed-form volumes**: [`src/pche/geometry.py`](../src/pche/geometry.py), e.g. a hot plate is $L\,W\,t_p - n_{ch}\,\frac{\pi d^2}{8}\,L$.

## Verification

Total solid volume of all 34 bodies, in mm3:

| Source | Volume |
|---|---|
| Closed form | 1,199,396.7063 |
| CadQuery / OpenCascade | 1,199,396.7063 (relative difference 2e-15) |
| SolidCraft v0.49.0 | 1,199,396.7063 (relative difference 6e-16) |

Per-body checks (hot plate 32,597.1248 mm3, core 1,136,843.5195 mm3) are asserted in `tests/test_geometry.py`. A CI run reproduces them from the closed forms.

Agreement of three independent constructions shows the model is built the way the parameter table says. It does **not** show that the design is right; that is the job of the analysis in [`01-sizing-method.md`](01-sizing-method.md) and the [design review](design-review.md).

Mass of the solid stack in 316L ($\rho = 7990\ \text{kg/m}^3$): 9.58 kg, which is about 0.52 kW per kg at 5 kW.

## Views

| | |
|---|---|
| ![iso](../assets/renders/01_iso_hero.png) | ![exploded](../assets/renders/07_exploded.png) |
| ![section](../assets/renders/09_section_zoom.png) | ![header](../assets/renders/06_header_closeup.png) |

Renders are produced by [`scripts/render_views.py`](../scripts/render_views.py) from the CadQuery meshes (PyVista, offscreen).

## Revision B

The design review finds the cold channels shorter than the sizing length ([F1](design-review.md)). Revision B sets `L = 660` and regenerates everything from the same script.
