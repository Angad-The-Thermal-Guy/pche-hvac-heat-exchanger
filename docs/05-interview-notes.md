# Questions this project should be able to answer

A self-test. If you cannot answer one of these from memory, work through the matching section of [`01-sizing-method.md`](01-sizing-method.md) until you can. Short answers are given so the logic can be checked.

1. **Why is LMTD equal to 10 K and why does the formula need a special case?** Balanced counter-flow ($C_r = 1$) with equal end differences gives 0/0 in the log formula; the limit is the common difference.
2. **Why did the area margin come out as +2.7 % but the duty margin as +0.9 %?** Effectiveness saturates with NTU: $d\varepsilon/dNTU = 1/(1+NTU)^2$, so extra UA buys proportionally less duty.
3. **Why is Nu constant, and why does that make N and L tradeable?** Fully developed laminar flow has Nu fixed by shape and boundary condition, so $h = Nu\,k/D_h$ is independent of velocity; $UA/L$ per channel is then constant and the duty fixes only N x L.
4. **How does pressure drop scale with channel diameter?** $\Delta p \propto \dot m\,L/(N d^4)$ in laminar flow, so halving the diameter at fixed N and L multiplies it by 16 (and the trade study shows the effect with N reduced to hold the duty).
5. **What are the dominant uncertainties?** Nusselt number and the share of the flat lid counted as area; both are CFD-resolvable. See the sensitivity plot.
6. **Why is the entry length relevant?** It is 11 % of the channel, so developing flow adds some heat transfer the model ignores; the assumption is slightly conservative.
7. **What did you find wrong with your own design?** The cold plate channels are 540 mm, not the 600 mm the sizing assumed, so the as-drawn core is about 2.7 % short; revision B uses 660 mm plates.
8. **Why is a PCHE not the natural choice for this duty?** Brazed plate exchangers are cheaper at 5 kW; PCHEs pay off at high pressure and temperature or with CO2.
9. **How do you know the CAD matches the parameter table?** The same table gives the same volume in a closed-form formula, in CadQuery and in SolidCraft, to about 1e-15.
10. **What would the CFD change?** It would replace Nu, the area-share and the conduction-path assumptions with a conjugate result, then the margin is re-issued with those values.
11. **How did AI help, and what did you check yourself?** Be specific; see [`04-ai-workflow.md`](04-ai-workflow.md).
