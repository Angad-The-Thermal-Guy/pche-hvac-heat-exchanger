# How AI was used

This project was built with Claude (Anthropic) working through the Claude Code agent, with me setting the goal, choosing between options, reviewing results and deciding what was good enough. This page describes honestly what that division of labour looked like, because I think it is a skill worth showing and a claim worth being precise about.

## Who did what

| Task | Claude | Me |
|---|---|---|
| Choose the application and operating point | proposed options | decided the scope: HVAC water loops, MVP first, CFD later |
| First-pass thermal sizing (LMTD, effectiveness-NTU, laminar correlations) | wrote the model and unit tests | [fill in: which equations and assumptions you checked yourself, e.g. the energy balance and NTU by hand] |
| Parametric CAD in SolidCraft | drove the tool through scripted commands and built the 34-body model | opened the result in SolidWorks and inspected it |
| Independent verification | wrote the CadQuery rebuild and the closed-form volumes | [fill in: what you reviewed] |
| Plots, renders, notebook, calculator | wrote the scripts | chose what to show and the format of the repository |
| Design review | surfaced the weak points, including a CAD versus sizing inconsistency | [fill in: findings you agree with and what you will change] |

Replace each bracket with what is true for you before publishing. Anything you cannot explain in an interview should be learnt first or removed.

## The workflow

```mermaid
flowchart LR
  A[Intent and constraints: me] --> B[Plan options: Claude]
  B --> C[Scope decisions: me]
  C --> D[Analytical sizing and tests: Claude]
  D --> E[Hand check of equations: me]
  E --> F[Parametric CAD: Claude drives SolidCraft]
  F --> G[Independent rebuild and volume check]
  G --> H{Agree?}
  H -- no --> I[Diagnose and fix] --> F
  H -- yes --> J[Renders, notebook, review]
  J --> K[Review and publish: me]
```

## Practices followed in this project

* **Verify, do not trust.** The CAD was built twice in different kernels and compared with a closed-form volume to better than 1e-14 relative. Hand-calculated predictions are written down before any simulation.
* **Every claim traceable.** Numbers in the README come from code in this repository; the notebook regenerates them.
* **Failures are logged**, not hidden. See [`ai-log/`](../ai-log/README.md): the first build failed its own volume check, which is how a real geometry bug was found, and the design review found an inconsistency between the CAD and the sizing that I would have missed by looking at pictures alone.
* **Honest limits.** Anything not done (CFD, FEA, native SolidWorks feature tree) is labelled as such.

## Observations on working this way

Scripting a CAD tool through an agent is fast, but it moves the engineering skill from clicking to specifying and checking. A model that looks right is not evidence: the useful constraint was the exact volume agreement across kernels, and the thing that most improved the design was an adversarial read of the CAD against the sizing, not the renders.

[Add your own reflection here.]
