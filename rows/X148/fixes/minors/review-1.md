# Plan review 1 of the X148 minors plan (Opus, medium, 2026-12-06)

1 blocker, 4 majors, 4 minors; F4, F5, F6, F8, F9 fine. Summary and dispositions (plan rev 2):

| point | severity | disposition |
| --- | --- | --- |
| F7(a): a point `RepeatFit` keeps no per-draw curves (`_nuisance.py:1122-1193`), so the eq. 3.14 matrix cannot be built; `msm.py:1687,1752` states the same refusal | blocker | F7 leaves this PR for its own fix (`fixes/F7/`): storing per-draw estimates (the reviewer's option 1, the statistically better choice) changes artifact size and memory on X150's hot file, and needs its own plan, cost statement and review |
| F7(b): rescaling the diagonal treats the symptom; the learned-rule variance is the raw second moment while `covariance_rule` stays centred, which also drives df and acceleration | major | moves to `fixes/F7/` with (a): the rule change moves learned-rule intervals, so the studies that read them are checked and regenerated there |
| F10: `_assessment_cache._normalize` and `_refute_checkpoint.config_key` take their `Mapping` branch before the result's `_cache_token` | major | rev 2 checks a fitted result's `_cache_token` first in both, with a test that two results with equal estimates and different configs key apart; `DoseResponseResult` and `MediationResult` become `Mapping` too |
| F1: `TMLEResultSet.save` misses the learners header, Riesz stage validation and the member check | major | rev 2 drops the set's `save()`: the docs say a direct fit's set saves each level's result (`result.single().save()`, or per level), which keeps every artifact a validated single result |
| F3: longitudinal and blip data digests already hold weights; known mechanisms and censoring probabilities are inputs too | major | rev 2 defines `design_fingerprint` per family as the declared design arrays its data digest leaves out, lists them in the docstring, narrows the equality sentence to "the fit read the same arrays", and tests a deliberate mutation of every `CausalData` array field |
| F2: blip, MSM and effect-curve frames use other names; use `spread_columns()` | minor | rev 2: mediation, dose-response and blip frames build their estimate columns from `ParameterEstimate.to_dict()` as the point frame does; MSM coefficient frames (X158's surface) and effect-curve evaluation frames (a curve, not estimates) are named out of scope; the dose-response notebook and page update, with the slow notebook test |
| F1: no `cleverly.load()` test | minor | moot with the set's `save()` dropped |
| F4: skip `__main__` and builtins; root package version | minor | adopted |
| F8: a `(1,1)` array passes a size check | minor | done: 0-d or shape `(1,)` only, tested |
