**Accept the visit-five corrections on branch.** 0 blockers, 0 majors, 0 minors, 0 nits.

# X316 independent repeat of statistical claims and implementation review

2026-12-24. Plans `e65c0d051e95`, [audit](visit-five-audit.md),
[prior findings](visit-five-review.md) and [remediation](visit-five-remediation.md).
Reviewed library `8f693ae556ce..42b6aabcc3b` for the affected claims,
specifically `6c0303eb869`, integration of `102bf605ec2` via `1048d864bf3`,
and `42b6aabcc3b`. Static review only. No Python, tests, fits, probes or studies.

## Verified, no finding

1. The branch retains the theorem correction unchanged at
   `docs/technical-reference/dr-tmle/theorem.md:750–813`. With positive survival
   weight, hazard error on a region where the floor binds multiplies a nonzero
   `1 - p/b`. Declaring all factors removes the auxiliary scores but cannot
   force that product to vanish. The estimated case also retains the clipping,
   auxiliary regression and rate conditions. The revised pages make no claim
   that this potential error measures actual fitted bias.
2. The first major is closed. The evidence page now agrees with
   `3f90bc5:X91-F-study-review.md:105–119` on the single 200,000-person draw
   and 16,000 scale. The arm errors challenge targeting and nearly cancel in
   the contrast. Across nine known rows the largest absolute standardized
   cell mean is 1.564316e-6 rounded (treated risk at 16,000), below 2e-6.
   The mean precedes taking the absolute value, as required by
   `tests/studies/survival_dr_tmle.py:394–411`. The text correctly limits
   what this says about individual fits and coverage.
3. The second major is closed. The evidence page and returned limits distinguish
   the two designs, three sizes, ten folds, visit five, historical Wald readings,
   range-logit recheck and lack of separate MOVER or skew-t primary runs.
   The scale history agrees with `tests/canonical/recorded-before.md`.
   Under `tests/canonical/survival_dr_tmle/`, `performance-tests.csv` confirms
   estimated coverage 0.9415–0.9525, declared arms 0.9457–0.9550 and declared
   difference 0.9485–0.9560. The 3,600-draw calibration row in `properties.csv`
   rounds to 0.995 and 0.946. The complements of convergence in
   `drift-readings.csv` round to 10.7% and 2.8% at the endpoints. The text
   retains those fits and separates the descriptive in-sample result
   (−4.32 in `reported-cells.csv`). Both rows explain possible binding error
   and direct users to the learner checks at `methods-learners.md:516`.
   Learner choices describe the evidence and do not select a label.
4. In `_support_rows.py:8512–8572` only G51 limits change. The support record
   carries them through `_support.py:4616–4630`. In the estimated cross-fit
   examples the corrected guard gets G51 and the empty guard takes native
   evidence. In the matching fully declared case both get G51.declared,
   with separate stopping rules and only the corrected fit gated. The new
   pins in `test_survival_guard_support.py:220–246,293–298` are needed because
   an unchanged row ID would miss stripped qualifications. Unequal limits
   across the three estimates break singleton unpacking. Omitting a warning
   on all three breaks the corresponding text assertion. Existing native
   comparisons and label checks remain. No exemption, relaxed threshold,
   lowered floor or accepted red cell. List the shared pins in the eventual PR.
5. The merge has no remerge diff. X329's learned-rule limits in `_t_rows`
   and standing reason conditions in `_support.py` survive intact. No G51
   routing, verdict, artifact or X329 regression found in this change.

## Findings

None. This closes the two majors for the reviewed text and implementation.
The theorem fix remains branch work until merged. Keep the G51 scope hold.
This review makes no label decision, approves no screen or run and does
not substitute for executing the guard tests when authorized.
