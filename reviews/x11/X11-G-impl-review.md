# X11 PR G implementation review: the learned rule beside known regimes (part (c))

Reviewed: `git -C /home/user/x11-pr-g diff 582d80c 2a29825` (commit 2a29825 on branch
`x11-pr-g`), against `X11-wave2-plan.md` rev 2.1 section 4 and section 11 (finding 5), the plan
review (finding 5, Q1, the rev 2 re-review), `CLAUDE.md`, and `X11-G-impl-notes.md` (eight
numbered deviations, six open questions). Reviewer: Opus, 2026-11-01.

## Verdict

APPROVE WITH CHANGES. No blocker. The estimator is right: the known regimes are more columns of
the one regime set, on the learned rule's folds and with the same fitted $g_v$, and the shipped
multi-column regime fluctuation solves every column's fold-average score. The contrast point,
curve and variance are the linear combination of the two columns under both reports and under
`repeats`, and W-c1 and W-c2 pin this to 1e-12 against a longhand rebuild and against the shipped
regime fit. The support key change is correct and leaves lone learned-rule keys unchanged.

The should-fix findings: the default call `TMLE(learned_rule=..., interventions=[...])` raises,
so the arm and `ey_regime` remedies do not run as written (finding 1). The registry's
`dr_condition` states unconditionally the conservative claim that the docs withhold (finding 2).
Four smaller texts or paths are inaccurate (findings 3 to 6).

## Statistical correctness

- **Joint targeting.** `_regimes` (`tmle.py:4200-4210`) appends
  `RegimeSet.evaluate(self.interventions, data)` as codes 1..K after the learned column, and
  `fold_rules` and the margin stay on column 0. The regime submodel takes the `(n, 2, R)`
  densities with one $\varepsilon$ per column and one targeted $\bar Q^*$, so each column's
  pooled fold-average score is solved. W-c5 checks this (scores about 1e-17; the initial fit and
  the learned-column-only fluctuation leave the known score at 0.022 and 0.050). W-c2 shows
  equality with `TMLE(interventions=[Rule(1{W1>0}), Static(1)])` on the same folds at
  $\max|\varepsilon| = 0.097$.
- **Fold-evaluated contrast.** With $d_v$ fixed given the training rows,
  $(\hat\psi_L - \hat\psi_K) - (\tilde\psi_{0n} - \Psi_K) = V^{-1}\sum_v (P_{n,v} - P_0)(D_{L,v} -
  D_{K,v}) + R_L - R_K + o_P(n^{-1/2})$. This is Theorem 6's argument applied to a vector, and it
  needs no Donsker condition. The reported variance $V^{-2}\sum_v n_v^{-2}\sum_{i\in v}(D_{L,i} -
  D_{K,i})^2$ is the shipped rule applied to the difference, rebuilt longhand at rel 1e-12
  (W-c1). The contrast keeps C3: at an exceptional law, the contrast under-covers as the value
  does. The docs make that condition explicit through "under C1 to C6".
- **Stacked.** I probed this by hand. Each stacked variance equals `influence_variance` of its
  stored curve (contrast 7.415e-4 both ways), and the stored contrast curve is the difference.
  The F1 cross term therefore enters through each column's curve, and linearity carries it.
- **Strata.** Probe: the stratum contrast curve is the stratum difference to 4e-16, and its
  variance is $\sum d^2/n^2$ of that curve, the stored-curve convention.
- **Repeats.** `mean_over_splits` averages the point and the curve, then applies the split's
  variance rule to the mean curve. The mean is linear, so the contrast curve is the difference of
  the mean curves (W-c3). A known regime's mean over splits targets the fixed $\Psi_K$, which is
  valid. The mean versus median contract is stated and tested.
- **Data-adaptive rule and Corollary 3 (deviation 6).** The projection argument is sound if
  Corollary 3's term is $-\Pi(D\mid T_g)$. I add two checks. (i) It needs the same $g_v$ in both
  columns of each fold, so that one projection operator acts on both curves. The joint fit
  guarantees this. (ii) With $g_v$ fitted on training rows, the $g$ term of fold $v$ is a
  training-row empirical term. Averaged over folds it is $(P_n - P_0)\Pi(D\mid T_g) + o_P$ for
  folds of comparable size, so the $D - \Pi D$ form survives cross-fitting. The implementer could
  not read Corollary 3's printed $D_g$. I could not either: `pmc.ncbi.nlm.nih.gov` does not resolve
  from this session, and `X11-source-reads.md` records only "Corollary 3 adds $D_g$ with
  estimated $g$". The docs (`point-treatment-tmle.md:1708-1715`) and `evidence.md:181` are
  correctly conditional and do not overclaim. The registry text does (finding 2).

## Findings

### 1. should-fix: the default contrast fit raises, so the redirection remedies do not run as written (deviation 4)

**Location:** `src/cleverly/estimators/tmle.py:1874-1876`; `src/cleverly/interventions/learned.py:1325-1369`,
`:1539`, `:1552`; `docs/user-guide/estimands.md:286`.

**Problem:** `simultaneous` defaults to True, so
`TMLE(learned_rule=LearnedRule(), interventions=[Static(1)])` raises `LEARNED_RULE_BAND_REFUSAL`
(probed). The arm-estimand remedy ("interventions=[Static(1)] ... with estimands=None") and the
`ey_regime` redirection ("estimands=None for all three") both lead to that call, and it raises.
`test_the_static_arm_remedy_fits_the_contrast` passes only because `support.fit` sets
`simultaneous=False`. The user guide has to carry `simultaneous=False` without saying why. The
fit refusal also leaves a gap: `cleverly.inference.simultaneous_bands(result.estimates)` builds a
band over the same estimates with no refusal (probed).

**Fix (recommended):** follow the Student t precedent at `tmle.py:2234-2245`, not the repeats
precedent. On a fit with known regimes, skip the band and print a summary note naming X11 (c2).
Make `simultaneous_bands()` refuse estimates whose stem is `ate_learned_rule` or
`ey_known_regime`, as it refuses t-reference estimates (`inference/multiplier.py:147`), because a
direct call is an explicit request. Then drop `simultaneous=False` from the user guide and the
docstring sentence "Such a fit refuses `simultaneous=True`" (`tmle.py:767`). The repeats
precedent raises because the band would be wrong for a median-combined fit. Here the band is an
add-on that the default turns on, the same case as the t reference. **Alternative:** keep the
raise, append `simultaneous=False` to both remedies, and run each remedy with the constructor's
defaults in `test_learned_rule_refusals.py`.

### 2. should-fix: the contrast identification states the Corollary 3 conservative claim unconditionally

**Location:** `src/cleverly/targets/builtin.py:210-215`.

**Problem:** `_LEARNED_RULE_CONTRAST_ID.dr_condition` reads "on Corollary 3's route ... the
contrast's variance from D_L - D_K is conservative", with no condition. The docs say "the
conservative claim on that route is not made here". The registry text is public
(`TARGETS["ate_learned_rule"].identification.dr_condition`, probed). Through
`_bound_dr_condition`, it also becomes the study record once a method-layer spelling exists.

**Fix:** "... on Corollary 3's route, if its D_g term is the projection of D_j on the mechanism's
tangent space, the contrast's variance from D_L - D_K would be conservative; that form is not
checked (X11 (c))". Alternatively, drop the clause until the study reads Corollary 3.

### 3. should-fix: the band's refusal reason is wrong in the refusal index

**Location:** `docs/technical-reference/scope-and-refusals.md:100`.

**Problem:** The row lists "the simultaneous band of a learned rule with known regimes" under
`implementation_gap`. `LEARNED_RULE_BAND_REFUSAL` is `RefusalReason.INFERENCE_GAP`
(`learned.py:1325-1326`).

**Fix:** Move the band to its own row with `inference_gap`, or say "(the band: `inference_gap`)"
in this row. If finding 1's skip is adopted, describe the skip instead.

### 4. should-fix: the experimental reason names the wrong qualifier

**Location:** `src/cleverly/_summary/vocabulary.py:440`.

**Problem:** A contrast fit's full summary says "The nearest validated kind of fit differs in
strata or a known treatment mechanism" (probed). The difference is `known_regimes`. The text was
already stale for `unequal_clusters` and `rule_learner_*`, but G makes every contrast fit print
it.

**Fix:** Name the differing qualifiers. Use a small map from qualifier to plain words ("known
regimes compared with the learned rule", "clusters of unequal size", "a rule learner", ...) and
join the ones that differ. Add a summary test on a contrast fit.

### 5. should-fix: `retarget` silently returns nothing for a contrast target on a fit without known regimes

**Location:** `src/cleverly/estimators/tmle.py:4543` (the `retarget` path), compared with
`learned.py:_contrast_refusal`.

**Problem:** `support.fit().estimator.retarget(data, nuisance, estimands=("ate_learned_rule",))`
returns an empty estimate mapping with no error (probed). The constructor refuses the same request
with `INVALID_DECLARATION`. A retargeting consumer then gets "no estimate" in place of a refusal.

**Fix:** In `retarget` on a learned-rule fit, raise the `_contrast_refusal` text when a contrast
target is asked for and `interventions=` is empty. Add one test.

### 6. should-fix: the composition-order docstring still describes the old row 2

**Location:** `src/cleverly/interventions/learned.py:1759`.

**Problem:** It reads "another axis keyword, `reference=`, arm estimands | X11 (c)".

**Fix:** "another axis keyword (X11 (c2)); an arm estimand or `ey_regime` (a redirection); a
contrast declaration the fit cannot report | X11 (c2), none". Mention the band in the paragraph
after the table, since it is raised later, in the preflight.

### 7. note: the repeats note says every row has a split-dependent target

**Location:** `src/cleverly/_summary/vocabulary.py:571-576`.

"Each split learns its own treatment rules, so each split has its own target" is false for an
`ey_known_regime` row, whose target is the fixed $\Psi_K$. Add "(a known regime's target is the
same in every split)" when the fit has known regimes.

### 8. note: the band refusal also covers the shipped stratified learned-rule band

**Location:** `src/cleverly/interventions/learned.py:1369`.

`strata and count` refuses `interventions=[...]` with `estimands=["ey_learned_rule"]` and strata
(probed). The estimates are then exactly those of the shipped stratified learned-rule fit, whose
band runs. It is harmless and explicit, but count only `CONTRAST_TARGETS` beside strata, or let
finding 1 remove the issue.

### 9. note: witness gaps (nonzero-witness rule)

- The constructor's `ey_regime` / `ate_regime` `API_REDIRECTION` (`learned.py:1530-1541`) has no
  test. Add `({"estimands": ("ey_regime",)}, "ey_known_regime")` to the row-2 parametrization.
- `_learned_rule_stratum` (`refute.py:1459-1474`) now matches a known-regime stratum alias, but
  no test reads a known-regime stratum placebo null. On `law_frame(400, 0)` both W2 strata have
  outcome mean 0.535, so a probe there cannot see the defect. Use the strata law of
  `test_learned_rule_strata.py` (stratum means differ by more than 0.2) and assert the null of
  `ey_known_regime[...][S=...]` is its stratum mean and that of `ate_learned_rule[...][S=...]` is 0.
- The stratum and weighted contrasts check the point only. Add the curve-difference and variance
  identities, which hold to 1e-15 by probe.
- The placebo run (`n_replicates=3`, threshold 0.1) is a smoke check. `_placebo_null` carries
  the witness, and that is acceptable.

### 10. note: W-c4's mutation (deviation 7)

Rolling $D_K$ by one row is a power check that the W-c1 identity can see pairing, not a library
mutation. That is acceptable: W-c1 holds at rel 1e-12, so the realistic defect the implementer
measured (a known column from another split, SE +1.8%) fails W-c1 already. I agree with not
committing the weak cross-split control. Say in the W-c4 docstring that W-c1 is the witness for
cross-split pairing.

### 11. note: row 2 wording

**Location:** `docs/technical-reference/point-treatment-tmle.md:1760`.

"The others are declaration errors": the arm estimand and `ey_regime` are `api_redirection`, and
only `_contrast_refusal` gives `invalid_declaration`. Say "redirections or declaration errors".

### 12. note: the user-guide paragraph

**Location:** `docs/user-guide/estimands.md:285-292`.

This page's reader is a data scientist. "Jointly normal", "on the same folds" and "fit the
estimator directly" need plain words. For example: "the interval of the difference uses the
correlation between the two estimates, measured on the same rows". Name what "directly" means
(the `TMLE` estimator rather than `CausalStudy`, which has no spelling for this yet). If
finding 1 is not adopted, say why `simultaneous=False` is there.

### 13. note: summary content of a contrast fit

The Method details line describes only the learned rule. The Assumptions block of a contrast fit
is empty, because the `omitted_confounding()` pointer drops when one estimate (the contrast)
refuses the bound. A line naming the known regimes, and a pointer that says the values can be
bounded, would help. This is not required for G.

## Deviations

1. **Names** `ey_known_regime`, `ate_learned_rule`, with `ey_regime`/`ate_regime` redirected:
   agree. The `ate_` stem follows the package's difference convention, and the
   `[A vs B]` order matches the regime fit's subtrahend semantics.
2. **Contrast set:** agree. A known `reference=` refuses, and the remedy names the regime fit.
   Optionally, add to the message that the default already reports the rule minus that regime.
3. **Learned value always first:** agree. The record and every contrast read it.
4. **Band raised:** see finding 1. I recommend a skip with a summary note, plus a refusal in
   `simultaneous_bands()` itself.
5. **Method layer not extended:** agree. Nothing can request it, and the user guide says so.
6. **Corollary 3:** agree with the conditional docs. Fix the registry text (finding 2).
7. **W-c4 mutation:** agree (finding 10).
8. **Known-value bound runs, the stacked/strata/repeats refusals are kept:** agree. W-c2 pins the
   known-regime bound to the regime fit's bound (rel 1e-10), and the contrast bound refuses with
   (n2).

## Other checks that passed

- **Support key** (`_support.py:690-694`): `known_regimes` is added only when `learned_rule` and
  `interventions` are both set, so regime fits and lone learned-rule fits keep their keys. The
  test asserts that a lone fit reads "supported" with no qualifier, and a contrast fit reads
  experimental with `row is None` under both reports, fold targeting, clusters and in sample.
  The implementer's mutation (no qualifier) failed 7 tests.
- **Omitted-variable bound:** `_combined_rule_regimes` now copies every column and overwrites
  column 0 with the averaged rule, so the known columns keep their densities. The contrast
  refuses by stem before the axis lookup.
- **Placebo null:** a contrast reads 0. That is the right null: under the placebo law,
  $E[Y^d] = E[Y]$ for every rule, learned or fixed, so $\tilde\psi_{0n} - \Psi_K = 0$ exactly.
  Levels read $E[Y]$, or the stratum mean for a stratum alias, and a stratum contrast alias reads
  0 through `parameter_stem` (probed).
- **Frozen-rule replay:** it copies the estimator, keeps `interventions=` and reproduces all
  three estimates (tested).
- **Refusals:** `policies=`/`incremental=`/`msm=` give (c2) with a runnable remedy. A name clash,
  an unknown `reference=`, and a lone `reference=` or contrast target each give
  `INVALID_DECLARATION` with a remedy that runs. `id=` with `repeats=2` keeps row 9 before any
  learner.

## Tests run

All runs with `PYTHONPATH=src:. pytest -q -n 4 -p no:cacheprovider` at 2a29825:

- `tests/unit/test_learned_rule_contrast.py` and `test_learned_rule_refusals.py`: 138 passed
  (9.6 s).
- `tests/unit/test_learned_rule*.py`, `test_support_key.py`, `test_support_rows.py`,
  `test_refute_learned_rule.py` and `test_simulated_confounding_learned_rule.py`: 1,213 passed
  (4 min 34 s).
- `test_capability_row_sweep.py -k learned`: 11 passed.
- Scratch probes (not committed), each on `_learned_rule_support` laws:
  - the default-constructor fit;
  - the arm remedy;
  - stacked variances against `influence_variance`;
  - stratum curves, variances and placebo nulls;
  - `reference=` with two known regimes;
  - `estimands="all"`;
  - strata with one estimand and a band;
  - the summary under repeats and in full;
  - `TARGETS[...].dr_condition`;
  - a direct `simultaneous_bands()` call;
  - `retarget` with each new target, with and without known regimes;
  - the `ey_regime` redirection.

I did not run the full suite, the full sweep, `nox -s docs` or `tests.prose`.

## Open questions for the study design

1. **Corollary 3's $D_g$.** Read the printed Corollary 3 (PMC4517487, or a local PDF; the host
   must be allowed in the session's network settings) before declaring. If the term is
   $-\Pi(D^*\mid T_g)$, gate the `misspecified_limit` cell against `Static(1)`. Also make the
   docs sentence and the registry text (finding 2) unconditional. Until it is read, the cell
   reports, with the reason "Corollary 3's $D_g$ form not read". If the form differs, use the
   reason "differs". The study must fit both columns with the same $g_v$, which the engine does,
   because the linearity step relies on it.
2. **Rows and reports.** Declare rows with the `known_regimes` qualifier for both
   `fold_evaluated` and `stacked`. Both reports are admitted under the same qualifier, and the
   stacked variance carries the F1 cross term through each curve, which deserves its own
   coverage. Make the fold-evaluated cells the primary gated rows. Run the stacked report on the
   same draws, which costs only the targeting step since the nuisances are shared. A row labels
   every estimate of a fit, so the rows must cover `ey_learned_rule`, `ey_known_regime` and
   `ate_learned_rule`: gate all three on the same replications. Otherwise the values beside a
   contrast read "supported" with no measurement of their own in this configuration.
3. **Band default.** Skip with a summary note, and refuse in `simultaneous_bands()` (finding 1).
   If Eric prefers the raise, fix the remedies.
4. **Invalid inference control $|se_L - se_K|$.** At 11.7 times too small on the unit law,
   coverage should be near 0.1 to 0.3. Run a 200-replication pilot at the study law and
   n = 2,000. Then declare a must-fail threshold well above the pilot's coverage (for example,
   coverage below 0.80), with the pilot's value recorded. Keep the independent SE as a
   diagnostic expected to over-cover (2.3 times too wide here).
5. **Truth.** Per replication, the truth is the refit fold-rule truth (`learned_rule_truth`,
   column 0) minus $\Psi_{Static(a)} = E[\bar Q_0(a, W)]$. On the `non_exceptional` law the
   second term is a one-dimensional quadrature over $W_1 \sim U(-1, 1)$, averaged over $W_2$. Add
   it as a tested helper next to `learned_rule_truth`, with a Monte Carlo cross-check. The known
   value's truth is the fixed $\Psi_K$.
6. **`Static(0)` cell.** Agree. The rule treats about 55% ($W_1 > -0.1$), so the contrast is far
   from degenerate. As a nonzero witness, record both true contrasts in the declaration (rule
   minus `Static(1)` is small, rule minus `Static(0)` is larger) so the cells are seen to differ.
   An optional third cell where the rule is close to `Static(1)` would probe a near-degenerate
   contrast variance. It is not needed for G.
