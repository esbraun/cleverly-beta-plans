# Fix-3 PR 3 implementation review (default flips, audit, docs)

Branch `origin/claude/fix3-pr3`, head `b04e7d83`, diff `origin/main...origin/claude/fix3-pr3`
(merge-base includes PR 2 #637). Plan `plan.md` rev 6 (sections 7 items 7-8, 9.2-9.10), notes
`pr3-notes.md`, design review `pr3-review.md`, draft body `pr3-body.md`. Read-only worktree;
no code edited.

**Totals: 1 blocker, 4 major, 9 minor, 4 nit.**

Checks run (4 workers, BLAS threads 1, `PYTHONPATH=<worktree>/src:.`):
`test_asymmetric_intervals`, `test_asymmetric_default`, `test_asymmetric_audit`,
`test_small_sample_scale`, `test_rule_widened_interval`, `test_support_label`,
`test_summary_contract`, `test_shared_oat_replay`, `test_plotting_zipper`,
`test_outcome_adaptive_per_arm`, `test_contrast_conveniences`: **3,590 passed**. Spot probes
(scratch scripts, not committed) of the inverted test, the far-null statistic, a hand-built
bounded gaussian estimate, `working_model_means` on a lognormal-error linear MSM, and an
outcome-family classification of the screen's `refits` groups; results quoted below.

## Answers to the five questions

### 1. Scope of the continuous flip

**The scope is the plan's, and the evidence supports the flip; it does not support every claim
the docs could be read to make.** Plan 9.3 defines the rule for "an unclustered estimate with
`outcome_family == "gaussian"`", 9.9 names `msm.py` and `effect_curves.py` ("per-level df and
acceleration from `phi' IC` on a gaussian fit"), and 9.5 carries `identity_msm_v2_w` as a
reported no-harm coefficient. So the coefficients, level means and effect-curve rows are inside
rev 6, not scope creep.

What was measured: gated cells are stratified in-sample TMLE level means and stratum ATEs
(C1 `ey1`/`ate`, C2 `ey1`, the owner cells H2 and lognormal06 `ey1`) plus the C3 width clause;
reported are one identity-MSM coefficient (`identity_msm_v2_w`: coverage 0.9508, tails 108/89,
width ratio 1.020) and Student-t, lognormal-1.2 and H2 side cells. Unmeasured: IPTW, ATMLE, the
g-formula, SNMM coefficients, LTMLE continuous regimens, effect-curve rows, score-assessment
calibration coefficients.

Why narrowing is not needed: the skew-widened interval contains the capped-t interval, which
contains the old normal interval, on every sample (`max(t, t +- aK) >= t >= z`). The flip
therefore cannot lower coverage of any estimate anywhere; off the registered laws its only
consequences are width and the per-tail claim. Under CLAUDE.md ("missing fundamental theory
blocks only the claim it affects"), the missing per-tail evidence for coefficients and other
estimators blocks the per-tail claim for them, not the default. One extra theory caveat the
docs should carry: `K = 2z^2 + 1` is the studentized-mean polynomial; for a Z-estimator
coefficient the SE-coupling term of the expansion differs, which is another reason the per-tail
statement is confined to what was measured. Fix in minor m4 (scope sentence), not by narrowing.
Narrowing would also not shrink item 2: most flagged continuous rows are TMLE means and ATEs.

### 2. The unscreened studies

**Not acceptable as is.** The fast tier "recompute[s] every published verdict and negative
control from committed study artifacts. They do not refit" (`docs/development/testing-strategy.md:15-16`).
The verdict recomputations read the committed `covered`, `ci_lower`, `ci_upper` and `rejected`
columns, which were written under the identity or normal interval, never the shipped one. CI
therefore stays green while those verdicts, and the grid and support rows that cite them,
describe an interval the package no longer ships. The repository's rule for an inference-path
change is "regenerate every registered row that evaluates the path" (testing-strategy.md, Choose
affected studies), and plan rev 6 9.8 put the continuous refits inside PR 3's audit ("rev 4's
audit of continuous refits ... `R_a` = 20 or 100 ... A study is neutral or moved as rev 4
states. Cost: ... about 5 to 30 for refits"). The implementation stopped at the screen. The gap
has two parts:

- **123 `refits` studies (skew-t).** The screen's own superset includes binary, clustered,
  ratio and survival rows that never take the skew-t. A classification probe over the flagged
  groups (truth or estimate outside the unit range = certainly not a binary mean) finds 64 of the
  123 studies with at least one such group (an over-count: it also catches ratios and some
  survival rows) and 59 whose flagged groups all lie in the unit range (mostly binary). Most flips
  appear only at factor 1.25 (836 of 913 flagged groups); 24 groups flip at 1.02 or 1.05, and the
  realistic factor at these n is about 1.01-1.06 (`t` at 30 df is 1.04 z, `|a|K` about 0.05-0.1 at
  `a` 0.005-0.01). So the expected outcome is "few or no moved studies", but nothing measures it.
- **381 unpaired differences in 55 studies (MOVER).** Unlike the skew-t, MOVER is not a superset of
  the identity interval: it narrows one side (on `ho_sparse_treat_ate`, 79 fits MOVER misses that
  identity covers). The symmetric widening screen cannot bound it, and 11 of those 55 studies are
  labelled `neutral` (major M1).

**Recommendation (concrete).** Option A, before opening:

1. **Scope refit, about 1-4 CPU-hours, about half a day to write.** Reuse `band_rerun.py`'s
   capture (swap `replication.fit_properties` for the recorder to get each study's keys and
   committed seeds) and `fit_replicates`, and refit **replicate 0 of every property key and
   primary scenario** of the 123 + 55 studies at head. Record, for each estimand, `interval_scale`,
   `effective_df`, `acceleration`, and the components' `psi`/`std_error` if `mover`. Hold
   `estimate` and `std_error` to the committed row as a replay check (band_rerun's tolerance).
   Every group whose estimand is neither `skew_t` nor `mover` is neutral by construction and leaves
   the list. One fit per key is a few thousand fits; parametric keys cost 0.02-0.3 s, the
   flexible-learner and C-TMLE studies up to about a minute.
2. **Plan 9.8 `R_a` refits for what remains, the plan's 5-30 CPU-hours.** 20 replicates per
   remaining group (100 where rev 4 says so). Skew-t: the smallest df and the 99% quantile of
   `|a| K` give `B` and the neutral/moved call. MOVER: from the same refits, the 99% quantile of
   each side's MOVER-minus-identity endpoint shift in SE units, applied as a per-side
   narrowing-and-widening screen of the committed rows (both directions, so a coverage floor can
   move).
3. **Moved studies:** a targeted rerun that also writes `effective_df`, `acceleration` and the
   arm rows, so their verdicts recompute exactly from then on, or a complete rerun. Publish under
   the original acceptance rules. Commit the scope and `R_a` records beside
   `asymmetric-audit-screen.csv`, and make `test_asymmetric_audit.py` fail on any study still in
   `refits`.

Option B, if Eric wants a PR sooner: split. PR 3a ships MOVER after step 1 and step 2 for the 55
studies with unpaired differences (MOVER's paired screen already shows no flip). PR 3b ships the
skew-t default after steps 1-3 for the continuous groups; the library functions stay public in
3a. Shipping both with "refit driver as follow-up" is the option I would not take.

### 3. Correctness

The library code is right on the paths I checked. Details:

- **Skew-t** (`delta.py:skew_widened_ci`, `influence.py:1339-1418`): the hull formula, the cap
  `max(nu, 5)`, `K` at the requested `alpha`, and the margin added after the widening all match
  9.3. `working_model_means` on a lognormal-error linear MSM gives level 0 equal to the
  intercept's own `ci` to the last digit, with asymmetric half-widths (0.258/0.277) at every level.
- **MOVER** (`influence.py:1306-1337`, `with_components`): curve identity checked before
  components are recorded, so the implied correlation is exact. An arm that is withheld, out of
  range, or has a nonpositive variance falls back to identity, and the difference already inherits
  PR 2's status (`T30`). The arms' own stopping-rule margin is dropped and the difference's
  `|score|` is added on the reported scale, which the rule-widened tests pin (composes with Fix-8).
- **Inversion** (`influence.py:1420-1468`): at `null = ci` limits it returns p = 0.0500000000003.
  It gives p = 1 at the estimate and `nan` for a `nan` null. The limits grow monotonically in the
  level for skew-t; for MOVER, monotonicity holds below `r` of about 0.87, and the docs say so.
  Taking the largest grid `alpha` inside keeps "p < alpha means outside" on the grid when the
  limits are not monotone.
- **Status composition:** unreported statuses return `nan` first, `_asymmetric_interval` runs
  before the logit branch, and clustered or t-reference estimates keep their reference. The bands
  are untouched; `b04e7d83` reads the plug-in test body for the band evidence's deviation, as every
  other scale reads `plugin_std_error`.
- **Witnesses:** T26-T33 are present, with the sign, two-sided-shift, no-widening, drop-`r` and
  swap mutations rejected, and both study witnesses failed their tail clause (`mover_swap` 474
  above, `sign_flip` 221 below, against a pass ceiling of 193). Missing: any witness for the MSM
  and effect-curve paths (major M3). Defects found: the ordering mismatch m5, the statistic
  saturation m7.

### 4. Shared-test edits

All are needed: each pinned a PR 2 identity or normal interval that this PR deliberately
replaced. None games a validation test, since none touches a study verdict, margin or clause. One
weakens a pin (m6), and two are weaker than they need to be (m8, n1).

| test | needed | gaming? | note |
| --- | --- | --- | --- |
| `test_summary_contract.py:232-256` width | yes: the df column makes the all-experimental SNMM fixture's narrowest layout 82 | no; it lets a table pass 78 only when its unbreakable cells force it, and the renderer must still reach that minimum | n1 |
| `test_support_label.py` golden copy | yes | no: golden `psi` and SE stay pinned at rel 1e-10, and the reread must contain the golden normal interval | m6: the p-value is now read from the fit itself (`:126`), so it is unpinned |
| `test_shared_oat_replay.py` | yes | no: shipped limits checked against MOVER on committed rows, committed limits still against identity | arm rows matched by nearest estimate, then asserted at 1e-10, so a wrong match fails loudly |
| `test_plotting_zipper.py:119-149` | yes | no | m8: replicates 2-4 only checked for containment |
| `test_rule_widened_interval`, `test_small_sample_*`, `test_contrast_conveniences`, `test_outcome_adaptive_per_arm`, `_inference_status_support`, golden warnings, tutorial callbacks | yes | no: each now checks against an independently built MOVER or skew-t, or a re-executed printed number | |
| `clause-bindings.csv` + `affine+affine+se/<f>` | yes: no existing kind binds the owner cells' light-side tail clause | no: a binding shows that a declared clause can decide alone and changes no verdict | n2 |

### 5. Owner closures and docs

The closures meet the 9.6 conditions:

- `ho_sparse_treat_ate`: the gated row passes (lower leg CI lower 0.9439, tails 121/45) and the
  paired gain over identity is 194 against 79, lower bound 0.635 > 1/2.
- `ho_hurdle_ey1`: the row passes (0.9354, tails 146/56) and the gain is 75 against 0, lower bound
  0.932.
- `lognormal06_ey1`: the row passes (0.9311, tails 175/37) and the gain is 41 against 0, lower
  bound 0.879.
- No falsifier fired. The MOVER-against-identity lower bound is 0.259 < 1/2, and the C3 widths are
  1.028 and 1.023 < 1.08.

Moving the refuted small-sample-wald cells to `F3-normal-reference` as the standing record of
the replaced interval follows PR 2's precedent. The docs have the accuracy problems listed under
M2 and m1-m4, m9.

## Findings

### Blocker

**B1. The default ships with its registered-study audit unfinished.** See answer 2.
`tests/canonical/asymmetric-audit-screen.csv` holds 123 `refits` rows, and 381 unpaired MOVER
differences in 55 studies are not recomputed. The fast tier cannot see this because it reads
committed interval columns. This contradicts plan 9.8 and testing-strategy.md, which require an
inference-path change to settle every registered row that evaluates the path. **Fix:** Option A
steps 1-3, or the Option B split.

### Major

**M1. The screen calls a study `neutral` while its MOVER differences are unscreened**
(`tests/studies/evidence/asymmetric_audit.py:471-515`).

- `unpaired` is computed but never enters `disposition`, so 11 studies with unpaired differences
  read `neutral`: `adaptive-iptw-pairing`, `band-t-reference`, `band-t-reference-held-out`,
  `default-simultaneous-bands`, `drtmle-foldwise`, `known-node-mechanisms`,
  `known-treatment-mechanism-drtmle`, `multi-arm-mar-drtmle`, `option-patience`,
  `option-stopping-ltmle` and `option-stopping-point`.
- Those groups also go through the symmetric-widening screen, which cannot bound MOVER, because
  MOVER narrows a side.
- **Fix:** make any unpaired group whose estimand takes MOVER at head (from the scope refit)
  force a non-neutral disposition (`refits`). Keep unpaired groups out of `widened`, and add a
  test that a study with unpaired MOVER groups is not `neutral`. Clustered and t-reference
  differences, which keep their interval, may stay neutral with that reason recorded.

**M2. The band section now states a false nesting rule**
(`docs/technical-reference/inference.md:874-882`).

- It says the pointwise interval of a band member is `psi +- 1.96 se` and that the band contains
  it when `c >= 1.96`. For a `skew_t` member the pointwise interval reaches `t + |a|K` standard
  errors on one side, and a `mover` member is asymmetric. A symmetric band with `c` between 1.96
  and `t + |a|K` does not contain the skew-t pointwise interval.
- `effect_curves.py:6` has the same stale "its pointwise interval is Wald".
- **Fix:** rewrite the paragraph and the table: identity-scale bands contain a skew-t member's
  pointwise interval only when `c >= max(t, t + |a|K)`, and contain a MOVER member's only when it
  covers both MOVER half-widths. Otherwise they are not nested, like the logit row. Add a sentence
  where the effect curve exposes both.

**M3. The working-model and effect-curve skew paths have no fast witness**
(`src/cleverly/msm.py:1718-1738`, `src/cleverly/effect_curves.py:320-379`).

- If the `all(... == "skew_t")` gate or `skew_widened()` silently went false, only tutorial
  numbers would notice. This breaks CLAUDE.md's nonzero-witness rule.
- **Fix:** add to `test_asymmetric_default.py`:
  - `working_model_means` level 0 equals `msm[(intercept)].ci` (verified to hold).
  - Each level equals `skew_widened_ci` of `phi' IC` with a nonzero acceleration, and a patched
    no-widening or `-a` is rejected.
  - An effect-curve row equals the same construction, and a binary or clustered fit keeps the
    symmetric half-width.

**M4. The handoff gate was not run on the head.** The fast suite (`pytest -q -n auto --dist
loadgroup`) is unchecked in the body; it ran at `e179a9e6` (4 failures, 3 fixed since) and
`test_method_evidence` ran before `e179a9e6`. **Fix:** run it once on the final head, after B1's
artifacts land, and paste the summary. Also run `nox -s docs` and `python -m tests.prose`, which
the m1-m4 fixes will touch.

### Minor

**m1. The lognormal skewness labels are wrong, and the sixth-moment sentence implies a
falsehood.**

- `exp(N(0, s^2))` has skewness `(e^{s^2} + 2) sqrt(e^{s^2} - 1)`: 2.26 at s = 0.6 and 11.16 at
  s = 1.2 (6.18 is s = 1.0). The labels "2.0" and "6.2" come from PR 1's
  `tests/studies/small_sample_laws.py:12-13` and are repeated in:
  - `docs/technical-reference/inference.md:182,188`
  - `asymmetric-wald-intervals.md:33,102-104,116,129,177,210,212,244`
  - `tests/studies/evidence/descriptions.py:8470,8474,8721,8727`
- `inference.md:187-188` and the evidence page `:244` put "needs a finite sixth moment" next to
  the lognormal limit. A lognormal has every moment. What fails is that the sample skewness of
  very heavy-tailed terms converges slowly.
- **Fix:** relabel the laws as 2.3 and 11.2 (description text only; result-neutral). Reword: "a
  very heavy right tail makes the curve's sample skewness noisy at this stratum size".

**m2. `inference.md:98`, "on a symmetric curve it is the t interval".** That holds only when the
curve's *sample* skewness is 0. On a symmetric law the interval still widens by `|a_hat|K` (C3:
2.7% and 2.2%). **Fix:** "on a curve with zero sample skewness".

**m3. `inference.md:112` generalizes "nearly uncorrelated (r about 0.005)".** Plan 9.2 and review
5 A2: `r = Cov(Q_1, Q_0)` is large when `W` is strongly prognostic, which is exactly where the
non-monotone caveat bites. **Fix:** add "and can be large when the covariates strongly predict
the outcome".

**m4. Scope of the evidence is not stated for coefficients and other estimators** (`inference.md`
paragraph ending "A working-model coefficient, the working model's level means and an
effect-curve row ... take it too"). **Fix:** one sentence. The containment of the t interval
holds for all of them. The tail clause was measured on stratified TMLE level means and stratum
effects, with one identity-MSM coefficient reported. IPTW, ATMLE, the g-formula, SNMM and
effect-curve rows carry only the containment. This is item 1's resolution.

**m5. A hand-built bounded gaussian estimate gets inconsistent scale, interval and test.**

- `interval_scale` checks the logit scale first (`influence.py:1267-1285`), but `_wald_interval`
  and `_plugin_wald_test` check the skew-t first (`:1536`, `:1630`).
- `replace(make_estimate(..., outcome_family="gaussian"), bounds=(0, 1))` reports `range_logit`
  but returns the skew-t interval. Its `wald_test` maps the null through the logit and inverts
  identity-scale limits: p = 1e-15 at `null = psi`, verified.
- Builders cannot reach this (`parameter_bounds` returns `None` for gaussian), but the public
  `replace` can.
- **Fix:** `_skew_reference` returns `None` when `_range_scale()` is not `None` (or when `bounds`
  is set). Add a test.

**m6. The golden p-value is now tautological** (`tests/unit/test_support_label.py:126`). The
golden `to_dict` takes `p_value` from the fit it is compared with. **Fix:** assert
`p_value >= golden normal p`, which containment implies at every level. Better, recompute it by
inverting `skew_widened_ci` at the golden `psi`/SE, the fit's df and its acceleration.

**m7. The statistic saturates at about 8.03.** At the 1e-15 floor `Phi^-1(1 - p/2)` = 8.03. An
estimate 394 SEs from the null reports statistic 8.03 (probe), where the symmetric test reported
394. **Fix:** say so in the `WaldTest` docstring and `inference.md`'s inversion paragraph. The band
deviation in `simultaneous.py` is unaffected because band critical values are below 8.

**m8. `test_plotting_zipper.py:141-149` refits replicate 0 only.** Replicates 1-3 are checked
only for containment, which a percentile interval wider than Wald would also pass. **Fix:** refit
all four (n = 150, 20 bootstraps each, cheap), or compare each record with its `plugin_interval`
rebuilt from the record's seed.

**m9. Two exception lists are incomplete or ambiguous.** `inference.md`'s list of differences that
keep identity omits survival risk differences (`survival/result.py:300-312`: no components, a
documented deviation in the notes). "`IPTW` and `ATMLE` attach none, so their intervals stay on
the identity scale" (`inference.md:118`) now reads as if their continuous estimates were not
skew-t. **Fix:** add the survival case, and qualify the IPTW/ATMLE sentence with "for a binary
outcome".

### Nit

**n1.** `test_summary_contract.py:237` `_narrowest` is a principled exemption. Pin the fixtures
that use it (today the in-sample SNMM case), so that a new table which can only print past 78 is
noticed rather than silently allowed.

**n2.** `affine+affine+se/<f>` was added after the run for a declared clause. That is fine, since
bindings change no verdict, but the evidence page's clause-binding note should say it was added
after the run and why.

**n3.** `implied_correlation` still clips silently (pr3-review n4, deferred). With
`with_components` enforcing the curve identity it cannot clip on shipped estimates. A comment at
the clip saying so would close it.

**n4.** The PR body's "the `refits` rows are not moved verdicts" is true but reads as a
resolution. After B1 it should report the scope-refit and `R_a` outcome instead.

## Open PR: after fixes

Required before opening: B1, by Option A, or Option B with the split stated in the body. Also
M1-M4 and m1-m6. The rest can ride along.

## Remediation (Option A)

Branch `claude/fix3-pr3`, from `b04e7d83`. Commits: `ce4d16c6` (B1, M1), `e22b9a71` (m5, M3,
m7, n3), `340e84d1` (M2, m1-m4, m9, n2), `9627d0c1` (m6, m8, n1), `a4a8a15c` (the screen
rewritten under the new disposition rule: 134 studies `refits`, 13 `neutral`, 2 `current`; the 11 studies M1 named moved from `neutral` to `refits`). Runner brief: `runner-brief-refit-audit.md` (local Study queue machine, commit `a4a8a15c`).

| finding | outcome |
| --- | --- |
| B1 | **Built; the run is the runner's.** `tests/studies/evidence/asymmetric_refit.py`: the scope stage captures each target study's keys and committed seeds without a fit (`band_rerun.capture` for properties, `fit_primary` swapped for a recorder for the primary loop), refits replicate 0 of every property cell and primary scenario, and logs every interval or test the package forms (`ParameterEstimate._wald_interval`, `_plugin_wald_test`, and `skew_widened_ci` for the model-mean and curve paths) with scale, df, acceleration, MOVER arms and correlation, shipped and normal limits. Rows are matched to logged estimates by estimate and SE (`own` when the study forms its own interval), and estimate and SE are replayed against the committed row at 1e-9 (`ok` / `mismatch` / `absent`). The `refits` stage refits replicates 0-19 of each group taking `mover` or `skew_t` that the screen does not recompute exactly. The screen (`asymmetric_audit.side_bounds`, `bound_flips`) turns each side's shipped/normal half-width ratio into a range (0.01 and 0.99 quantiles, spread inflated by c = 1.5, always containing 1) and re-judges every committed verdict at the four corners (narrow/wide on each side) with the study's own rule; a flip makes the study `moved` (listed for a targeted rerun), none makes it `neutral`, missing or mismatched records keep it `refits`. A remaining group whose committed interval is not the normal one is `unbounded` (moved). `test_no_study_awaits_its_refits` fails while any study reads `refits`: it fails now, by design, until the runner commits `tests/canonical/asymmetric-refit/`. Smoke (4 cores): scope 10-13 s wall per study; R_a 24, 300 and 580 CPU-s for `canonical-stratified-msm-identity`, `canonical-stratified-tmle`, `canonical-tmle`; every row replayed; all three read `neutral` from their records. Expected: scope 2-5 CPU-hours, R_a about 25 (10-60). |
| M1 | Fixed. Unpaired differences leave the widening screen, and `_disposition` keeps a study with one at `refits` until its records settle it (both directions judged by the bound). Tests: the committed screen has no neutral study with an unpaired difference and no settled scope; a synthetic narrowing side flips the coverage floor at the narrow corner and not at the widening corners. |
| M2 | Fixed. `inference.md` band section: the band contains a member's own `ci` exactly when `c` reaches its pointwise critical value on each side; table rows for identity/log members, `skew_t` members (`c >= t + |a|K`), `mover` members (both half-widths), and logit bands; the effect curve sentence. `effect_curves.py` module docstring updated. |
| M3 | Fixed in `test_asymmetric_default.py`: working-model means (level 0 equals `msm[(intercept)].ci`; each level equals a hand-built `skew_widened_ci` of `phi' IC` with |a| > 0.005 and asymmetric half-widths); effect-curve rows the same; mutation controls (no widening, `-a`, gate off) rejected on both paths; a binary curve keeps symmetric half-widths. |
| M4 | Not run here, as instructed (separate run on the final head). Targeted checks below. |
| m1 | Fixed: 2.3 and 11.2 at the source (`small_sample_laws.py:12-13`) and in `inference.md`, both evidence pages, `descriptions.py`, `roadmap.md` and `fix3_postrun/run.py`; the sixth-moment sentences reworded ("a very heavy right tail makes the curve's sample skewness noisy at this stratum size"). No committed artifact changes. `small_sample_laws.py` is recorded in two manifests' Python module hashes, which no test gates, and `provenance-revisions.md`'s gated table reads only `reference_sha256` (a row for a Python module would fail its stale-row check), so the docstring-only edit is declared in the commit message, not the ledger. |
| m2 | Fixed: "on a curve whose sample skewness is zero", with the C3 widening. |
| m3 | Fixed: "and r can be large when the covariates strongly predict the outcome". |
| m4 | Fixed: a paragraph on what the evidence covers per target (containment everywhere; tail clause on stratified TMLE means and stratum effects plus one identity-MSM coefficient; K is the studentized-mean polynomial; IPTW, ATMLE, g-formula, SNMM and effect-curve rows carry containment only). |
| m5 | Fixed: `_skew_reference` returns `None` when `_range_scale()` applies, so scale, interval and test agree. Test plus a source-mutation control. |
| m6 | Fixed: the golden p-value is recomputed by inverting `skew_widened_ci` at the golden psi/SE (all five sit at the 1e-15 floor, the pinned number) with `p >= golden normal p`, and pinned where informative: at the golden normal lower limit the fit's test equals the inversion of the golden numbers (rel 1e-8) and is at least 0.05. |
| m7 | Documented in the `WaldTest` docstring and `inference.md` (cap about 8.03; read the p-value far from the null). |
| m8 | Fixed: all four replicates refitted from their seeds. |
| m9 | Fixed: survival risk differences added to the identity list; IPTW/ATMLE sentence qualified "for a binary outcome". |
| n1 | Fixed: `WIDER_THAN_WIDTH` declares the two in-sample SNMM fixtures (narrowest 85); any other table past 78 fails. |
| n2 | Fixed: the evidence page says the binding kind was added after the run and why. |
| n3 | Fixed: comment at the clip. |
| n4 | `pr3-body.md` now describes the audit and carries a placeholder for its outcome, to fill from the runner's report. |

Checks (4 workers, BLAS threads 1): targeted unit files (asymmetric intervals/default/audit/design,
small-sample scale and design, rule-widened, support label, summary contract, shared OAT replay,
zipper, outcome-adaptive per arm, contrast conveniences, fix3 postrun reading, study provenance,
documentation links): 8,569 passed; `test_method_evidence` / prose / framework subset: 168 passed;
`test_asymmetric_audit.py`: all pass except `test_no_study_awaits_its_refits` (134 studies await
the runner). `ruff format`, `ruff check .`, `mypy src` clean; `sphinx-build -W --keep-going`
clean; `python -m tests.prose` ledger unchanged.
