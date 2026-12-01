# Sizing method

This document derives every number used in the design. The executable version is [`notebooks/sizing.ipynb`](../notebooks/sizing.ipynb) and the code is [`src/pche/sizing.py`](../src/pche/sizing.py).

## 1. Problem statement

Water-to-water heat recovery for an HVAC loop, balanced counter-flow:

| Item | Value |
|---|---|
| Duty | $Q = 5\ \text{kW}$ |
| Hot stream | 60 C in, 40 C out |
| Cold stream | 30 C in, 50 C out |
| Fluid | water, constant properties at about 45 C: $\rho = 990$, $\mu = 5.96\times10^{-4}$, $k = 0.637$, $c_p = 4180$ (SI) |
| Material | 316L, $k_w = 14.9\ \text{W/m K}$ |

## 2. Energy balance and temperature driving force

$$\dot m = \frac{Q}{c_p \Delta T} = \frac{5000}{4180 \times 20} = 0.05981\ \text{kg/s per side}$$

Both capacity rates are equal, $C = \dot m c_p = 250\ \text{W/K}$, so $C_r = C_{min}/C_{max} = 1$. For balanced counter-flow the temperature difference between the streams is constant along the core:

$$\Delta T_1 = T_{h,in} - T_{c,out} = 10\ \text{K},\qquad \Delta T_2 = T_{h,out} - T_{c,in} = 10\ \text{K}$$

The log-mean formula $\Delta T_{lm} = (\Delta T_1 - \Delta T_2)/\ln(\Delta T_1/\Delta T_2)$ is 0/0 here; the limit is $\Delta T_{lm} = 10$ K, and the code handles this case explicitly. The required conductance is

$$UA_{req} = \frac{Q}{\Delta T_{lm}} = 500\ \text{W/K},\qquad NTU_{req} = \frac{UA_{req}}{C_{min}} = 2.00,\qquad \varepsilon_{req} = \frac{20}{30} = 0.667$$

## 3. Channel hydraulics

A semicircular groove of diameter $d$ has

$$A = \frac{\pi d^2}{8},\qquad P = \frac{\pi d}{2} + d,\qquad D_h = \frac{4A}{P} = \frac{\pi d}{\pi + 2}$$

For $d = 1.5$ mm: $A = 0.884\ \text{mm}^2$, $P = 3.856$ mm, $D_h = 0.917$ mm.

With $N$ identical parallel channels per stream, $V = \dot m/(N \rho A)$ and $Re = \rho V D_h/\mu$. For the design $N = 20 \times 14 = 280$ and $V = 0.244$ m/s, $Re = 372$. The flow is laminar by a wide margin.

**Thermal entry length** $L_{th} \approx 0.05\, Re\, Pr\, D_h$. With $Pr = c_p\mu/k = 3.91$, $L_{th} = 67$ mm, which is 11 % of a 600 mm channel. A fully developed Nusselt number therefore slightly under-predicts $h$ (the developing region transfers more heat), so the choice is on the conservative side.

## 4. Heat transfer coefficient

In fully developed laminar flow $Nu$ depends only on the duct shape and the thermal boundary condition, not on $Re$:

$$h = \frac{Nu\, k}{D_h}$$

I use $Nu = 3.0$ (the constant wall temperature value for a semicircular duct) and carry $Nu = 4.089$ (constant heat flux) and $Nu = 2.5$ as sensitivity cases. The friction factor constant $(f \cdot Re)_{Fanning} = 15.767$ is also from the semicircular-duct tables in Shah and London. **These constants were entered from memory of the tables and must be checked against the primary source before the numbers are quoted anywhere formal** (listed as an open item in [`design-review.md`](design-review.md)).

$h = 3.0 \times 0.637 / 0.917\times10^{-3} = 2085\ \text{W/m}^2\text{K}$ on both sides.

## 5. Overall conductance

The thermal path from hot fluid to cold fluid is convection, conduction through the web between the two grooves, convection:

$$\frac{1}{U} = \frac{1}{h_h} + \frac{t_{web}}{k_w} + \frac{1}{h_c} + 2R_f$$

The web thickness is the plate thickness minus the groove depth ($d/2$), plus a 0.4 mm allowance for the lateral conduction path (heat does not travel in a straight line across a rounded groove):

$$t_{web} = t_p - \frac{d}{2} + 0.4\ \text{mm} = 1.2 - 0.75 + 0.4 = 0.85\ \text{mm}$$

Resistance split: convection is 94 %, wall conduction 6 %. $U = 984\ \text{W/m}^2\text{K}$.

**Effective area.** Per metre of channel the wetted perimeter is $\pi d/2 + d$ (arc plus flat lid). The flat lid is shared with the neighbouring plate's heat path, so I count only half of it:

$$P_{eff} = \frac{\pi d}{2} + 0.5\, d = 3.106\ \text{mm}$$

$A_{eff} = N\, P_{eff}\, L = 280 \times 3.106\times10^{-3} \times 0.6 = 0.5218\ \text{m}^2$, so $UA = 513.5\ \text{W/K}$.

The 0.5 factor is a modelling judgement. The sensitivity study shows it is the single largest uncertainty (0 gives $-9.4$ %, 1 gives $+6.8$ % on duty).

## 6. Rating with effectiveness-NTU

$$NTU = \frac{UA}{C_{min}} = 2.054,\qquad \varepsilon = \frac{NTU}{1 + NTU} = 0.6726\quad (C_r = 1)$$

$$Q_{rated} = \varepsilon\, C_{min}\,(T_{h,in} - T_{c,in}) = 0.6726 \times 250 \times 30 = 5.044\ \text{kW}$$

Outlets at rated duty: hot 39.82 C, cold 50.18 C. The area margin is $+2.7$ % but the duty margin is only $+0.9$ %: effectiveness saturates with NTU, so extra area buys progressively less duty.

## 7. Why $N$ and $L$ trade freely

Because laminar fully developed $h$ is independent of velocity, $UA/L$ per channel is a constant set by $d$, the wall and the material. The duty therefore fixes the product $N \times L$ (total channel length), not the pair. For $d = 1.5$ mm the requirement is about 164 m of channel per stream (the chosen 280 x 0.6 m = 168 m is 2.7 % above it). Changing $d$ barely changes $N \times L$ (smaller $h^{-1}$ resistance but also less perimeter, almost cancelling), but pressure drop moves a lot:

$$\Delta p = f_D \frac{L}{D_h}\frac{\rho V^2}{2},\qquad f_D = \frac{4\,(f\!\cdot\!Re)}{Re}\ \Rightarrow\ \Delta p \propto \frac{\dot m\, L}{N\, d^4}$$

So the chosen layout (600 mm, 280 channels) is a packaging choice, constrained by pressure drop (3.3 kPa per side from the channels alone) and plate size. See `assets/plots/trade_study.png`.

![trade study](../assets/plots/trade_study.png)

## 8. What this model leaves out

Axial conduction, flow maldistribution between parallel channels, header and manifold pressure drop, developing-flow enhancement, temperature-dependent properties, buoyancy, two-phase behaviour, and any mechanical design (pressure, bonding, thermal stress). The [design review](design-review.md) lists which of these matter most and what the CFD plan is meant to quantify.
