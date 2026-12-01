# AI collaboration log

What went wrong and how it was fixed, recorded as it happened. Entries are factual; the last column is for my own notes after review.

| # | Stage | What happened | How it was found | Fix | My review note |
|---|---|---|---|---|---|
| 1 | Sizing | First sizing at 30 kW with 2 mm channels needed about 2.1 m of channel length per pass, impractical for a compact core | reading the result against sensible plate sizes | scope reduced to 5 kW and 1.5 mm channels; showed that N x L is fixed by the duty so N and L trade freely | |
| 2 | CAD | Cold header cap volume was 70 mm3 below the expected value | exact volume check against the closed form | the DN15 nozzle (21.3 mm OD) was wider than the 14 mm cap, so the bore cut into the walls; cap plenum width set to nozzle ID + 2 mm and rebuilt; exact match | |
| 3 | Rendering | Two views came out identical | visual check | a render call was missing before the screenshot | |
| 4 | Rendering | Cold-side grooves invisible in the section view | visual check | interior faces darkened relative to cut faces so channels read against the metal | |
| 5 | Rendering | Exploded view had a doubled offset (cover plate inside the stack) | visual check | offsets recomputed from a single formula | |
| 6 | Rendering | A dark slot in the end view looked like a geometry error | visual check, then mesh check | off-axis camera artefact; meshes verified watertight, geometry unchanged | |
| 7 | Rendering | Top and front views were cropped | visual check | parallel-projection scale corrected, background-based auto-crop | |
| 8 | Verification | Tessellated mesh volumes differ 0.1 to 0.2 % from exact | volume comparison | expected for polygonal cylinders; exact kernel volumes are used for the checks | |
| 9 | Design review | The sizing used 600 mm of channel, but the CAD cold channels are 540 mm long | adversarial read of CAD against sizing | recorded as finding F1 in `docs/design-review.md`, with a proposed 660 mm revision | |

## Prompts and instructions that worked

Short, specific, checkable instructions produced the best results, for example: "rebuild the same model in CadQuery from the same parameter table and compare total volume", "write the predictions before any CFD run", "list the assumptions that move the duty most and quantify each".

## My own notes

Add here, in your own words: which parts you checked by hand, anything you changed your mind about, and what you would do differently.
