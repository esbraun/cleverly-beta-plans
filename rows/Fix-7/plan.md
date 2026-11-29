# Fix-7 study-design faults: plan

Rev 1, 2026-11-29. Code at cleverly-tmle main `305c37c`.

Fix-7 holds five red-cell owners whose cells are red because of how their study was sized or
declared, not because of a defect in `cleverly`: `F1-power-design`, `RM18-ordinary-weighted`,
`RM18-boundary` (the `lmtp` SE convention only), `X82-short-study-sanity` and
`adaptive-iptw-composite-l3`. The TRACKER said each would be re-declared "at the study's next
regeneration". No open row regenerates any of these studies (checked 2026-11-29: X81's plan
section 5 leaves `adaptive-iptw` alone; no other row names them), so waiting leaves 21 published
red cells with no end date. This plan re-declares each design and regenerates each study on its
own, one cleverly-tmle PR per part.

## 0. Sources read

No new theory is used. Every rule below is a repository rule.

| source | locator | what it gives |
| --- | --- | --- |
| `guide/studies.md` | "Sizing", "Design rules", "Red cells" | power cells reach the floor before declaration; calibration families sized family-wise; primaries at 1,000 or more; "Influence-curve centring must match the comparator"; no gaming |
| cleverly-tmle `docs/development/testing-strategy.md` | "Targeted reruns" | a targeted rerun needs a fixed design (sizes preserved), so every part here is a complete rerun |
| cleverly-tmle `docs/roadmap.md` | lines 50, 589, 591, 606, 625, 626 | each owner's reading and its closing condition |
| `tests/diagnostics/rm18_ordinary_weighted/ow-c-reading.csv` | OW-C | `b_inf` = -0.022051, fresh SD 0.064628 (99% 0.0623 to 0.0669), `p_1200` = 0.7188 |
| `tests/diagnostics/rm18_boundary/bd-p1-comparisons.csv`, `bd-p2-comparisons.csv`, `pilot.csv` | BD-P1, BD-P2 | native (uncentred) `lmtp` SE: coverage-difference bounds -0.0345 / -0.0337 at 19,892 draws, inconclusive; Hájek (centred) SE: -0.0020 / -0.0049, equivalent; `cleverly` rows calibrated (SE ratio 0.99 to 1.00) |
| commit `69de6f8` (GitHub) | message and diff | the control precedent: a weakened control is re-declared with an exact-law design test and a partner mutation, positives unmoved, no margin changed |

## 1. Scope

Five parts, each a complete rerun under a declaration committed before its run. No margin, floor,
band or reading rule moves in any part. A part closes its owner when the re-declared cells pass;
if a re-declared cell is red, it is diagnosed under `guide/studies.md` "Red cells" and keeps its
owner with the new reading.

Out of scope: the other `RM18-boundary` cells (six "truth satisfies the gate" cells in four other
studies), the `RM18-ordinary-weighted` calibration cell `interval_calibration/static__correctly_specified`
(reading `finite-sample, contracting`; it regenerates with part B and keeps its owner if it reads red
again), and the not-scheduled owners listed under the fix table in TRACKER. Their studies are not
otherwise touched, except where a part regenerates the same study; then their cells are re-read
and routed as the regeneration finds them.

### Part A: `stochastic-categorical-ltmle` power cell (`F1-power-design`)

The fault: `power/mix__alternative` shares `NULL_N = 4_000`
(`tests/studies/stochastic_categorical_ltmle_properties.py:125-126`, used at `:525-526`), copied
from `canonical-categorical-ltmle` where the contrast is 0.125. Here it is -0.0488, so the exact
power is 0.5365 (`tests/unit/test_stochastic_categorical_ltmle_design.py:320-344`).

The fix: a new `POWER_N` for the power fit set only; the type-I cell keeps `NULL_N = 4_000` (it
passes and its size is right). The law and the floor (`MINIMUM_POWER = 0.80`,
`tests/studies/evidence/property_verdicts.py:94`) stay. `POWER_N = 10_000`: by
`design_power(contrast, EFFICIENCY_SD["mix"], n)` the exact power is 0.9004 from `EFFICIENCY_SD["mix"]`, and
`power_cell_pass_probability(0.9004, 800)` is above 0.999 (checked at `305c37c`). 8,000 gives power 0.827 and pass
probability 0.23 at R = 800, so it is not enough. The design test pins `POWER_N`, the exact power
(at least 0.88) and the pass probability (at least 0.95), replacing the post-run reading test at
`:320-344` with a pre-run sizing test, and keeps a mutation (the old n gives pass probability below
0.05). The seed stream label gains the re-declaration tag (`"power", "alternative_n10000"` as the
stream suffix, the published cell name unchanged) so the new draws share no rows with the red run.

Run: complete Python rerun with `--skip-reference` (the `lmtp` primary rows are unchanged: the
primary law, n, seeds and subject code are untouched). Smoke timing at `305c37c` on one cloud core:
0.26 s per power fit at n = 10,000, 0.20 s per overfit fit, 0.06 s per calibration fit; the whole
property phase is about 4 CPU-h. Cloud, one runner, about 1.5 h wall on 4 cores.

### Part B: `weighted-ltmle` static untargeted control (`RM18-ordinary-weighted`)

The fault: `targeting_necessity/static__untargeted` is a control whose population bias is
0.341 of its SD against a margin of 0.25 SD, so 1,200 replicates discriminate it with probability
0.72 (OW-C). The four targeting cells share one draw, so the family is red when the control fails to
fail.

Options weighed:

1. Re-declare the control's law (the roadmap's wording). The control already uses the least
   informative outcome learners (`DummyClassifier("prior")`, `DummyRegressor("mean")`,
   `weighted_longitudinal_properties_common.py:195-293`), so a stronger misspecification has no
   room; a stronger confounding law moves every cell of the study, positives included, and needs a
   new exact-law design for each.
2. Size the targeting family from the control's exact-law displacement. The control's estimand,
   law and margin stay; only R rises. More replications make a control fail more surely, which
   makes the test stricter, not easier, and the positive targeted cells only get narrower
   intervals.

Choose 2. At `b_inf` = -0.022051 and R = 3,200 the discrimination probability is 0.995 at the fresh
SD and 0.973 at its 99% upper end (0.0669); 2,400 gives 0.971 and 0.907; 2,800 gives 0.988 and
0.949. R = 3,200 is the smallest multiple of 400 with at least 0.95 across the SD interval. The design test computes
`b_inf` on the exact selected frame (reuse `rm18_shared.exact_selected_frame` and the OW-C
formula from `tests/diagnostics/rm18_ordinary_weighted/run.py:160-200`), asserts the probability
at the declared R, and carries a partner mutation: with the weights dropped from the untargeted
plug-in, `b_inf` moves (the diagnostic's existing nonzero witness), and at R = 1,200 the
probability is below 0.80.

Code care: `NECESSITY_REPLICATES` lives in `tests/studies/weighted_longitudinal_properties_common.py:42`,
shared with `weighted-ltmle-crossfit`. Add a per-study override for the ordinary study's
`targeting_necessity` fit set rather than changing the shared constant, so the cross-fitted
study's results do not move (its module hash changes; that is recorded, not gated).

Run: complete Python rerun with `--skip-reference`; the R `ltmle` reference rows stay valid (the
primary law, seeds and n are unchanged, and `reference_sha256` covers only the Dockerfile and R
sources). Expected change: the targeting family's draws grow from 1,200 to 3,200 (the stream is
per replicate, so the first 1,200 draws are the registered ones; no draw is replaced). Budget from
a smoke before the brief; the OW diagnostics suggest a few CPU-h. Cloud.

### Part C: `weighted-ltmle-crossfit` comparator SE convention (`RM18-boundary`)

The fault: the paired rows `selected_censored_end_of_study/ey_regimen[always]` and
`[treat then continue if l2 positive]` compare `cleverly`'s centred influence-curve SE with
`lmtp`'s native SE, `sd(eif * w) / sqrt(n)`, which is uncentred
(`tests/canonical/weighted_lmtp_ltmle/run_study.R:57-62`, `:76-80`, `row_for` at `:90-104`). The
rows measure the convention, not the implementations. `guide/studies.md` "Design rules" already
says "Influence-curve centring must match the comparator". BD-P2 at 19,892 draws shows the native
rows inconclusive and the Hájek rows equivalent, with `cleverly`'s own rows calibrated.

The declaration the roadmap asks for: the paired comparison reads `lmtp`'s Hájek (centred)
standard error, `sd(w * (eif - estimate)) / sqrt(n)`, for every paired row of the study, not
only the two red ones (one convention per comparison). `cleverly` does not change. The native
and Horvitz-Thompson columns stay in `reference-inference.csv.gz` as published diagnostics, and
the page says which one the verdict reads.

Code: in `run_study.R` `row_for`, `std_error` takes `hajek_standard_error` and the interval is
rebuilt from it; the native value stays in `native_std_error`. This changes a gated R-runner hash,
which a complete rerun records anew (no provenance-revisions entry: the change is
result-determining). A Python-side swap from the committed `reference-inference.csv.gz` was
considered; `regenerate.py:2411-2427` refuses `--skip-reference` for this study (it declares
`extra_artifacts` and a `reference_artifacts` hook), and adding a second reading path to dodge the
refusal would leave the primary rows and the R source describing different conventions.

Run: complete rerun with R, so local (R downloads are blocked in the cloud). BD-P2's 19,892 paired
draws took 16,350 s on 16 cores, so the registered 800 replicates are well under an hour of R time
plus the Python phase. Local Study queue item, behind items 62 and 63 only if they are still
running; otherwise next. This is a Python-verdict-moving R run for a fix row, so it goes ahead of
the pending R comparator items 64 to 66.

### Part D: refutation sanity phases (`X82-short-study-sanity`)

The fault: the primary (sanity) phase of `refuter-calibration-longitudinal`,
`refuter-calibration-point`, `refuter-calibration-band` and `refuter-sampled` declares
`PRIMARY_REPLICATES = 200` (`tests/studies/refuter_calibration_longitudinal.py:291`,
`refuter_calibration_point.py:221`, `refuter_calibration_band.py:226`, `refuter_sampled.py:240`).
At true coverage 0.95, 200 replications cannot clear the 0.90 floor at 99% confidence (pass
probability 0.455), and the project rule is primaries at 1,000 or more.

The fix: `PRIMARY_REPLICATES = 1_000` in each. At perfect calibration the coverage leg (the binding
one) passes with probability above 0.999 per row, the bias and SE-ratio legs are near 1, and the
six-row family passes above 0.99; at a true coverage of 0.94 a row still passes with probability
0.98. 800 would pass the family at 0.987 at perfect calibration but only 0.94 per row at 0.94
coverage; 1,000 also meets the primaries rule. Each study gains a design test of the truth-gate
pass probability at the declared count, with the mutation that 200 gives a family probability below
0.05. The sanity phase shares no fits with the property (rule) cells, so the 40 + 27 + 4 + 39
property cells do not move (`replicate_seed` depends on the replicate index only, so the first 200
draws are the registered ones). `tests/canonical/declared_run.py:214-229` refuses `--replicates`,
so the count changes in the module.

Run: complete reruns, no R reference in any of the four, cloud. Last wall times on 4 cores:
682 s, 6,123 s (resumed), 393 s on 16 cores, 3,220 s. One runner runs all four in sequence; budget
from a smoke of the primary fit of each.

### Part E: `adaptive-iptw` family sizing (`adaptive-iptw-composite-l3`)

The fault is broader than the one cell. `R_BIAS = 400` (`tests/studies/canonical_adaptive_iptw.py:91`)
was sized per row (pass probability 0.984 at b = 0), not per family: over the 80 gated bias rows
the family passes with probability 0.23 and about 1.4 chance reds are expected, and the 31
calibration cells at `R_CAL = 2_000` pass family-wise with probability 0.12 (about 2.0 expected
reds; the manifest's `expected_chance_reds` total is 3.4). `bias/ey_low__composite_l3` is one of
those chance reds (the 4,000-draw diagnostic reads -0.011 SD), and so is `bias/ate__rate`
(observed 0.155 SD, 99% interval 0.050 to 0.261, design b 0.086), which takes the 14
`targeting_necessity` rows red by the family clause.

The fix: size both families family-wise under `guide/studies.md` "Sizing", computed in
`tests/unit/test_adaptive_iptw_study_design.py`. Bias: the smallest R with family pass
probability at least 0.95 over the gated bias rows is 1,200 (explorer computation at `305c37c`;
the design test recomputes it), applied as `max(R_RAISED[scene], R_BIAS)` so raised scenes keep
their size or more. Calibration: the smallest multiple of 400 with family pass at least 0.95 under
the arm-pooled predictive rule (3,200 gives about 0.92 and 4,000 about 0.99, so 3,600 or 4,000).
The three flexible-learner rows stay red at any R (standardized bias +1.18, -0.72, +0.83; owner
`adaptive-iptw-flexible-learner`), and the clustered calibration cell
`ey0__known_clustered__correctly_specified` (SE ratio 1.031, 0.990 to 1.072) keeps its
`adaptive-iptw-finite-sample` reading unless the larger R resolves it.

Seeds: streams are per replicate, so the registered draws stay the prefix of the larger runs; no
draw is replaced or dropped. That is the honest route: the red draws remain in the reading.

Run: complete Python rerun, no R reference (`comparator.status` "pending", `drtmle`; unchanged).
Budget about 10 CPU-h (the README's 4 CPU-h full run scaled by the larger families); cloud, one
runner, or two shards if the driver shards. Smoke first.

## 2. Theory

No estimator, estimand, influence curve or interval changes, so there is no linear-remainder
verdict to give. Part C changes which comparator standard error a paired verdict reads; the
centred form is the one whose estimand matches `cleverly`'s influence-curve variance.

## 3. Code

| part | files |
| --- | --- |
| A | `tests/studies/stochastic_categorical_ltmle_properties.py` (`POWER_N`, the power fit set, its seed suffix), `tests/unit/test_stochastic_categorical_ltmle_design.py`, `tests/canonical/stochastic_categorical_ltmle/*` |
| B | `tests/studies/weighted_longitudinal_properties_common.py` (per-study override), `tests/studies/canonical_weighted_ltmle.py`, a design test (the study's own, or a new `tests/unit/test_weighted_ltmle_design.py`), `tests/canonical/weighted_ltmle/*` |
| C | `tests/canonical/weighted_lmtp_ltmle/run_study.R`, `tests/studies/canonical_weighted_ltmle_crossfit.py` (declaration text), `tests/canonical/weighted_lmtp_ltmle/*` |
| D | the four study modules, four design tests, the four artifact directories |
| E | `tests/studies/canonical_adaptive_iptw.py`, `tests/unit/test_adaptive_iptw_study_design.py`, `tests/canonical/adaptive_iptw/*` |
| every part | `tests/studies/evidence/red_cells.py`, `tests/studies/evidence/support_dispositions.py`, `src/cleverly/_support_rows.py` (the owner rows that close), any `EXPECTED_RED`/`PRE_ROUTED` sets, `tests/diagnostics/*` tests that rebuild a reading from committed rows that move |

Diagnostics that rebuild readings from committed artifacts (`test_rm18_ordinary_weighted_diagnostic.py`,
`test_rm18_boundary_diagnostic.py`, `test_adaptive_iptw_composite_l3_reading.py`,
`test_stochastic_categorical_ltmle_design.py:320-344`) are rewritten or retired in the same PR, since
they test a reading of an artifact that no longer exists. That is a shared-test edit; each PR body
lists it and the implementation review confirms it does not weaken a gate.

## 4. Tests

Each part's design test carries a nonzero witness or a mutation: A, the old n fails the pass
probability; B, dropping the weights moves `b_inf`, and R = 1,200 fails the discrimination
probability; C, the native SE gives a different `std_error` column on the committed reference rows
(witness that the swap reads the Hájek column); D, R = 200 fails the family probability; E, the old
`R_BIAS`/`R_CAL` fail the family probabilities. Targeted runs only, per the project instructions.

## 5. Studies

| part | study | change | R / n | pass probability | place | budget |
| --- | --- | --- | --- | --- | --- | --- |
| A | `stochastic-categorical-ltmle` | power cell n | 800 at 10,000 | > 0.999 (power 0.90) | cloud | ~4 CPU-h |
| B | `weighted-ltmle` | targeting family R | 3,200 at 2,000 | control fails with 0.973 to 0.995 | cloud | smoke |
| C | `weighted-ltmle-crossfit` | comparator SE convention | 800 at 2,000 (unchanged) | BD-P2 reads equivalent | local (R) | < 2 h |
| D | four refuter studies | sanity R | 1,000 | family > 0.99 | cloud | smoke |
| E | `adaptive-iptw` | bias and calibration family R | 1,200; 3,600 or 4,000 | family >= 0.95 each | cloud | ~10 CPU-h |

Declared red-cell readings: a re-declared cell that reads red is diagnosed first; a finite-sample
red keeps its owner with the new numbers; anything else is a defect suspect. Every other cell of a
regenerated study is read against its committed verdict, and a changed verdict is explained (the
stack floats, so last-digit changes are expected and tolerated).

Each part gets an Opus medium design review before its runner starts, then a smoke, then a brief.

## 6. Plots and assessment

Nothing changes: no estimator, engine, target or option is added.

## 7. Docs

Per part: the generated tables of the study's method-evidence page, its prose where it narrates the
red cell, `docs/technical-reference/method-evidence/red-cells.md` (generated), the roadmap's
Red-cell owners rows and prose (lines 461-500, 589, 591, 606, 625, 626) and the Fix 4 line at 50,
the validation grid where a cell count changes. Part C also rewrites the page's "native
Horvitz-Thompson influence-curve intervals" sentence. `python -m tests.docs_impact` per PR.

## 8. Order of work

The parts touch different studies and can run in parallel; they share the owner tables
(`red_cells.py`, `support_dispositions.py`, `_support_rows.py`, roadmap lines 589 to 626), so PRs
merge in the order they are ready and a later one brings in main only when GitHub shows a conflict.
Start order: D and A first (smallest, cloud), then E and B (cloud), with C queued locally as soon as
its code is reviewed. Fix-7 closes when the last part merges.

## 9. Open questions

1. Part B: R instead of a law change, against the roadmap's "re-declare that control's law".
   Recommended: R, for the reasons in part B; the roadmap line is rewritten to match.
2. Part C: apply the Hájek SE to every paired row, not only the two red ones. Recommended: yes; one
   comparison, one convention.
3. Part E: is sizing the whole gate study family-wise in scope for an owner of one cell?
   Recommended: yes. The one cell is a symptom of the family sizing, and resizing only it would be
   a targeted fix of a chance red.
