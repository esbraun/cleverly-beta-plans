# X389: four wrong rows in the list of methods

Opened on 2026-12-30 from the [second review of batches E and N](batch-e-n-review.md), findings 1 to 4. X277 and X278 (batch E, #1360) made `effect.available_methods()` agree with `effect.planned_fits()` on the designs they crossed. Four kinds of design were not crossed, and the list is wrong on each at cleverly-tmle `3e2fe8ff`.

| # | design | the list says | the fit does |
| --- | --- | --- | --- |
| 1 | mediation with a continuous outcome | `tmle` fits with bounds or with `cross_fit=False` | refuses without bounds, in sample too |
| 2 | a regimen target with `restricted_horizons=` | `ipsi` fits | stops with a `TypeError` at every setting |
| 3 | `LongitudinalTreatment(markov_order=...)` | `parametric_gformula` fits | refuses at every setting |
| 4 | `TimeToEvent(treatment_probabilities=...)` with an incremental policy | stops with an `IndexError` | stops the same way, for every method |

**The work.** Correct the four rows with the engines' own checks. In the fourth, read only the decision that the design declares. Test each against the preview in both directions. No estimate, interval or label of a fit that runs today may change.
