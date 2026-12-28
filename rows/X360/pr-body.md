# X360 pull request text

## Release note

`RieszLTMLE`, called directly, now refuses the regimens that `method="riesz_tmle"` refuses, with the same messages and before any learner is fitted. Two cases were silent before: `LearnedRegimen()` returned an estimate, with an interval when `representer=AnalyticRepresenter()`, that no study validates; use `LTMLE` for it. `msm=` returned an empty result. Known, modified and fitted policies, and an odds tilt with declared treatment probabilities, ended in `KeyError`, except a known policy that assigns one treatment with probability 1. That policy fitted before and is now refused; declare the static regimen or the rule instead. `fit_regimen_riesz` makes the same check of its plan.

## Docs waivers

Docs-waiver: docs/user-guide/capabilities.md: This page describes the unchanged study route and already links to the regimen refusal records.
Docs-waiver: docs/user-guide/longitudinal-estimators.md: The estimators compared here exclude RieszLTMLE and retain their policy fitting behavior.
Docs-waiver: docs/user-guide/longitudinal-plans.md: The examples use the existing study and LTMLE routes whose supported plans are unchanged.
Docs-waiver: docs/user-guide/longitudinal.md: Panel preparation and the static treatment examples are unchanged.
