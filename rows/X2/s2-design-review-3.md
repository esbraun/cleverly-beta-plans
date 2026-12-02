# X2 S2 `replicate-weight-ltmle`: pre-run design review, round 3

Reviewer: independent pre-run review (Opus), 2026-12-02. Read-only. Code: tmle
`claude/project-thread-fx9gox` at 8a5be773 (HEAD equals upstream, tree clean). I read the
diff of 8a5be773, all of `tests/studies/replicate_weight_ltmle.py` and
`replicate_weight_ltmle_properties.py`, `tests/canonical/declared_run.py`, the new
`regenerate.py`, the shared driver's `main`, `_regenerate` and `_property_artifacts`, the primary
performance gate (`tests/studies/evidence/performance.py`), and S1's `RED_READING`. Scratch:
`/tmp/claude-0/-home-user/9d4cc1e7-3023-5973-9dec-8e68a263a7eb/scratchpad/s2review3/`.

## Verdict: fix then run

The pilot reading, the extension and the sizing are sound. The primary will pass its own gates
at 1,000 replications. One blocker remains, B1: the declared run's property summary raises on
the first withheld (R) BRR refit. About 70 are expected in 5,600 draws, so the run would crash
after it has spent its whole property phase (about 3 CPU-h). The resume key holds the git
state, so a fix after the crash refits everything. Fix B1 and the two pre-verdict items (M1
and m1) in one commit, push it, then run.

---

## Blocker

### B1. `summarize_properties` raises on withheld refits, so the declared run cannot finish

`replicate_variance_verdicts.paired()` (properties module, lines 333 to 347) filters each arm to
its shown draws. It then hands those rows, still stamped `requested_replicates`, to
`paired_se_ratio_interval`. That calls `properties.paired()`, and its `_accounted_cell` refuses
any arm whose row count plus recorded failures differs from the requested count. A withheld
refit is a kept row that `_shown` has dropped, not a recorded failure. So `refit_brr` comes in
with, for example, 791 of 800 rows and 0 failures, and it raises:

```
ValueError: replicate_variance/L31__refit_brr has 791 of 800 replications and 0 recorded
failures; a cell whose gap its failure records do not explain cannot be summarised
```

**Evidence.** I reproduced it on the committed pilot rows, cut to a declared-shaped 800 draws per
arm with `requested_replicates = 800`. The script (`s2review3/props.py`) follows the driver's
own sequence: `stamp`, `set_aside`, `reconcile`, `summarize_properties`. The path runs
whenever `refit_brr` withholds at least one draw. The pilot withheld 9 of 800, and the design
expects 1.25%, about 70 of 5,600. S1 has the same code (`replicate_weight_tmle_properties.py`
lines 334 to 347), but its declared run withheld no draw, so the path never ran. No test covers
it, and the pilot never calls `summarize_properties`.

**Fix.** In S2's `paired()`, once the rows are restricted to `both`, drop the stamp columns, so
that `properties.paired` takes its unstamped branch. That branch requires the same ids exactly
once, which holds after the restriction:

```python
stamps = ["requested_replicates", "failed_replicates"]
return paired_se_ratio_interval(
    numerator.loc[numerator["replicate"].isin(both)].drop(columns=stamps),
    denominator.loc[denominator["replicate"].isin(both)].drop(columns=stamps),
    ...
)
```

I tested this fix by patching the function (`s2review3/props2.py --patch`). The summary then
completes in 1.6 s, the property accounting is empty (there are no records), and every column
is finite: `refit_brr` paired ratio 1.0080 [1.0064, 1.0096], `refit_jkn` 1.0013, and controls
1.240, 0.683 and 1.4028, each passing. At 800 draws the positives' G0 reads red, as it should at
that count. The fix touches only the reported `paired_se_ratio` of the (R) arms and the
controls' input; the controls never withhold, so their verdicts do not move.

Add a design test that runs `summarize_properties` on the committed pilot rows cut to 800
(about 2 s). It must not raise, and `refit_brr`'s `paired_se_ratio` and `withheld_draws == 9`
must be finite. Make the same fix in S1's properties module, or record it as a latent defect.
S1's committed artifacts do not reach this path, so its result does not move.

---

## Major

### M1. The G0 finite-sample clause of `RED_READING` can never apply at R = 5,600

The clause reads: "a red G0 row is a finite-sample red only when the 99% interval of its SE
ratio **contains** c4(31) = 0.992 or 1 ...". At R = 5,600 the SD of the SE ratio is 0.0095
(`s1.se_ratio_sd(5600, 31, 2.96, bootstrap=True)`), so the 99% half-width is about 0.0245.

- A row is red on the low side only when its interval's lower end is below 0.93. The centre is
  then at most about 0.954, so the upper end is at most about 0.979, below 0.992.
- A row is red on the high side only when its upper end is above 1.07. Its lower end is then at
  least about 1.021, above 1.

So no red G0 row can meet the clause. Every red G0 row, a chance red included, reads as a defect
suspect, and the reading names no outcome when the diagnosis then finds no defect. S1 avoided
this by having the interval **meet** a band, `[oracle (1 - a), oracle (1 + a)]`, rather than
contain a point.

The chance of a red is small, not negligible. The predictive G0 passes of 0.991, 0.999 and 0.993
for the sized arms give a family false red of about 2%, and the clause is read only then. It
must be settled before the run, because the clause is frozen once a verdict exists.

**Fix (pick one, before the run):**
- (recommended) Use S1's form: "meets `[c4(31) (1 - a), c4(31) (1 + a)]`" with `a = 0.025`, S1's
  `in_sample` allowance. That band is [0.967, 1.017]. A chance red near 0.95 meets it, and a
  ratio of 0.94 or below, a real miscalibration, does not. Record `a` in `CONFIGURATION`, and
  reuse `s1.finite_sample_red(row, c4, a)` if you want a machine reading.
- Or state the strict rule plainly: "a red G0 row is a defect suspect; at R = 5,600 an interval
  outside the band cannot contain c4(31)". Then add what a diagnosis that finds no defect leads
  to (reporting, with an owner row).

The coverage half of the clause, "upper end at or above 0.95", has a smaller coupling. The
all-draw coverage of `refit_brr` counts withheld draws as misses, at 0.944 on the pilot. At
5,600 draws its 99% upper end is about 0.952, so a coverage near 0.940 alone would fail the
clause. Consider reading the clause on the shown draws for (R) arms, or say that the `refit`
clause governs that case.

---

## Minor

**m1. The `PILOT_READ` comment misstates the allowance.** It says "withheld (R) BRR 9 of 800
(allowance 17)". `pilot-reading.csv` and `withheld_allowance(800)` both give **21**; 17 matches
no draw count (400 gives 12, 791 gives 20). The first pilot also had two short arms: `refit_jkn`
read 0.8998 as well as (L) at 0.881. The comment names only (L). Fix both; the comment is the
declaration's record of the reading.

**m2. The module docstring still says "Status: declared, not yet piloted."** Update it to
"declared, piloted and read (PILOT_READ); not yet run".

**m3. `RED_READING` has no clause for withheld refits in the declared run.** The declared rule
does not gate the withheld count; only G1's misses reflect it. Add: an (R) arm whose withheld
count exceeds `withheld_allowance(5600) = 106` is read under the `refit` clause (withdrawn,
experimental), whatever G1 reads. This matches the pilot rule. At the pilot's 1.1% share, a
count above 106 is out of reach unless something changed.

**m4. The `frozen` clause lists fewer items than S1's.** Add "reference (c4(31)) and allowance"
(and "fold count") to match S1's `fixed`.

**m5. The post-pilot test accepts any extension factor on each part separately.** It checks
`min == start` and `max + 1` in `{stop, 2 stop}` part by part. Also assert
`len(drawn) == drawn.max() + 1` (no gaps), and that every part used the same factor (the rule
doubles each part). The committed files meet both.

---

## The checks requested

### 1. The pilot reading supports "declare", and the comment states it (apart from m1)

- The first pilot (c8a4af41, recomputed from its rows) read `extend`. Its short arms were
  `linearized_brr` at 0.881 (centre 0.9708 ± 0.0107) and `refit_jkn` at 0.8998. Each has
  `plausible_pass` 1.0, and every other check passed. "Extend" was the declared outcome.
- The extension (f0604fba) holds 8,000 (L) and 800 (R) draws. Its first 4,000 (L) and 400 (R)
  draws are byte-identical to the first pilot's (max |Δ| 0 on estimate and SE, 20,800 matched
  rows), and its replicates run without gaps from 0 to 7,999 and 0 to 799. The design test
  recomputes the reading files exactly. The reading:

  | arm | centre ± SE | G0 pass | coverage | withheld / allowance | bias (all, SD) |
  | --- | --- | --- | --- | --- | --- |
  | linearized_brr | 0.9838 ± 0.0080 | 0.991 | 0.949 | 0 / 146 | +0.025 |
  | linearized_jkn (identity) | 0.9838 ± 0.0081 | 0.990 | 0.949 | 0 / 146 | +0.025 |
  | refit_brr | 0.9945 ± 0.0091 | 0.999 | 0.944 | 9 / 21 | −0.010 |
  | refit_jkn | 0.9851 ± 0.0080 | 0.993 | 0.953 | 0 / 21 | −0.010 |

  Controls: 0.682 (below 0.80), 1.241 (at least 1.10), 1.4028 (above 1.20). Every check passes,
  so the next step is `declare`.
- The two halves of the (L) draws read 0.971 and 0.998. They differ by 1.7 SE of the
  difference, which is ordinary noise. Kurtosis is 2.96, and the centre sits as expected under
  c4(31) = 0.992.

### 2. The extension followed the declared rule

It doubled each part once, 4,000 to 8,000 and 400 to 800, which is within
`PILOT_EXTENSION_CAP = 2`. It kept the "pilot" stream and was read by the same declared
functions. The post-pilot test accepts it; the pilot tests pass (7 passed, 0.9 s). See m5 for
the hardening.

### 3. `RED_READING` is declared before any verdict

It is committed at 8a5be773, before the run, and recorded in `CONFIGURATION["red_reading"]`,
so the manifest carries it. Compared with S1, S2 rightly drops `power_fallback`,
`reporting_only` and `df_floor` (one cell at df 31, no oracle, no fallback). It keeps `refit`,
`control` and `frozen`, and adds `identity`. The gap is the G0 clause (M1), plus m3 and m4.

### 4. The regenerate script, the declared form, and the primary's gates

- `regenerate.py` hands `declared_run.run` the study module, the properties module and `here`.
  The run reads `STUDY` (slug, extra and property artifacts, `comparator_state`),
  `PRIMARY_REPLICATES`, `PRIMARY_N`, `draw_and_fit` (returns a `PhaseResult` and refuses
  without `PILOT_READ`), `CONFIGURATION` (pilot hashes and red reading included), and from the
  properties module `generate_property_rows`, `summarize_properties`, `PROPERTY_WITNESS`,
  `FAILURE_BOUND` and `PROPERTY_RULES`. All are present. The smoke covered everything up to
  the manifest except the property phase, and B1 sits in that phase.
- Modules: the transitive set the provenance test computes from the runner and properties
  modules is a subset of `STUDY.modules`, with no gap. `regenerate.py` and `declared_run.py`
  need not be listed; S1 lists neither.
- The primary's gates (`independent_performance_tests`: a 99% Student bias interval inside
  ±0.25 SD, an exact 99% coverage lower end at least 0.90, and a 99% bootstrap SE-ratio
  interval inside [0.80, 1.20]) suit a 1,000-replication primary. I ran (L) BRR on 5,000
  off-stream draws (`review3-primary` 1,000 and `review3-b` 4,000; not the primary's seeds),
  through the same gate function:

  | estimand | R | bias (SD) | coverage [99% low] | SE ratio [99% CI] | passes |
  | --- | --- | --- | --- | --- | --- |
  | ATE | 1,000 | −0.004 | 0.948 [0.927] | 0.988 [0.931, 1.049] | yes |
  | ey[always] | 1,000 | +0.032 | 0.935 [0.912] | 0.966 [0.913, 1.023] | yes |
  | ey[never] | 1,000 | +0.051 | 0.944 [0.923] | 0.957 [0.903, 1.020] | yes |
  | ATE | 4,000 | −0.017 | 0.951 | 1.011 | yes |
  | ey[always] | 4,000 | −0.037 | 0.950 | 1.014 | yes |
  | ey[never] | 4,000 | −0.024 | 0.949 | 0.987 | yes |

  The coverage floor needs at least 925 of 1,000 covered. At a true coverage of 0.947 that
  fails with probability 0.13% per estimand; at 0.94, 2.2%. The bias interval's half-width is
  about 0.08 SD against a 0.25 margin, and the SE-ratio interval about ±0.06 against ±0.2.
  Neither gate is close. The joint primary false red is about 0.5%. The smoke's failure at 4
  replicates is expected: a Clopper–Pearson lower end of 0.27 at 4/4, and a wide bootstrap
  interval.

### 5. Wall time

Measured CPU per key on the extension: (L) part 0.120 s, (R) BRR 0.615 s, (R) JKn 1.220 s, so
1.955 s per draw. The property phase is 5,600 draws, about 10,950 CPU-s or **3.0 CPU-h**. The
primary is 1,000 × 0.05 s, about 1 min of CPU (13 s wall on 4 workers in the probe). The summary
and bootstraps take under a minute. On 4 cores with thread variables at 1, expect **about 50 to
60 min of wall time**, against a 6 CPU-h budget. No sharding is needed. Pass `--jobs 4` and
`OMP_NUM_THREADS=OPENBLAS_NUM_THREADS=MKL_NUM_THREADS=1` (and the other `THREAD_VARIABLES`),
which the guard requires.

### 6. Other ways the run could fail or give an unreadable result

- B1 is the only crash I found. No pilot fit recorded a failure (there is no
  `pilot-failures.csv`), so the property accounting path that runs with records is unexercised
  on real rows. A lost key is unlikely.
- Every positive's G1 and G2 have wide margins at 5,600: the coverage lower end is about 0.936
  for `refit_brr` and 0.940 for the others, and the bias interval is within ±0.06 SD. Each
  control's interval is far from its threshold. G0 is the only gate with a real red chance,
  about 1% per sized arm, which is where M1 matters.
- After the run, `docs/technical-reference/method-evidence/replicate-weight-ltmle.md` and the
  registry entry do not exist yet. They belong to the registration PR, and the run does not
  need them (the smoke wrote a manifest without them).
