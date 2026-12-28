# X333 Refuse a fold-targeted projection whose fold holds no row of a feature

Opened on 2026-12-25 by X319, whose reviews found it. Triaged on 2026-12-27, below.

## Finding

With `targeting_scheme="fold"`, a projection whose feature is on in few rows can meet a fold that holds none of them. The fold's Gram matrix is then singular, and the fit ends in a bare `numpy.linalg.LinAlgError: Singular matrix` from `EffectModificationSet.project` (`src/cleverly/effect_modification.py`, the `np.linalg.solve(gram, moment)` call). `src/cleverly/msm.py` solves the same system for a working model. The user learns neither the feature nor the fold, nor what to do. No estimate is wrong.

## Evidence

- 1,500 rows, 20 of them with the feature on, five folds: it came up within 12 draws.
- 60 rows and 10 folds: it came up at once.
- `main` before X319 did the same.

## What to settle

1. The refusal: a `DataError` that names the feature and the fold, and offers pooled targeting, fewer folds or a merged level.
2. Whether folds should be stratified on a rare feature instead, as they are on other rare groups.
3. Which routes reach it: the difference and log-ratio projections, `TMLE(msm=)`, `LTMLE(msm=)` and `BlipProjection`.

## Triage

Checked on 2026-12-27 at cleverly-tmle `0c2e4d0b` with [empty_fold.py](evidence/empty_fold.py). **S3**: an unhelpful error on an option the user chose, and no estimate is wrong. A refusal alone is not statistical. Folds stratified on the feature would change estimates, so that choice would be.

| rows | with the feature | pooled targeting | fold targeting, difference and log ratio |
| ---: | ---: | --- | --- |
| 300 | 6 | 20 of 20 fits run | 19 of 20 end in `LinAlgError: Singular matrix` |
| 1,500 | 20 | 20 of 20 fits run | 1 of 20 ends in the same error |

- `TMLE(msm=)` under fold targeting already raises a `DataError`. Its text blames terms that are collinear "across the arms" and names no fold, so it misleads.
- `LTMLE` and `BlipProjection` have no `targeting_scheme`. Whether another fold loop of theirs solves such a system was not checked.

**Corrected on 2026-12-28 by the plan review.** The runs above use a 0/1 feature. At other codings the
fold-targeted projection completes with a sound headline and noise in the singular fold's diagnostic.
And one route does give a wrong number: `TMLE(msm=)` where only rows of weight 0 carry a term reports
arbitrary coefficients at any coding but 0/1. X333 refuses both ([plan.md](plan.md)).
