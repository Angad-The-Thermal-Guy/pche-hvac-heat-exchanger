# CFD validation plan (not yet run)

**Status: planned. No CFD result exists in this repository yet.** This folder holds the plan and the analytical predictions that the simulation will be compared against. Writing the predictions first, in [`targets.json`](targets.json), means the comparison cannot be tuned after the fact.

## Objective

Replace the three modelling assumptions that dominate the sizing uncertainty (Nusselt number, share of the flat lid that transfers heat, conduction path through the web) with a conjugate heat transfer result, and check the laminar pressure-drop constant.

## Model

A single repeating unit rather than the full core: one hot plate and one cold plate, with symmetry planes through the plate mid-thickness and between channels, so that a few channels represent the whole stack.

| Item | Plan |
|---|---|
| Solver | ANSYS Fluent, pressure-based, steady, laminar, conjugate heat transfer |
| Domain | hot channel, cold channel, shared and surrounding 316L plate, counter-current |
| Fluid | water; first with constant properties (to compare directly with the hand calculation), then temperature-dependent |
| Boundary conditions | mass flow inlets set from `targets.json`, 60 C hot inlet and 30 C cold inlet, symmetry on the lateral faces and plate mid-planes |
| Mesh | structured or swept hexahedral, at least 3 refinement levels, boundary layer resolved across the 0.92 mm hydraulic diameter |
| Convergence | residuals below 1e-6 for energy, plus stable outlet temperatures and net energy imbalance below 0.5 % |

## What will be compared

| Quantity | Hand calculation | Source of the number |
|---|---|---|
| Re | 372 | `targets.json` |
| h | 2085 W/m2K | `targets.json` |
| UA | 513 W/K | `targets.json` |
| Rated duty | 5.04 kW (band 4.57 to 5.50 kW) | `targets.json` |
| Outlet temperatures | 39.82 C hot, 50.18 C cold | `targets.json` |
| Channel pressure drop | 3.28 kPa per side | `targets.json` |

Pass criteria are defined before the run: duty and outlet temperatures within the sensitivity band; channel pressure drop within 15 % (developing flow lowers it slightly below the fully developed value only at low entrance length, so a modest difference is expected); mesh-independent to under 2 %.

## Order of work

1. Mesh independence on the single-channel-pair model.
2. Compare with the table above and write the result, including disagreements, in `results/`.
3. Calibrate an effective Nu and flat-side area share, feed them back into `src/pche/sizing.py` and re-issue the margin.
4. Optional: PyFluent script for the parametric study, so the whole workflow is reproducible from a notebook.

## Regenerating the targets

```bash
python scripts/make_targets.py
```
