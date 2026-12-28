# X366 A validation fold of weight 0 breaks the fold report of an ordinary fit

Opened on 2026-12-28 by X333, whose implementation review found it (m3).

## Finding

`targeting_scheme="fold"`, no working model, and a validation fold whose rows all have weight 0:

- `estimands=("ate",)` puts `nan` in `cv_targeting.fold_evaluated["ate"]`, behind a bare `RuntimeWarning`.
- `estimands=("att",)` ends in `ZeroDivisionError: Weights sum to zero`.

Both are older than X333. X333 (cleverly-tmle PR 1356) skips such a fold with a warning, for fits with a working model only.

## What to settle

1. Whether the fold report skips the fold for every group, as it does for a working model, or is withheld. The report averages
   the folds at `1/V`, so a skipped fold changes what it averages.
2. The words of the warning. X333's warning speaks of a fold that "gives no reliable coefficients", which does not fit here.
3. `cv_evaluation=True`, where the fold average is the reported estimate and not a side report. Not checked.

## Triage

Not triaged. The headline estimate of a fold-targeted fit does not read the fold report, by reading the code; confirm it.
