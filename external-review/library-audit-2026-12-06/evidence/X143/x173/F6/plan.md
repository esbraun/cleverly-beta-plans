# X173-F6 level study plan

Finding: [X173-F6](../../../../external-review/library-audit-2026-12-06/findings/X173-F6.md).
Written against tmle main `0af2a366` (cleverly-tmle #1121 merged). Status: revised after the first
Opus-medium study design review (verdict "not ready", findings 1-12, answered in section 7) and its
confirmation review (verdict "ready after fixes", findings C1-C9, answered in section 7). Scripts: [`f6_level.py`](f6_level.py) (runs),
[`f6_analyze.py`](f6_analyze.py) (readouts), [`_law.py`](_law.py) (a copy of
the X173 probes' `_law.py` (removed at row close) with a binary `intercept` argument, default -0.2 as in the probes).

## 1. Problem

The guide promises that a calibrated estimator on the default bands at 400 draws passes all three
readings (bias, SE ratio, coverage) with probability at least 0.90, and that a sound analysis fails
by chance "in roughly one run in fifteen" (`validation-methods.md`, "Why the bands are equivalence
bands"). Probe p01 (200 runs per law, correctly specified pipelines) measured:

| law | fail rate | bias fails | SE-ratio fails | sd of SE ratio over runs |
| --- | --- | --- | --- | --- |
| A Gaussian simulated_outcome | 14/200 = 0.070 | 9 | 5 | 0.032 |
| B Gaussian dummy_outcome | 13/200 = 0.065 | 10 | 4 | 0.034 |
| C Gaussian plasmode | 14/200 = 0.070 | 8 | 7 | 0.035 |
| G binary dummy_outcome | 22/200 = 0.110 | 10 | 12 | 0.041 |
| H bounded simulated_outcome, flat, cross-fit | 24/200 = 0.120 | 10 | 14 | 0.038 |

The bias rate is the same on every law. The excess on G and H is in the SE-ratio reading: 42 of
the 44 SE-ratio fails over all laws cross the upper edge (1.15), and the band is asymmetric on the
log scale (+0.140 against -0.163), so a small upward shift of the log ratio (H: mean +0.0097) moves
fails onto that edge. #1121 changed the docs to say the rate on non-Gaussian processes is
unmeasured and that a declared level study will set it. This is that study.

## 2. Questions

1. Q1: what is the false-fail rate (any reading) of each non-Gaussian configuration below, on a
   correctly specified pipeline at 400 draws on the default bands?
2. Q2: does any break the 0.90 pass promise?
3. Q3: where does an SE-ratio excess come from? Three causes, each with its own readout:
   - **(a) interval too narrow**: on one held design, the reported delta interval of the log ratio
     is narrower than the seed-to-seed spread of the reading;
   - **(b) between-design movement**: the design-conditional SE ratio itself moves with the held
     design, which no single run can see;
   - **(c) mean shift**: the reported SE is biased for the draws' spread (mean log ratio not 0),
     which shows as fails concentrated on one edge.
4. Q4: does the excess shrink from n = 1,000 to n = 4,000?

## 3. Law and pipeline

`_law.py`. W ~ N(0, I_2), A | W ~ Bernoulli(expit(0.4 W1 - 0.3 W2)); Gaussian
Y = 0.5 A + W1 - 0.5 W2 + N(0, 1) (clipped to [-5, 5] for the bounded cells), binary
Y ~ Bernoulli(expit(b0 + 0.5 A + 0.5 W1 - 0.4 W2)) with b0 = -0.2 (prevalence about 0.45), or
b0 = -3.4 (prevalence about 0.05) for the rare cell. Linear or logistic outcome learner and logistic
treatment learner, correctly specified for the observed law (the clipped Gaussian is the one
observed law the linear learner does not fit exactly; it is p01's law H).

The generated processes are flat (no covariate part) or Bernoulli on the logit link with the
default covariate part (the plasmode only, which reads unconditionally and resamples W). The
estimand of a flat process does not depend on how the learner fits the covariates, so the learner
is never misspecified for a generated mean in a cell that reads the SE ratio and coverage. Cells
with a covariate part under `dummy_outcome` or `simulated_outcome` do not read those two readings
(`covariate_part_vanishes`) and are out of scope.

## 4. Cells

Primary runs: 3,200 per cell (a multiple of 400), each a fresh data set, fit and
`refute(tests=(test,), n_replicates=400, random_state=seed)` on the default bands. Each record keeps
the verdict, rung, the three readings, and every draw's estimate and reported SE.

| i | cell | n | test | process | estimand | cross-fit | role | s/run |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0 | A0_sim_gauss | 1,000 | simulated_outcome | Gaussian default | ATE | no | anchor | 6 |
| 1 | G1_dummy_binary | 1,000 | dummy_outcome | Bernoulli flat, effect 0 | ATE | no | primary, nested | 10 |
| 2 | G2_dummy_binary_n4000 | 4,000 | dummy_outcome | as G1 | ATE | no | primary, Q4 | 8 |
| 3 | K1_sim_binary_flat | 1,000 | simulated_outcome | Bernoulli flat | ATE | no | primary, nested | 6 |
| 4 | P1_plasmode_binary | 1,000 | plasmode | Bernoulli default | ATE | no | primary, nested | 6 |
| 5 | H1_sim_bounded_cf_flat | 1,000 | simulated_outcome | bounded flat | ATE | yes | primary, nested | 17 |
| 6 | H2_sim_bounded_cf_flat_n4000 | 4,000 | simulated_outcome | as H1 | ATE | yes | primary, Q4 | 22 |
| 7 | J1_dummy_bounded_cf | 1,000 | dummy_outcome | bounded flat, effect 0 | ATE | yes | primary, nested | 18 |
| 8 | G3_dummy_binary_rare | 1,000 | dummy_outcome | Bernoulli flat, intercept logit(0.05), effect 0; frame b0 -3.4 | ATE | no | primary | 7 |
| 9 | G4_dummy_binary_cf | 1,000 | dummy_outcome | as G1 | ATE | yes | primary | 23 |
| 10 | B1_plasmode_bounded_cf | 1,000 | plasmode | bounded flat | ATE | yes | primary, nested | 19 |
| 11 | R1_dummy_binary_rr | 1,000 | dummy_outcome | as G1 | RiskRatio (log scale) | no | primary | 8 |
| 12 | T1_dummy_binary_att | 1,000 | dummy_outcome | as G1 | ATT | no | primary | 8 |

Bounded cells fit with `q_bounds=(-5, 5)`. The RiskRatio cell reads on the log scale (the readings
use log ratios and log-scale SEs); `f6_analyze.py` does the same, and its recorded-interval check
confirms it. The docs claim covers only these configurations: multi-arm designs, the identity link
with a covariate part, odds ratios and other learners are not run and the docs say so.

**Nested sub-study** (cells marked nested, A0 as reference): 40 designs per cell, each one data set
and one fit, then the same test under 20 refute seeds on that fit (the loop reuses the fit). Each
record keeps, per seed, the log SE ratio, its delta variance, verdict, rung and readings.

**Seed streams** (`f6_level.py` docstring; X173 probes used 173_000_000 to 173_899_999):

| stream | seed |
| --- | --- |
| primary run k of cell i | 174_000_000 + 100_000 i + k, k < 3,200 |
| nested design d of cell i | 174_000_000 + 100_000 i + 50_000 + d, d < 40 |
| nested refute seed j | 175_500_000 + 10_000 i + 100 d + j, j < 20 |
| A0 spare anchor stream | 175_700_000 + k |
| fix confirmation stream | 175_800_000 + 10_000 i + k |
| analysis bootstrap (tested cells) / injection / A0 bootstrap | 175_990_001 / 175_990_002 / 175_990_003 |

The primary block (i up to 12) spans 174_000_000 to 175_203_199, so every other stream starts above
it; a check over all streams finds no shared seed.

One integer per primary run seeds the data, the folds and the refute; the refute's child seeds are
hashed from it by `_generated_child_seeds`, so the three never share a stream position.

**Cost.** Primaries about 140 core-hours (3,200 runs x the per-run seconds above), nested about 18
(40 x 20 x per-run seconds over seven cells), so about 160 core-hours. Six cloud runners of four
cores, about 7 hours each (assignment in the runner brief). Smoke runs of every cell and of an A0
nested design completed on tmle `0af2a366` with scikit-learn 1.9.1 (the runner venv pins
scikit-learn below 1.10).

### 4.1 Controls

- **Anchor (A0).** A0's Wilson 95% interval must meet the tolerance band [0.055, 0.080] around 1/15
  (p01 measured 0.070 on this law, and the docs say "roughly" one in fifteen; a strict 1/15 rule
  would halt the study about one time in four at a true rate of 0.075). If it misses, the runner
  reruns A0 once on the spare stream (3,200 runs). If the spare also misses, no other cell is read
  and the harness is investigated. If A0 meets the band but not 1/15, the docs report A0's measured
  rate as the Gaussian reference.
- **Run validity.** Every run must reach rung L2 with a verdict (`passed` not None) and raise no
  exception. `f6_level.py` records an exception instead of dropping it; any error or non-L2 run is
  investigated before its cell is read.
- **Recorded-interval check.** `f6_analyze.py` recomputes each run's SE-ratio interval from the
  stored draws; it must match the recorded reading to 1e-12 in every run (smoke: at most 2.2e-16,
  including the RiskRatio cell on the log scale). In nested records, the log of the recorded
  SE-ratio estimate must equal the stored log ratio to 1e-12 for every seed.
- **Injection (a), between-design power (offline, nested cells).** Add a per-design log-SE shift
  drawn from N(0, 0.02^2) to every seed of the design (it adds exactly to the log ratio and leaves
  the delta variance unchanged). The between-design CI must then exclude 0. A between-design sd of
  0.02 is the size that would take the total sd from about 0.035 to G's 0.041. A passed injection
  shows power at that size only, so the report states the between-design CI's upper bound as the
  bound on the effect and never calls cause (b) absent.
- **Injection (b), mean-shift power (primary cells).** A power check: the CI of the cell's mean log
  ratio minus A0's (at the cell's z) must have half-width below 0.01, so a shift of 0.01 in the
  reported SE (exp(0.01)) against A0 would be resolved.
- **Injection (c), calibration power (offline, nested cells).** Multiply every delta variance by 0.7
  (the reported interval too narrow). The calibration CI must then exclude 1 from above.

A cell whose injection fails has no power for that cause; the report says the cause is unresolved
for that cell rather than absent.

## 5. Readouts and declared decisions

### 5.1 Readouts

Per primary cell: fail rate with a Wilson interval at z = 2.865 (Bonferroni over the 12 primary
cells, 1 - 0.05/12 two-sided; A0 at 1.96); fails per reading and per edge (low, high); mean log SE
ratio with its CI at the same z; across-run variance of the log ratio and mean delta variance; the
variance of the within-standardized log ratio (z var) divided by A0's (the reference, not 1).

Per nested cell: the **calibration ratio**, mean over designs of the seed-to-seed variance of the
log ratio divided by the mean delta variance (1 when the reported interval matches the spread on
one design); the **between-design variance**, variance of the per-design mean log ratio minus the
seed-to-seed variance over 20; each with a 2,000-resample design bootstrap CI at 1 - 0.05/12 (two
readouts over 6 tested cells; A0 at 95%). Each is also reported as the cell minus A0, with a CI from
the two cells' independent design bootstraps at the same level. The primary mean log ratio is
likewise reported minus A0's.

**Routing is always against A0, not against the fixed nulls**: the delta interval may be off at
400 draws, or the conditional ratio may vary across designs, on the Gaussian law too, and a cause
A0 shares does not explain a non-Gaussian excess. Causes A0 itself shows (its CI excluding 1 or 0)
are reported as a property of the reading on every law.

Cells without a nested study borrow the nested cell of the same test and family:

| primary cell | nested cell read for causes (a) and (b) | note |
| --- | --- | --- |
| G2, G3, G4, R1, T1 | G1 | G4 is cross-fit and G1 is not: a G4 attribution is marked tentative |
| H2 | H1 | |
| G1, K1, P1, H1, J1, B1 | itself | |

### 5.2 Decisions (fixed before the run)

Branch probabilities at 3,200 runs and z = 2.865 (the broken bound needs at least 369 fails, holds
at most 271): true rate 0.11 reads broken with probability 0.18, 0.12 with 0.80, 0.13 with 0.99;
0.08 reads holds with probability 0.84, 0.09 with 0.15. Rates between about 0.09 and 0.11 mostly
read inconclusive, which section 5.2.3 handles without hiding them.

1. **Promise holds** (every primary Wilson upper bound at or below 0.10): the docs replace the
   "unmeasured" sentence with the measured rate per configuration. F6 closes as docs.
2. **Promise broken** (any primary Wilson lower bound above 0.10): for each broken cell, Q3 routes:
   - **(a) interval too narrow** (calibration minus A0 CI above 0, in the nested cell the table
     above names): the shipped interval is narrower than the seed-to-seed spread, so it lets a
     miscalibrated estimator pass too often. The fix is a validity correction: replace the delta
     interval of the log ratio by one that covers the spread (candidate: a run-level bootstrap of
     the joint moments), evaluated offline on this study's stored draws and Opus-reviewed before it
     is coded. A wider interval makes more runs fail, not fewer, so it cannot restore the 0.90
     promise. Its declared consequence: the fresh-stream confirmation (primary cells, 3,200 runs
     each) measures the false-fail rate under the corrected interval, and the docs state that rate
     per configuration. Restoring the promise would need more draws or wider bands, which this
     study does not change; that goes to its own review and to Eric. The fix lands in one tmle PR
     with the docs.
   - **(b) between-design movement** (between minus A0 CI above 0): first read Q4. If the excess shrinks with
     n, the exactness claim holds only asymptotically: correct the docs (and the theory note in
     `validation-methods.md`) to say the conditional SE ratio varies across designs at finite n by
     about the measured sd, with the rate per configuration. No interval change in this branch. Any
     between-design allowance on the interval is a looser band in effect and changes what the
     reading tests, so it needs its own Opus review and confirmation on a held-out law (different
     prevalence, propensity and n), not only fresh seeds, before it is proposed to Eric.
   - **(c) mean shift** (mean log ratio minus A0 CI excludes 0, fails concentrated on one edge): the reported
     SE is conditionally biased for this configuration. This routes to the docs and the theory note
     (which estimator's SE is biased, by how much), with a fix to the SE itself if a derivation
     shows one, never an interval change.
   Causes can co-occur; each one found is acted on. Cells that read inconclusive inside a broken
   outcome get the branch 3 text.
3. **Inconclusive** (some Wilson interval straddles 0.10, none above): the docs state the measured
   rate and interval per configuration and say the 0.90 promise is met only to within that
   interval; Q3 readouts are reported as context. No code change.
4. Q4 is descriptive: the docs say whether the excess shrinks from n = 1,000 to 4,000 (G1 against
   G2, H1 against H2).

No band, threshold or the 400-draw minimum changes in any branch without a further Opus review.

## 6. Outputs and registration

Runs append to `external-review/library-audit-2026-12-06/evidence/X143/x173/F6/out/f6_<cell>.jsonl` (primary), `f6_<cell>_nested.jsonl` and
`f6_A0_sim_gauss_spare.jsonl` on the runner branch (gzip on commit, `git add -f`), with hourly
checkpoint pushes. Each runner reports the `f6_analyze.py` output once. The row thread interprets
per section 5, registers the table in `external-review/library-audit-2026-12-06/evidence/X143/audit-evidence-X173.md` and edits
`validation-methods.md` in a tmle PR.

## 7. Review findings and answers

| # | finding | answer |
| --- | --- | --- |
| 1 | blocker: decomposition cannot split a narrow interval from design movement | nested sub-study, calibration ratio and between-design variance (4, 5.1), routed in 5.2.2 |
| 2 | per-edge fails, mean log ratio, mean-shift cause | 5.1 readouts; cause (c) in 2 and 5.2.2 |
| 3 | between-design allowance is a looser band | 5.2.2(b): docs/theory first, allowance only with own review and held-out law |
| 4 | coverage of configurations | G3 rare, G4 binary cross-fit, B1 bounded plasmode, R1 RiskRatio, T1 ATT; scope sentence in 4 |
| 5 | 1,200 runs too few | 3,200 per primary; branch probabilities in 5.2 |
| 6 | SE x 0.85 control tests nothing in question | replaced by injections (a), (b), (c) in 4.1 |
| 7 | require L2 and a verdict | run-validity control in 4.1; exceptions recorded |
| 8 | multiplicity | Bonferroni z = 2.865 for primaries, 1 - 0.05/6 for nested CIs |
| 9 | anchor rule | 1/15 inside A0's Wilson interval; one spare-stream rerun (4.1) |
| 10 | z var reference | reported against A0's z var (5.1) |
| 11 | shared seed integer | stated in 4 (seed streams) |
| 12 | section 3 overstated exact fit | section 3 rewritten |
| C1 | new seed streams overlapped the primary block | streams moved above 175_203_199 (4, seed table); checked disjoint |
| C2 | branch 2(a) could not meet its own success condition | 2(a) rewritten: validity correction, measured rate under the corrected interval, no promise restored by widening |
| C3 | strict 1/15 anchor rule could halt the study by chance | tolerance band [0.055, 0.080] (4.1) |
| C4 | causes tested against fixed nulls, not A0 | routing on cell minus A0 with independent bootstraps (5.1, 5.2) |
| C5 | nested Bonferroni count | 1 - 0.05/12 (two readouts x 6 cells) |
| C6 | injection (b) could not fail | power check on the minus-A0 CI half-width (4.1) |
| C7 | implicit nested-cell mapping | table in 5.1; inconclusive cells in a broken outcome get branch 3 text |
| C8 | no recorded check in nested mode | log recorded estimate vs stored log ratio to 1e-12 (4.1) |
| C9 | injection (a) power only at sd 0.02 | report the between CI upper bound as the bound (4.1) |
