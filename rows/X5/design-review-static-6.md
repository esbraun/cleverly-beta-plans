# mediation-static (X5): pre-run design review, static 6

**Verdict: fix-then-run.** There are 2 blockers, 2 majors, 4 minors and 3 nits.

- Both blockers are in the run driver. The declared run command stops before it fits anything,
  so neither blocker can produce a wrong result. Both fixes leave results unchanged and touch no
  fit code.
- The pilot needs no re-run. Its draws reproduce exactly at 7968dcd82 (below), and the fixes do
  not move them.
- The two majors are declaration text that must be settled before the run: the honesty of the
  three `DIAGNOSED` entries, and an unstated designed red chance in `root_n_and_efficiency`.

Scope: cleverly-tmle `claude/project-thread-6opwy9` at 7968dcd82, read only. I checked it against
plan rev 8.9 5.1 to 5.3 and 8 PR 1 steps 5 to 7, guide/studies.md ("Design rules", "Red cells",
"Sizing", "Where a study runs", "Nuisances in estimator studies") and guide/decisions.md
(2026-11-30). I also read design reviews static-1 to static-5 and the static-2 pilot outputs
(plans 68a0ba1a, with the raw lines at `/home/user/x5-pilot/`).

Probes and their outputs are in `rows/X5/scripts/design6/`, and they total well under 0.3 CPU-h:

- `test_mediation_static_design.py`: 141 passed.
- `mediation_static_pilot classify` passes `ready()`.
- One 2-replicate driver smoke went into scratch.
- Six draws were refitted from their seeds.

## What holds

| check | result |
| --- | --- |
| Pilot reproduces | `summarize` and `summarize_calibration` on the raw lines reproduce the four committed CSVs to their 6-decimal rounding. The plans copies are byte-identical to the cleverly-tmle copies. Refitting S calpilot replicates 0 and 5,000, S0 calpilot 15,999, the S engine draw 7 (36 fits) and S rung draw 3 from `seeds()` at HEAD gives differences of exactly 0 (`reseed.py`, `reseed2.py`). So the pilot ran under root `static-2`, and the declaration commit's fit code is the pilot's. |
| Seed streams | Pilot streams read `x5s-pilot/static-2`, `x5s-calpilot/static-2` and their `-fit` streams. Study streams are the six of plan 5.3 (`STREAMS`, `mediation_static.py:427-437`), with `-fit` twins. No plans script and no earlier pilot drew from a study stream (grep of `rows/X5/scripts`). There are two coincidences, both 32-bit birthday collisions (nit N1). |
| Learner policy | `learners()` (`_mediation_static_law.py:871-915`) fits the correct GLMs for g, q and b, `TrueLogit` for h and r, and `TruePseudoRegression` for u and v in every cell. Only a cell's declared wrong versions replace them. `q3+L1u` uses `Lemma1Regression`. The witness swaps in exact oracle h and r, as plan 5.3 asks. The primary, rate, null and power fits all use `"truth"`. No cell reads or certifies a learner class, and there is no default-library arm, as guide "Nuisances in estimator studies" requires. |
| Robustness sizing | Every refused share is 0, so s = 0.003, the floor. No row is flagged. The largest consistent \|mean\| is 0.077 (S0 p1 nte), and the largest \|difference\| is 0.028. No b_u reaches 0.25. `size_family` gives 2,000, the floor, and no fixed path is owed. `CONSISTENT_REPLICATES = 2_000` and an empty `PILOT_READINGS` follow. |
| Demotion of S g2+b1 | iie pilot mean −0.397 own SD, bound 0.397 − 1.645/√1,000 = 0.345 < 0.377, so the plan 5.1 rule demotes it to a reading. That is the only direction the rule allows. Every other must-fail cell keeps its bound well above 0.377: the smallest is S0 h2+b3 nie at 0.579, and S0 g2+b4 nie is at 0.877. g+b stays carried by `FAILING`/`PINNED["g+b"]` in `test_remainder_mediation.py:52-61`, by the g2+b1 reading and by S0 g2+b4, as 5.3 declares. The gated robustness count 111 + 8 and the differential's switch to the first undemoted S must-fail cell (g2+p1, binding `pair_collapse`) are correct. |
| Must-fail discrimination | At R = 2,000 the smallest gated control mean is 0.631 own SD, so P(discriminated) ≈ 1. The plug-in reads −14.9 own SD on S iie (−4.37 efficient SD, against the −4.38 prediction) and −12.4 on S0 nie. The targeted b3 rows are within 0.04. |
| Calibration screen | Stage 1 sends S (iie, iie_rr, θ(1,0)) and S0 (θ(1,1) at 2.9 SD, coverage 2.8 SD) to stage 2. At 16,000 draws, S iie (5.8 SD on the SE ratio, 7.4 on coverage), iie_rr (5.9, 7.1) and θ(1,0) (3.7, 4.5) are confirmed. Every other row clears, S0 included. The family-wise intervals in the commit message are right: ±3.56 bootstrap SD, and ±3.56 √(0.95·0.05/16,000) for coverage. None lies wholly below 0.952 or 0.9279, so nothing refuses. R stays 8,000: the largest ĉ is 0.578, well under 1.21. |
| Resume | Declared-run form (`declared_run.py`): rerun at the same commit with a new empty `--output`. The run reuses the primary phase and per-fit property checkpoints under `~/.cache/cleverly/runs/mediation-static/<key>/`, and `--fresh` discards them. The key holds HEAD and the tree, so the blocker fixes start a new cache. That does no harm, since nothing has run. |

## Blockers

### B1. The declared run refuses at start: a pending comparator with no `Reference`

`tests/canonical/mediation_static/regenerate.py:19` calls `run(...)` without `reference=`.
`regenerate.main` (`tests/canonical/regenerate.py:2316-2322`) raises for any study whose
comparator is pending without a `Reference`:

```text
RuntimeError: mediation-static declares a pending comparator (medoutcon) and passes no
Reference, so its manifest cannot record the declared reference sources
```

I reproduced this with the declared command and `--replicates 2` into scratch. No medoutcon runner
or image exists under `tests/canonical/`.

**Fix.** Declare a placeholder `Reference` for medoutcon, as `mtp_pricing_censored/regenerate.py`
does for its pending lmtp comparator: a named image tag at the pinned medoutcon commit and a
runner file whose bytes the manifest records as declared sources. Then pass it to `run`. The R
runner hash is gated (CLAUDE.md), so the runner file must be its committed bytes. The
alternative is a harness change that lets a pending comparator name no sources, but that is a
wider change than this study needs.

### B2. `mediation_static` has no `PRIMARY_N`

`regenerate._arguments` reads `study.PRIMARY_N` (`regenerate.py:991`), and the module defines
only `PRIMARY_REPLICATES` and `N` (`mediation_static.py:401`, `:195`). With a placeholder
`Reference` monkeypatched in, the smoke next fails with `AttributeError: ... no attribute
'PRIMARY_N'`.

**Fix.** Add `PRIMARY_N = N` beside `PRIMARY_REPLICATES`.

With both patched in scratch (`scripts/design6/smoke_run.py`), the 2-replicate smoke runs the
primary phase and writes `summary.csv`, `performance-tests.csv`, `replicates.parquet` and
`manifest.json`. It then stops on the primary performance gates, as a 2-replicate smoke must.
`hasattr` guards the other study hooks the driver reads (`extra_artifacts`,
`reference_artifacts`, `routed_performance`, `scientific_failures`), so they are optional.

A smoke run skips the property phase, so it remains unsmoked through the driver. Guide "The
path of a study" step 3 asks for a driver smoke with at least two replicates per group before
the brief. After B1 and B2, run `generate_property_rows(budget=2)` (or a `payloads(cap=2)` fit
loop, about 126 fits) and read its summary before the brief.

## Majors

### M1. The three `DIAGNOSED` entries get the numbers right but not the mechanism

`mediation_static.py:323-357` (`_S_LIMITATION` and the three entries). I checked the stated
numbers on the 16,000 stage-2 draws of law S (`se_decomp.txt`, `se2.txt`). Units are the
efficient SD at n = 2000.

| row | SD/eff | mean SE/eff | RMS SE/eff | RMS SE / SD | coverage | sd(z) | CV of SE | median SE/eff |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| θ(1,0) | 1.013 ± 0.006 | 0.992 | 1.010 | 0.997 | 0.942 | 1.032 | 0.19 | 0.952 |
| iie | 1.016 ± 0.006 | 0.984 | 1.016 | 1.000 | 0.937 | 1.046 | 0.26 | 0.928 |
| iie_rr | 1.016 ± 0.006 | 0.982 | 1.009 | 0.994 | 0.938 | 1.045 | 0.24 | 0.935 |
| ite (light tail) | 1.008 | 1.009 | 1.009 | 1.001 | 0.948 | 1.000 | 0.02 | 1.007 |

**What is right.**

- The empirical SD is 1.3 to 1.6% above the efficient SD.
- The RMS SE matches the SD to 0.0 to 0.6%, so the IC variance is unbiased in expectation.
- The mean SE is 1 to 2% below efficient. That gives SE ratios of 0.968, 0.967 and 0.979.
- The estimates themselves are near-normal (kurtosis 3.3 to 3.4).

**What is wrong or misleading.**

1. **The static-1 citation now contradicts the static-2 data.** The entry cites static-1 as
   finding "the IC-based SE 5 to 6% below the efficient SD on these rows, with the one-step on
   the same fits calibrated, so no code defect". Here is what that review actually found
   (`pilots/static-1/diagnosis-review.md` sections 2 and 3):
   - That shortfall belonged to the pooled-submodel TMLE: RMS SE/eff 0.949, so the IC variance
     was about 10% low in expectation.
   - The review said "the tail is real, but it is not the cause".
   - The review said "an estimator-level finite-sample defect is not ruled out. It is shown."
   - That finding is what led to the weighted submodel of step 5.

   Static-2 shows that this gap is gone: RMS SE/eff is 1.016. Citing the old gap as the current
   mechanism, and the review as clearing a defect, misstates both.
2. **"The shortfall is the mean SE" explains only part of the gap.** I recomputed S iie
   coverage under three choices of SE:
   - each draw's own SE: 0.937;
   - one constant SE at the mean SE: 0.943;
   - one constant SE at the RMS SE: 0.951.

   So the low mean (Jensen) costs about 0.008, and the draw-to-draw dispersion of the SE costs
   another 0.006. The SE is strongly right-skewed: its median is 0.928 of efficient, and its
   99.9th percentile is 3.5. In the half of the draws with the smaller SE, coverage is 0.910.
3. **The same tail without estimation covers.** The pure-IC Wald interval on the same law
   (`diagnosis-review.md` section 1) has a lower mean SE/eff (0.968) than the TMLE here (0.984),
   yet it covers 0.948. So a heavy-tailed IC does not by itself explain 0.937. In the pure-IC
   mean, a draw that hits the tail moves the error and the SE together. Here corr(|err|, SE) is
   only 0.24. The residual is the TMLE's finite-sample behaviour under law S's heavy-tailed
   clever covariates. It is smaller than static-1's, and no code defect is known.
4. **The kurtosis figures have no stated source.** 1,093 and 2,751 are the kurtosis of the
   grid IC D at the truth, not of the estimates. The entry should say so.

None of this changes `ready()`, the gate or any R, because a non-empty entry is all the screen
reads. But the entry is the declared diagnosis that the evidence page draws on ("with the
heavy-tailed IC as its cause", plan 5.1), so it must be true before the run.

**Fix.** Replace the part of `_S_LIMITATION` from "static-1 found ..." onward with the static-2
facts:

- SD/eff 1.013 to 1.016;
- RMS SE/SD 0.994 to 1.000, so the IC variance is unbiased, unlike static-1's pooled submodel;
- mean SE/eff 0.982 to 0.992;
- the SE's CV 0.19 to 0.26 and median 0.93 to 0.95 of efficient.

Then state the cause as the right-skewed SE: draws that miss the tail report too small an SE,
about half through the mean and half through the dispersion. Say that pure-IC sampling of the
same tail covers 0.948, so the remaining gap is a finite-sample effect of the targeted
estimator under law S's density ratios, with no code defect known. Say also that the kurtosis
figures are the grid IC's. Repeat the corrected text in the declaration commit message, and
carry the same statement into the evidence-page limitation of plan 5.1. The commit message
already repeats the current entries.

### M2. `root_n_and_efficiency` has an unstated designed red chance of about 5% on S iie at n = 2000

The rate ladder's n = 2000 and 8000 rows are gated positives. Each needs a 99% coverage lower end
of at least 0.90 at R = 1,000 (`property_verdicts.py:378-382`). At S iie's confirmed coverage of
0.937, that leg passes with **0.949**. ide at 0.946 passes with 0.998, ite with 0.999, and the
n = 8000 rows with about 1. So the family passes with **0.946**, below the guide's 0.95
family-wise target, and the shortfall comes from the documented limitation alone.

The declaration does not state this chance. Worse, `mediation_static.py:154-156` declares that a
red rung at n above 500 "withdraws the efficiency claim for `S` and is diagnosed as a
learner-rate or variance defect". With correctly specified learners there is no learner rate to
blame, and a red that the pilot predicts is the same limitation the calibration rows document.
Under the current text, a 5% event would be routed as a suspected defect.

The primary phase is also gated, at R = 1,200 on the same coverage floor. It passes S iie with
0.983, so it needs only the same sentence.

**Fix.** Before the run, in the docstring and the declaration commit:

- state the designed pass (0.949 for S iie at n = 2000, 0.946 for the family, 0.983 for the
  primary S iie);
- declare the reading of a red S iie or iie_rr n = 2000 rung: published red, with the
  efficiency claim for that effect withdrawn. When the row's coverage interval contains the
  confirmed 0.937 and the calibration row reads calibrated, the red is read against the S
  limitation of 5.1, not as a learner-rate defect. Any other red rung keeps the current route.

This changes no margin and no R. It declares, before the run, how a predicted red is read, as
guide "Red cells" requires. Do not buy replications to clear it; that is the "Never game" case.

## Minors

### m1. The rung-500 prediction is not quoted

`mediation_static.py:151-154` says the `__n_500` prediction is the engine pilot's rung, "which the
declaration commit quotes". The commit message of 7968dcd82 has no rung numbers. Quote
`mediation_static_pilot_rung500.csv` in the corrected declaration message:

- S iie: SE ratio 0.964, coverage 0.931, SE/eff 1.025;
- θ(1,0): 1.012, 0.940, 1.021;
- every other row: SE/eff 1.03 to 1.05, coverage 0.944 to 0.964.

The n = 500 rows are controls whose "coverage resolves" clause is fixed at size, so they cannot
fail.

### m2. The declared reading omits S g+b

`mediation_static.py:131-134` still lists only g+q and q+p as pairs with no must-fail cell. After
the demotion, S has no must-fail g+b cell. Add S g+b to that sentence: carried by the exact-law
pin, the g2+b1 reading (prediction −0.40) and S0 g2+b4. The contract and step 9 docs then state
it as plan 5.3 says. The `PILOT_DEMOTED` comment already says this, but the reading declaration
is where a reader looks.

### m3. The cost figures mix two counts

`payloads()` gives **145,000 draws and 147,250 n = 2000-equivalent fits**:

- calibration 32,000;
- robustness 102,000 (51 fitted cells);
- witness 4,000;
- rate 5,250 equivalents;
- type I 2,000;
- power 2,000.

The primary phase adds 2,400. At the pilot's measured per-cell rates (`seconds`, median 0.19 and
largest 0.47 CPU-s) the work is **about 6.8 CPU-h**, so "about 6.6" holds.

But "44 CPU-h at the plan rate" is the plan's own count of 173,250, which includes the stage-1
screen that has already run. The declared work at 0.92 CPU-s is **about 38 CPU-h**. The budget
of 150 covers either.

**Fix.** Quote 147,250 plus 2,400 equivalents and about 38 CPU-h at the plan rate. Take the
cloud rate from a smoke before the brief ("Measure throughput"). The declared run cannot shard,
since it takes only `--output`, `--jobs` and `--fresh`. One runner with 4 or more cores finishes
in a few hours, well under the guide's 24-hour exposure limit.

### m4. The calibration run prediction moved and is not restated

With the static-2 readings as truth (`runpred.txt`, independent rows, R = 8,000, the run's band,
conservative and exact-coverage rules), the chance that a row reads defect suspect is:

- S iie: 0.010;
- S iie_rr: 0.025;
- every other row: below 0.001.

The family ends with no defect suspect with about 0.965. Plan 5.1 predicted 0.005 to 0.007 for
S iie. iie_rr is now the likeliest red, and θ(1,0) reads calibrated with about 1.

**Fix.** Put these numbers in the declaration message beside the `DIAGNOSED` entries.

## Nits

- **N1. Two 32-bit seed collisions.** `stream_seed` returns 32 bits, so 145,000 study draws hold
  two birthday collisions across laws: Sv truth 286 with S g1 595, and S0 truth 3,168 with S p1
  1,035. One study seed also equals one pilot seed (`coll.txt`). The colliding draws are on
  different laws, so the effect is nil. This is harness-wide, and I suggest no X5 fix.
- **N2. "RMS SE matches it" can be more exact.** RMS SE/SD is 1.000 for iie, 0.994 for iie_rr and
  0.997 for θ(1,0). Say "within 0.6%".
- **N3. The test edit could carry its reason.** `test_the_pilot_covers_every_cell_at_its_size`
  now includes `pilot.PLUG_IN`. That is correct, since the b3 plug-in rows are in the committed
  table. The commit message could say the test was first read against a real table in this
  commit.

## Would anything invalidate the run?

- B1 and B2 stop the run before any fit, so they cannot invalidate a result. They only block it.
- The pilot, streams, learners, sizes and demotion are sound, and nothing found moves a threshold
  or an R.
- M1 and M2 are declaration text. If the run went ahead without them, the two S limitation rows
  could not be published truthfully: M1 would publish a cause the data contradict, and M2 would
  route a predicted 5% red as a defect. Settle both before the run, since a reading cannot change
  after it.

## Run command, after B1 and B2 land and are pushed

```text
git status -s        # must be empty; HEAD must equal its pushed upstream
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 \
NUMEXPR_NUM_THREADS=1 python -m tests.canonical.mediation_static.regenerate \
    --output <new empty dir outside the repo> --jobs $(nproc --all)
```

To resume after a stop, run the same command at the same commit with a new empty `--output`.
`run.log` names what it reused. Record the scratch and cache paths the run prints in
`progress.md`, and keep them until the PR merges.

I verified this command up to B1 and B2, and with both patched in scratch it runs the primary
phase. I did not run it as declared, because at 7968dcd82 it refuses.
