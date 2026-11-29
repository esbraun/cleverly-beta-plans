# Fix-18 law H study design review, round 2, on cleverly-tmle a955caa

Reviewed: `rows/Fix-18/lawh-study.md` rev 2 (whole), `rows/Fix-18/lawh/matched_constants.py`, and
`git diff 6d2cf52 a955caa` (reader, runner, unit tests). The round-1 report is
`rows/Fix-18/lawh-design-review.md`. No H2 or H4 fit was made. The only fits were two H1 fits at
2,000 on probe seed `7_990_001`, which is outside the `SeedSequence` tree. All probes are in this
directory.

## Verdict: queue after fixes

**Pilot: brief and run it now.** The pilot's draws (H1 and H3 at 2,000, phase `pilot`) depend on
none of the findings below:

- the runner records every fact the fixes need, including each ensemble's width;
- no finding touches H1 or H3 fitting.

**Do not use the pilot's `size` output until B1 is fixed.** Settle S1 and S2 before that output
drives the full run's R. S2 can be added to the same brief: 50 more draws of H1 and H3 at 8,000,
also in phase `pilot`, about 4.2 CPU-h. S6 is a few lines in `record`. If it lands before the
pilot, the pilot rows carry the commit too.

Counts: 1 blocker, 6 should-fix, 6 nits.

## Fix-by-fix check

| round-1 finding | status in rev 2 / a955caa |
| --- | --- |
| B1 reading 5's net | fixed as I recommended. It cannot pass the *decision* for the wrong reason (below). But it now binds the run's size (S1). |
| B2 sizing rule | the rule's structure is sound. Its pilot denominator is biased (**B1**), and its 8,000 rows are an unverified extrapolation (S2). |
| D1 | recorded. Out of scope here. |
| S1 oracle stop | implemented and tested. Its SE-interval part false-stops 3 to 6% of the time, and nothing is declared for what follows a stop (S3). |
| S2 phase and completeness | `load` and `run` are correct: phase, arm, size, duplicates, and exactly `range(R)`. The declaration says the runner refusal is tested, but there is no test of it (N1). There is no commit identity per row (S6). |
| S3 candidates | the width filter catches exactly the node-2 ensembles (confirmed by the H1 fit). It also catches the natural plan's ensemble (S5), and it reads the kept names, not the library (S4). |
| S4 guards | stated. No finding. |
| N1 costs | they check against my H1 fit (92 CPU-s; declared 85) and the arithmetic: 400 × (85 + 86 + 85) s + 400 × (297 + 303 + 300) s = 128 CPU-h. No finding. |
| N2 offsets | each reading has its own `crc32` offset. No finding. |

Fast checks: `tests/unit/test_mtp_ratio_second_order_law.py` 16 passed (29 s); ruff check and
format are clean.

### Reading 5's new form: no finding on the decision, but see S1

`excess = net(H2) - max(net(H1), net(H3))`. If H2 equals H1, all three parts of reading 5 pass
trivially:

- the excess is at most 0;
- the SE-ratio distance is exactly 0;
- the coverage difference is 0.

That is acceptable because reading 5 is a non-inferiority guard. The decision still fails, because
reading 3 rejects H1: its curve gap on law H is -0.16 to -0.45 against a margin of 0.05
(round-1 probes). Reading 2 may reject H1 too, with ratio 1.57 on the matched law.

The B1 test is a real witness: it asserts that the old form `net(H2) - net(H1)` exceeds 0.02 on
the same data. It does not tell `max(...)` apart from `net(H3)` alone (N2).

### Constants: recomputed independently, no finding

`indep.py` uses its own statistics code, not `rd.stats_of`:

| constant | `MATCHED` | recomputed |
| --- | --- | --- |
| gap net 2000 | -0.00669 | -0.006686 |
| sd curve 8000 | 0.00774 | 0.00788 |
| sd net 2000 | 0.0242 | 0.0250 |
| pilot sd net | 0.1081 | 0.1066 |
| pilot sd curve | 0.0288 | 0.0291 |
| pilot sd efficiency | 0.0681 | 0.0664 |

The SDs differ only by bootstrap seed. `matched_constants.py` reproduces `MATCHED` exactly.

The Stage 2/3/4 and 1b/4c artifacts are truly paired: `pn_d0`, `var_d0` and `truth` are identical
across arms per replicate. The X and O levels at R = 400 are sound.

## Findings

### B1 (blocker for reading the pilot). The noise-ratio denominator is one high block, so `size` undersizes

**Fix changes the declaration** ("Sizing", step 1).

`MATCHED["pilot sd *"]` is the 50-pair bootstrap SD of H1 minus O on replicates 0 to 49 only. On
the matched law that block is unusually noisy for `net`.

Over the 8 disjoint 50-pair blocks of Stage 2 against 4g (`indep.py`):

| statistic | 8-block mean | block 0 / mean | coefficient of variation | 400-pair SD × √8 |
| --- | --- | --- | --- | --- |
| net | 0.088 | 1.20 | 17% | 0.083 |
| curve | 0.031 | 0.92 | 15% | — |
| efficiency | 0.071 | 0.93 | 20% | — |

So the law H `net` ratio is biased low by about 17%, and the `net` reading is the one that binds R.

**Calibration on the matched law itself** (`sizesim.py`). I used each of the 8 blocks as a pilot,
with the true ratio 1 by construction:

- `size` picks 1,200 for H1-H3 at 2,000 in only 2 of the 8 blocks.
- It picks 800 in five blocks and 400 in one.
- At those R, reading 5's true pass probability is 0.941 and 0.865, below the declared 0.95.
- H4-H5 at 8,000 gets 400 in 4 of 8 blocks (true pass probability 0.905).

So the rule fails its own target on the law it was built from.

**Stability.** A 50-pair bootstrap SD carries a CV of 15 to 20%. R scales as ratio², so R is
uncertain by about ±35%:

- the pilot can tell 1× noise from 2×;
- it cannot choose between 800, 1,200 and 1,600;
- the step from 1,200 to 1,600 happens between ratios 1.1 and 1.2, and "to Eric" starts at 1.4.

**Tails.** Law H's draws are not heavier-tailed than the matched law's at the level of the 50-draw
statistics:

- R's kurtosis over draws: H3 1.0 / 0.6 on law H against 2.9 for 4g;
- the 50-block SD of `net(H3)` has a CV of about 12%.

The kurtosis of 93 is a per-unit property of D0; P_n D0 is close to normal.

**Smallest fix** (two lines in `MATCHED` and `size`):

1. Replace the three `pilot sd` constants by the mean over the 8 disjoint blocks, computed with the
   module's own bootstrap (about 0.088 / 0.031 / 0.071). The denominator is then the expectation
   of the same procedure the pilot runs.
2. Size on `max(ratio, 1)`, so the pilot can only raise R above the matched law's own sizing.

With both changes, the 8 matched pseudo-pilots give 1,200 (six blocks) or 1,600 (two). Every one
meets 0.95 (0.972 or more). Add a test that runs `size` on the 8 matched blocks.

An alternative: fix H1-H3 at 2,000 at R = 1,600 by declaration and stop sizing it.

### S1 (should-fix, Eric's call). Reading 5's net is now reading 1 at margin 0.02, and it sets the run's size

**Fix changes the declaration** if Eric picks the distance form.

On law H, as on the matched law, `net(H1) < net(H3)` is expected, so `max(...)` is `net(H3)`.
Reading 5's net then reads `net(H2) - net(H3) <= 0.02`. That is reading 1 with a margin 2.5 times
tighter than DELTA = 0.05.

The declaration says "margin unchanged". In effect the standard moved from "0.02 worse than the
old default" to "0.02 above the oracle". This is the reading that takes H1-H3 at 2,000 from 400
to 1,200: 0.865 at 400, against 0.99 for reading 1 and 0.995 for the curve. The cost is about
+38 CPU-h (800 draws × 172 s).

I recommended this form in round 1, and I should have stated its cost then. The alternative is
the distance form, `|net(H2) - net(H3)| - |net(H1) - net(H3)| <= 0.02`:

- It keeps "no worse than the old default" as the meaning.
- It passes the matched remedy with certainty: -0.093 at 2,000 and -0.024 at 8,000.
- H1-H3 at 2,000 then sizes at 400 for any noise ratio up to about 1.7, which also defuses most
  of B1.
- Reading 1 still caps the remedy at +0.05 over the oracle.

Ask Eric which standard he meant. Either answer is defensible, but the declaration should name
the real one.

### S2 (should-fix). The 8,000 rows reuse the 2,000 noise ratio with no evidence that it transfers

**Fix changes the declaration** (pilot and sizing).

On the matched law, H1 minus O does not stay proportional to X minus O across sizes:

| statistic | SD(H1−O) / SD(X−O) at 2,000 | at 8,000 |
| --- | --- | --- |
| net | 1.28 | 2.02 |
| curve | 0.87 | 0.63 |

So whether the law-H-to-matched ratio is the same at 8,000 is an untested assumption. It matters
for two readings:

- H4-H5 at 8,000 is binding (H4's net is at 0.905 at 400 even at ratio 1), and each 400 draws of
  H4 at 8,000 costs about 33 CPU-h;
- H1-H3 at 8,000 stays at 400 only while the ratio is below 1.38.

Fix: add 50 draws of H1 and H3 at 8,000 to the pilot, in phase `pilot` (about 4.2 CPU-h, about
1.1 h on 4 cores). Compute the 8,000 ratio against Stage 3 / 4e blocks, with B1's block-mean
denominator. The minimal alternative is the floor from B1, plus a stated assumption.

### S3 (should-fix). The oracle stop's SE part false-stops 3 to 6%, with no path after a stop

**Fix changes the declaration** ("Oracle stop").

`var_R <= 0.03` and `|mean R|/√V <= 0.05` almost never false-stop:

| statistic | law H H3, 2,000 | law H H3, 8,000 | SE at R = 400 |
| --- | --- | --- | --- |
| var_R | 0.013 | 0.003 | — |
| \|mean R\|/√V | 0.004 | 0.021 | 0.006 / 0.003 |

The four SE-ratio intervals per size, each a 1% test, are the false-stop source (`ostop.py`,
`ocorr.py`):

- **Correlation.** H3 and H5 correlate at 0.999 and `up` with `scale` at 0.81, which leaves about
  1.5 effective tests per size.
- **Oracle's SE ratio.** It is about 0.99: SE/√(var(D0)/n) = 1.01 and V/Var(P_n D0) = 1.04.
- **Rate.** The union is about 3% at R = 400 and up to about 6% at R = 1,600, where an offset of
  0.01 is about 0.6 SE.

A false stop "diagnoses the oracle". The oracle has been verified exactly, so the diagnosis finds
nothing, and the declaration does not say what happens next. A ~128 CPU-h run is then stranded.

An SE-ratio miss on the oracle also does not diagnose a broken oracle: a broken design shows up in
var_R and mean R. It reflects chance in V on the shared frames.

Fix: gate the stop on var_R and |mean R| only. Report the oracle's SE interval beside reading 3's
X interval, where it explains a shared-frame miss. Or declare that a stop on the SE part alone,
with the other two inside, is recorded and reading proceeds.

### S4 (should-fix). The candidate check reads the kept names, so one failed candidate stops a lane for good

**No declaration change.**

`SuperLearner.fit` drops a member whose CV fit raised, and `learner_names_` lists only the kept
ones (`super_learner.py:374-397`). If a `dose_second_order` member raises in one of a draw's ten
node-2 fits, `fit` raises `RuntimeError` for H2 or H4. The seed is deterministic, so resuming the
lane fails again on the same replicate. The run cannot finish without a declaration change.

Fix: log the resolved library's names (`[n for n, _ in self.library]`; the route's clone has an
explicit library) and `self.diagnostics_.failed`. Check attachment against the library, and record
the failures. The candidate weight is then 0 for that fit, which is the truth.

### S5 (should-fix). The node-2 log includes the natural plan's ratio ensemble, which dilutes reading 6

**No declaration change.** The data are recorded with their width, so no rerun is needed.

One H1 fit (`h1fit.py`, `h1design.py`) logs 30 binary Super Learner fits:

| width | count | what it is | CV risk |
| --- | --- | --- | --- |
| 4 | 15 | node 1, `[A1, W1, W2, W3]`, 3 plans × 5 folds | ln 2 |
| 6 | 5 | node 2 with no step columns: both stacked copies are the observed dose (A2 mean 4.036, as in the frame), i.e. the reference plan | 0.69315 = ln 2 |
| 8 | 10 | node 2 with two step columns, the moving plans | 0.636 to 0.668 |

So `width >= 6` catches exactly the 15 node-2 ensembles and excludes node 1. H1 passes its check,
and `record` stores the 15 node-2 ensembles. The round-1 H2 log at 8,000 shows that the width-6
fits also carry the candidates, so the H2/H4 check does not false-fail.

But reading 6's "median dose-candidate weight" pools 5 truth-is-one ensembles, where the lasso
takes 1.0, with the 10 moving-plan ensembles. At 8,000 the moving weights were 0.34 to 0.77, so
the median moves to about the third-smallest of them. That is the reading that reports D1.

Fix: in `_candidate_weight`, use `fit["width"] > NODE2_WIDTH` (the moving plans). Correct the
comment on `NODE2_WIDTH`: node 2 has the natural plan's width-6 fit as well.

### S6 (should-fix). Rows carry no commit or candidate identity, although the candidate may change before the freeze

**No declaration change.**

D1 leaves `ratio_library` and `DOSE_SECOND_ORDER_C` open until the freeze commit. A lane run from
a stale checkout would be read without complaint. The member names (`dose_second_order_c1`,
`_c100`) catch only some such changes. That mix would force a repeat.

Fix: write `git rev-parse HEAD` and the candidate constants into every row. In `load`, require a
single value per run, and require it to equal a commit given on the `full` command line.

## Nits

1. **Refusals untested.** The declaration says the runner's resume refusal and the
   candidate refusals are tested. Neither is. Factor the `fit` check into a pure function of
   `(arm, log)` and test it on synthetic logs. Test `run` on a file that holds a line of another
   arm.
2. **Two synthetic witnesses are weak.**
   - Reading 2 passes through its escape, since H2 is H3's copy. Nothing tests that reading 2
     fails a first-order remainder.
   - The B1 test cannot tell `max(net(H1), net(H3))` from `net(H3)`. Add a case with H1 above
     O by more than 0.02 and H2 equal to H1.
3. **Seed test range.** `test_every_arm_shares_each_draw...` checks distinct seeds for
   r < 400, but the full run goes to 1,599. The states are 32-bit, so the collision chance is
   about 0.1%. Extend the range to 1,600 plus the pilot.
4. **Declared R not tied to the pilot.** The `full` command line takes R freely. Freeze the
   pilot's `size` output into the declaration and have the reader check it.
5. **No oracle stop on the pilot.** `pilot()` does not apply the oracle stop's var_R and mean R
   to H3. At 50 draws they are already informative (SE of mean R/√V is about 0.016).
6. **Frame pairing unchecked.** The reader does not verify that paired arms share frames. Check
   that `pn_d0` is equal across arms per replicate.

## Probe files (this directory)

- `indep.py`: independent constants, block stability, and the 2,000-to-8,000 proxy ratios.
- `blocks.npy`: the 8 matched blocks' SDs.
- `sizesim.py`: `size` on the matched pseudo-pilots, and its sensitivity to the ratio.
- `tails.py`: tails of law H against the matched law.
- `ostop.py`, `ocorr.py`: the oracle stop on the round-1 H3/H5 probes.
- `h1fit.py` and `h1fit.log`, `h1design.py` and `h1design.log`: the H1 ensemble log (probe seed
  `7_990_001`).
