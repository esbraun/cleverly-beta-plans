# X173-F6 level study plan

Finding: [X173-F6](../../../../external-review/library-audit-2026-12-06/findings/X173-F6.md).
Written against tmle main `0af2a366` (cleverly-tmle #1121 merged). Status: under Opus-medium study
design review. Scripts: [`f6_level.py`](f6_level.py) (runs), [`f6_analyze.py`](f6_analyze.py)
(readouts), [`_law.py`](_law.py) (a copy of `rows/X173/probes/_law.py`).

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

The bias rate is the same on every law. The excess on G and H is in the SE-ratio reading, whose
run-to-run spread is larger there. #1121 changed the docs to say the rate on non-Gaussian processes
is unmeasured and that a declared level study will set it. This is that study.

## 2. Questions

1. Q1: what is the false-fail rate (any reading) of each non-Gaussian process that reads the SE
   ratio, on a correctly specified pipeline at n = 1,000 and 400 draws?
2. Q2: does it break the 0.90 pass promise?
3. Q3: where does the SE-ratio excess come from? Either the within-run delta-method interval of the
   log ratio is too narrow for the draws (fixable inside a run), or the design-conditional SE ratio
   really moves with the held design (between-design variance a single run cannot see).
4. Q4: does the excess shrink with n (n = 4,000 cells)?

## 3. Law and pipeline

`_law.py`, unchanged from p01. W ~ N(0, I_2), A | W ~ Bernoulli(expit(0.4 W1 - 0.3 W2)); Gaussian
Y = 0.5 A + W1 - 0.5 W2 + N(0, 1) (clipped to [-5, 5] for the bounded cells), binary
Y ~ Bernoulli(expit(-0.2 + 0.5 A + 0.5 W1 - 0.4 W2)). Linear or logistic outcome learner and
logistic treatment learner, both correctly specified for the observed law. Every generated process
below is one the learners fit exactly (the flat processes have no covariate part, so the SE ratio
and coverage are read and the outcome learner is not misspecified for the generated mean; p01's E
showed a covariate part breaks the bias reading for a linear learner on the bounded link, which is
the documented misspecification case, not this study's).

## 4. Cells

1,200 runs per cell (a multiple of 400, at least 1,000), each a fresh data set, fit and
`refute(tests=(test,), n_replicates=400, random_state=seed)` on the default bands. Seed of run k in
cell i: 174_000_000 + 100_000 i + k (X173 probes used 173_000_000 to 173_899_999). Each record keeps
the verdict, the three readings, and every draw's estimate and reported SE.

| i | cell | n | test | process | cross-fit | role | s/run (smoke) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 0 | A0_sim_gauss | 1,000 | simulated_outcome | Gaussian default | no | anchor, control | 6 |
| 1 | G1_dummy_binary | 1,000 | dummy_outcome | Bernoulli, flat, no effect | no | primary | 10 |
| 2 | G2_dummy_binary_n4000 | 4,000 | dummy_outcome | as G1 | no | Q4 | 8 |
| 3 | K1_sim_binary_flat | 1,000 | simulated_outcome | Bernoulli, flat | no | primary | 6 |
| 4 | P1_plasmode_binary | 1,000 | plasmode | Bernoulli default | no | primary | 6 |
| 5 | H1_sim_bounded_cf_flat | 1,000 | simulated_outcome | bounded, flat | yes | primary | 17 |
| 6 | H2_sim_bounded_cf_flat_n4000 | 4,000 | simulated_outcome | as H1 | yes | Q4 | 22 |
| 7 | J1_dummy_bounded_cf | 1,000 | dummy_outcome | bounded, flat, no effect | yes | primary | 18 |

About 93 s per k over the eight cells, so about 31 core-hours; two cloud runners (binary cells
0-4, bounded cells 5-7), each a few hours. Smoke runs at k = 0 of every cell completed on tmle
`0af2a366` with scikit-learn 1.9.1 (the runner venv pins scikit-learn below 1.10).

### 4.1 Controls

- **Anchor (A0).** The Gaussian rate must land within its Wilson interval of 1/15 = 0.067 (p01
  measured 0.070 on the same law); otherwise the harness, not the process, is suspect and no other
  cell is read.
- **Recorded-interval check.** `f6_analyze.py` recomputes each run's SE-ratio interval from the
  stored draws; it must equal the recorded reading to 1e-12 in every run, so the offline
  decomposition and mutation readouts use exactly the shipped interval (smoke: max difference
  2.2e-16).
- **Mutation control (offline).** On A0, every reported SE times 0.85 must fail the SE-ratio
  reading in at least 0.90 of runs, showing the readout can see an SE that is 15% short.

## 5. Readouts and declared decisions

### 5.1 Readouts per cell

Fail rate with Wilson 95% interval; fails per reading; mean log SE ratio; across-run variance of
the log ratio (total), mean within-run delta variance (within), their difference (between) with a
2,000-resample run bootstrap interval; the variance of the within-standardized log ratio (z var,
1 when the within interval accounts for all run-to-run spread).

### 5.2 Decisions (fixed before the run)

Precision: at a rate of 0.11 and 1,200 runs the Wilson half-width is about 0.018.

1. **Promise holds** (every primary cell's Wilson upper bound at or below 0.10): the docs replace
   the "unmeasured" sentence with the measured rate per process and the study is registered. F6
   closes as docs.
2. **Promise broken** (any primary cell's Wilson lower bound above 0.10): a fix inside the row,
   chosen by Q3 and reviewed by Opus before it is coded:
   - if z var is above 1 with the between-design variance not distinguishable from 0, the
     within-run interval is too narrow: replace the delta interval of the log ratio by one that
     covers (candidate: a run-level bootstrap of the joint moments), evaluated offline on the
     stored draws of this study;
   - if the between-design variance is positive (bootstrap interval above 0), the held design moves
     the conditional SE ratio. A single run cannot estimate that term, so the fix is a declared
     between-design allowance on the log-ratio interval, calibrated on this study's cells and set
     per outcome family; the docs say the allowance is calibrated on these laws only.
   Either fix is then confirmed on a fresh seed stream (cells re-run at 174_800_000 + 10_000 i + k,
   1,200 runs each, primary cells only) so the rule is not judged on the data that chose it; the
   confirmation must meet decision 1. The fix lands in one tmle PR with the docs.
3. **Inconclusive** (a Wilson interval straddles 0.10, none above): the docs state the measured
   rate and interval per process and say the promise of 0.90 is met only to within that interval;
   no code change. This keeps the promise honest without lowering a band.
4. Q4 is descriptive: the docs say whether the excess shrinks from n = 1,000 to 4,000.

No band, threshold or the 400-draw minimum changes in any branch without a further Opus review.

## 6. Outputs and registration

Runs append to `rows/X173/fixes/F6/out/f6_<cell>.jsonl` on the runner branch (gzip on commit,
`git add -f`), with hourly checkpoint pushes. The runner reports the `f6_analyze.py` table once.
The row thread interprets per section 5, registers the table in `rows/X143/audit-evidence-X173.md`
and edits `validation-methods.md` in a tmle PR.
