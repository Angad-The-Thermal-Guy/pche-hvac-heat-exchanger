/* JavaScript port of src/pche/sizing.py (rate function). Verified against the Python model by tests/check_js_port.py. */
(function (root) {
  "use strict";
  const FRE = 15.767;
  const NU_T = 3.0, NU_H1 = 4.089, K316L = 14.9;

  function lmtd(d) {
    const dT1 = d.Thot_in - d.Tcold_out, dT2 = d.Thot_out - d.Tcold_in;
    if (dT1 <= 0 || dT2 <= 0) return NaN;                       // temperature cross
    return Math.abs(dT1 - dT2) < 1e-9 * dT1 ? dT1 : (dT1 - dT2) / Math.log(dT1 / dT2);
  }

  function eff(ntu, cr) {
    if (Math.abs(cr - 1) < 1e-9) return ntu / (1 + ntu);
    const e = Math.exp(-ntu * (1 - cr));
    return (1 - e) / (1 - cr * e);
  }

  function rate(duty, fluid, g, a) {
    const d = g.d_mm * 1e-3, L = g.length_mm * 1e-3, N = g.n_ch * g.n_side;
    const A = Math.PI * d * d / 8, P = Math.PI * d / 2 + d, Dh = 4 * A / P;
    const mh = duty.Q / (fluid.cp * (duty.Thot_in - duty.Thot_out));
    const mc = duty.Q / (fluid.cp * (duty.Tcold_out - duty.Tcold_in));
    const Vh = mh / (N * fluid.rho * A), Vc = mc / (N * fluid.rho * A);
    const Reh = fluid.rho * Vh * Dh / fluid.mu, Rec = fluid.rho * Vc * Dh / fluid.mu;
    const h = a.Nu * fluid.k / Dh;
    const tweb = (g.t_plate_mm - g.d_mm / 2 + a.wall_extra_mm) * 1e-3;
    const U = 1 / (2 / h + tweb / a.k_wall + 2 * a.R_foul);
    const Peff = Math.PI * d / 2 + a.flat_fraction * d;
    const Aeff = N * Peff * L, UA = U * Aeff;
    const Ch = mh * fluid.cp, Cc = mc * fluid.cp;
    const Cmin = Math.min(Ch, Cc), Cmax = Math.max(Ch, Cc);
    const NTU = UA / Cmin, eps = eff(NTU, Cmin / Cmax);
    const Q = eps * Cmin * (duty.Thot_in - duty.Tcold_in);
    const lm = lmtd(duty), UAreq = duty.Q / lm;
    const dp = (Re, V) => 4 * FRE / Re * (L / Dh) * fluid.rho * V * V / 2;
    const Pr = fluid.cp * fluid.mu / fluid.k;
    return {
      N, Dh_mm: Dh * 1e3, V: Vh, Re: Reh, h, U, UA, UAreq, NTU, eps, Q,
      marginUA: 100 * (UA / UAreq - 1), marginQ: 100 * (Q / duty.Q - 1),
      Thot_out: duty.Thot_in - Q / Ch, Tcold_out: duty.Tcold_in + Q / Cc,
      dp_hot: dp(Reh, Vh), dp_cold: dp(Rec, Vc),
      entry_mm: 0.05 * Reh * Pr * Dh * 1e3, LMTD: lm, m: mh,
    };
  }

  const defaults = {
    duty: { Q: 5000, Thot_in: 60, Thot_out: 40, Tcold_in: 30, Tcold_out: 50 },
    fluid: { rho: 990, mu: 5.96e-4, k: 0.637, cp: 4180 },
    geom: { d_mm: 1.5, pitch_mm: 2.0, t_plate_mm: 1.2, length_mm: 600, n_ch: 20, n_side: 14 },
    assume: { Nu: NU_T, flat_fraction: 0.5, wall_extra_mm: 0.4, k_wall: K316L, R_foul: 0 },
  };

  const api = { rate, lmtd, defaults, NU_T, NU_H1, K316L };
  if (typeof module !== "undefined" && module.exports) module.exports = api; else root.PCHE = api;
})(typeof window !== "undefined" ? window : globalThis);
