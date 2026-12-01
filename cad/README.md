# CAD

| File | What it is |
|---|---|
| `build_cadquery.py` | Independent CadQuery/OpenCascade rebuild of the 34-body core from `pche.geometry.CadParams`. Run `python cad/build_cadquery.py` to regenerate the STEP, GLB and volume check. |
| `pche_hvac_5kw_cadquery.step` | STEP export of the CadQuery rebuild (34 bodies, 8.7 MB). Opens in SolidWorks, Fusion, Ansys SpaceClaim. |
| `glb/pche_hvac_5kw.glb` | Coloured mesh for the web viewer on the project page. |
| `stl/pche_demo_core.stl` | Reduced core (150 mm, 10 channels, 7 plates per stream) that GitHub renders in-browser. |
| `volume_check.json` | Cross-kernel volume check: analytic = CadQuery = SolidCraft to about 1e-15. |
| `solidcraft/` | Native SolidCraft model, STEP and the build command log (add these yourself, see below). |

## Parameter table

All lengths in mm. The same table drives the analytic volumes, the CadQuery script and the SolidCraft model.

| Parameter | Value | Meaning |
|---|---|---|
| `d` | 1.5 | semicircular channel diameter |
| `pitch` | 2.0 | channel pitch |
| `tp` | 1.2 | plate thickness (0.45 mm web under the groove) |
| `L` | 600 | plate length (channel length on the hot side) |
| `W` | 60 | plate width |
| `n_ch` | 20 | channels per plate |
| `n_side` | 14 | plates per stream (28 plates total) |
| `e` | 30 | cold plate end margin (solid) |
| `wh` | 8 | cold manifold slot width |
| `hp` | 0.6 | cold manifold slot depth |
| `tcap` | 3.0 | end plate thickness |
| `hd` | 15 | header depth |
| `nz_od / nz_id / nz_len` | 21.3 / 16.1 / 25 | DN15 nozzle |

Body count: 28 plates + 2 end plates + 4 header caps = 34.

## Files to add from your own machine

The native SolidCraft model and its STEP were saved on your computer at
`C:\Users\angad\AppData\Local\SolidCraft\recovery\PCHE_HVAC_5kW.sc` and `PCHE_HVAC_5kW.step`.
They could not be copied into this repository automatically. Create `cad/solidcraft/`, copy both files into it, and add the
SolidWorks part you rebuilt (`.SLDPRT`) beside them if you want to show it. Keep the repository under GitHub's 100 MB per-file limit.

## Known modelling simplifications

* Channels are exact semicircles (real etched channels are rounded and have an undercut).
* The cold-plate manifold slot is only 0.6 mm deep, which is shallow compared with the 0.75 mm channel radius. Its pressure drop has not been analysed.
* No diffusion-bonding allowance, weld preparation or flange geometry.
