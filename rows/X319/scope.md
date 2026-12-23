# X319 Projection and working-model coefficients that rest on few rows or clusters

Fix · priority proposed as S1, the level of X231 and X318 · found by the X318 plan while checking other estimators

## Evidence

A probe of `TMLE(effect_modification=EffectModification(Linear(["V"]), Modifiers(["V"]), "difference"))`, in sample with
GLM nuisances, at cleverly-tmle `908fdb1e`. n = 2,000, `V = 1` in 12 random rows, treatment randomized, 1,998
fits an arm ([script](../X318/pilot/projection.py); the unclustered arm drops `id=`). Every estimate had status
`influence_curve`.

| fit | estimate | coverage | root-mean-square SE over SD |
| --- | --- | --- | --- |
| 200 clusters of 10, shared intercept | coefficient of V | 0.875 | 0.89 |
| the same, unclustered | coefficient of V | 0.924 | 0.89 |
| both | intercept | 0.950 to 0.958 | 0.99 to 1.00 |

Two gaps. The standard error ignores the leverage of the few rows, clustered or not, as the SNMM's did before X231.
The clustered fit then reads a normal reference sized by the whole fit, as the SNMM does before X318.

`BlipProjection` (`src/cleverly/longitudinal/blip.py:1602`) and the marginal structural model coefficients stamp the same
reference. They were not probed. Neither was a law other than this one.

## First step

Confirm the finding on a second law and at other counts of rare rows. Probe the two estimators above. Then
derive the leverage of a projection coefficient, and reuse the per-estimate clustered df of
[X318](../X318/scope.md) if its study passes.

## Acceptance criteria

- A coefficient that rests on few rows or clusters covers near 0.95, or carries a label that says why not.
- Dense coefficients of the same fit do not widen materially.
- A declared study gates it, with today's interval as its failing control.
