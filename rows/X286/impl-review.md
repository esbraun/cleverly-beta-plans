# X286 implementation review

Verdict: **merge after fixes**. No second review is needed. Reviewed: cleverly-tmle `1c7874c7` against
plan rev 4.

Counts: blocker 0, major 0, minor 1, nit 2.

## Verified, no finding

- **Plan conformance.** Sections 1, 3, 4, 6 and 7 are built. X282's scope records the per-row reading and X321
  exists. Three deviations: findings 1 and 2, and `tipping_claim`/`TippingClaim` beside
  `tipping_interval_reading`, which is harmless (the report row needs the causes too).
- **Correctness.** Traced on the study's in-sample draw (n = 1,000): `ate` alone (`supported`),
  `ate, atc, rr` (`experimental`), and the same three at 80%. Grids: unsorted without zero, singleton,
  default, repeated gamma, and `arm_gamma` with equal multipliers. Searches: (-8, 8), (0, 8), (-8, 0) and
  (0, 0.5), at three nulls, plus the ratio `rr`. Every reading, cause and span was as planned. The search
  validator requires zero inside and unequal ends, so the claim always has a nonzero end to read.
- **Numbers.** `ate` and `rr` at gamma -2, 1 and 5, run from `origin/main` source and from HEAD, agree to
  all 12 digits printed, and match the test's `RECORDED` values. Frame columns are unchanged.
- **Tests.** Seven mutations in a scratch copy each failed at least one test: unmeasured interior probe
  dropped (4 failures), span made one-sided (6), level not passed to the registry (7), figure notes not
  filtered by estimand (2), zero not silent (1), "between" cause dropped beside "level" (2), lower range end
  ignored (9).
- **Runs.** The four main changed modules: 221 passed. Study design, tiers, prose, API docs, part G and the
  plot guide and matrix modules: 2,130 passed. Tilt notebooks (`plots`, `population-impact`,
  `survey-nonresponse`), fast cells: 19 passed. Ruff check and format are clean; mypy is clean on
  `missingness.py` and `assessment.py`. Not run: the full suite, `nox -s docs`, the slow notebook cells,
  Python 3.11 and 3.12.
- **Shared-test edits.** The two `EVERY_WITH_STUDY_IMPORTS` entries are needed (both modules import study
  code and test the library). `T4_CODES` and `AXIS_WORDS` gain only the new codes and axes. The changed
  assertions follow the new shape of `descriptive` and `readings`, and none is weaker.
- **Docs impact.** PASS. All six waivers are true.
- **Pattern.** The level fault in the sibling limits is X321's. No other instance found.

## Findings

### 1. minor: the reference page no longer says which learners the study used

`docs/technical-reference/validation-methods.md:3928`. The change removes "with the study's correctly
specified GLM learners". As a scope condition that was wrong, because no row pins a learner. But the
paragraph now lists `TMLE`, two arms and n >= 1000 as what the rows need, and names neither the learners
measured nor the Donsker condition that every in-sample row's scope carries. A reader with an adaptive
in-sample learner would take the fit as covered, and it reads descriptive. The plan did not list this edit.

Fix: add "The study fitted correctly specified GLMs. Another learner is covered under the product-rate
condition, which no cell measured, and an in-sample fit needs learners in the Donsker classes."

### 2. nit: the level note can contradict itself

`src/cleverly/sensitivity/_summaries.py:1335-1346` prints both levels with `_level` (six digits). The plan
asks for texts that stay distinct. With `alpha_sig=0.05000001` the note reads "at the 95% level: the study
of this kind of fit measured 95% intervals only". The tipping row already avoids this.

Fix: use `level_texts([tilt.level], beside=measured_levels)` and `level_texts(measured_levels)`.

### 3. nit: "exactly" and "throughout" overstate the shape check

`docs/technical-reference/validation-methods.md:3946-3951` says the kurtosis bound holds "throughout
[-1, 2]" and that the test "computes both exactly". The test evaluates steps of 0.05 by 80-node quadrature.

Fix: say "at steps of 0.05 over [-1, 2]" and "computes both by quadrature, without simulation".
