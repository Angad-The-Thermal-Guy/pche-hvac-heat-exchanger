# Design review

A critical look at the design, written to be read before anyone trusts the headline numbers. The sizing is a first-pass analytical model, not a validated design.

## Verdict

| Check | Result |
|---|---|
| Duty met by the sizing model (600 mm active, base assumptions) | 5.04 kW, +0.9 % |
| Area margin (UA vs LMTD requirement) | +2.7 % |
| Survives pessimistic assumptions | No (see below) |
| Duty met by the CAD as drawn (540 mm active cold channels) | 4.87 kW, **-2.7 %** |
| Validated against CFD or test | Not yet |

The honest summary: the design is sized to sit almost exactly on the duty, and the CAD as currently drawn is slightly short of it.

## Findings

### F1. The CAD active length is shorter than the sizing length (found during this review)

The sizing uses $L = 600$ mm of counter-current channel. In the CAD the hot plates have full 600 mm channels, but the cold plates stop their channels 30 mm short at each end (a solid margin of $e = 30$ mm that holds the 8 mm manifold slot). The counter-current length is therefore about 540 mm. Re-rating at 540 mm gives 4.87 kW (-2.7 % against the duty).

**Fix (revision B, not yet applied to the CAD):** lengthen the plates to 660 mm so the cold channels are 600 mm long. The sized performance is then recovered (5.04 kW with the same channel count), and hot channel pressure drop rises from 3.3 to 3.6 kPa. The parameter `L` drives the whole model, so this is a one-parameter change in the SolidCraft and CadQuery builds.

### F2. The duty margin is within the uncertainty of the assumptions

One-at-a-time sensitivity of the rated duty (full table in the notebook, plot below):

| Change | Duty | Against the 5 kW target |
|---|---|---|
| Nu = 4.089 (constant heat flux) | 5.50 kW | +9.9 % |
| Flat lid fully counted | 5.39 kW | +7.7 % |
| Base case | 5.04 kW | +0.9 % |
| Fouling 5e-5 m2K/W per side | 4.89 kW | -2.3 % |
| Nu = 2.5 | 4.75 kW | -5.0 % |
| Fouling 1e-4 m2K/W per side | 4.74 kW | -5.2 % |
| Flat lid not counted | 4.57 kW | -8.6 % |

![sensitivity](../assets/plots/sensitivity.png)

The two largest unknowns are the Nusselt number and how much of the flat lid acts as heat transfer area. Both are exactly what a conjugate CFD run resolves. A fouling-robust revision (17 plates per stream instead of 14, 40.8 mm stack) restores +1.4 % at a fouling of 1e-4 and lowers the channel pressure drop to 2.7 kPa because there are more parallel channels.

### F3. Thin webs

The web under each groove is $t_p - d/2 = 0.45$ mm. That is thin for etched or machined stainless and would be a manufacturing and diffusion-bonding concern. The cold manifold slot is only 0.6 mm deep, shallower than the 0.75 mm channel radius, and its flow resistance has not been analysed. Header, manifold and nozzle losses are not in the 3.3 kPa figure.

### F4. Nozzle overhang on the cold header cap (found and fixed in the CAD)

The cold header cap is 14 mm wide inside but the DN15 nozzle (21.3 mm OD) is wider, so the nozzle bore initially cut into the cap side walls. The cap plenum width was changed to nozzle ID + 2 mm. The first build failed an exact volume check by 70 mm3, which is how the problem was found.

### F5. Is a PCHE the right product at this size?

For 5 kW of water-to-water duty at about 3 kPa, a brazed plate heat exchanger is the normal and much cheaper choice. PCHEs earn their cost at high pressure, high temperature or with fluids such as supercritical CO2 where plates cannot cope. This project is a design exercise in PCHE geometry and analysis, with HVAC water as a convenient case; it is not a product recommendation. A CO2 heat-pump case would be the more realistic application and is listed in the roadmap.

## Open items

| # | Item | Status |
|---|---|---|
| 1 | Verify $(f \cdot Re) = 15.767$, $Nu_T = 3.0$, $Nu_{H1} = 4.089$ against Shah and London | open: constants entered from tables recalled during the work, check the book |
| 2 | Conjugate CFD of a single hot/cold plate pair to replace the Nu and area assumptions | planned, see [`cfd/`](../cfd/) |
| 3 | Apply revision B (660 mm) in CAD and re-run checks | open |
| 4 | Manifold slot and header pressure drop | open |
| 5 | Rebuild the part natively in SolidWorks (the STEP imports, the feature tree is not native) | open |
| 6 | Mechanical check (pressure, thermal stress, bonding allowance) | out of scope so far |
