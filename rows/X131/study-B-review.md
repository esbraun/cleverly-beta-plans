# X131 Part B study design review: `survival-calibration-local`

Reviewer: independent study design review (Opus, medium effort), 2026-12-06.
Subject: cleverly-tmle `claude/project-thread-a3gr5k` at `1240cde3` (clean tree):
`tests/studies/survival_calibration_local.py` (driver), `..._local_properties.py`,
`_survival_calibration_laws.py` (`interaction_law`), `..._local_pilot.py` (P0, running),
`tests/unit/test_survival_calibration_local_design.py`,
`tests/canonical/survival_calibration_local/regenerate.py`; the shipped path
`src/cleverly/survival/_pit.py` (`split_test`, `local_reading`) and
`src/cleverly/survival/diagnostics.py` (`_local_reading`, `local_calibration`); the plan
`rows/X131/plan-B.md` section 5 (the header still reads "Rev 3", but progress.md says rev 4
adopted review 3). `GAMMA = 0.55` is treated as provisional until P0's summary is in.

## Verdict

**Amend then run.** The laws, the controls, the oracle seeding, the M2 wiring, the gates and the
registration mapping are sound. The driver reads the shipped path exactly. I checked this end to
end: the oracle statistic equals `local_calibration` on a fit whose record holds the true curves,
to the last digit. The pass probabilities and the family-wise number recompute. Four minor
points should be declared before the run, because "no threshold moves after a verdict is seen":

- the routing of a D-cell defect suspect;
- the withheld count on a null D reading;
- what the registration says about the global test's blindness on the selected interaction sizes;
- the wording of the scope above n = 2000.

None of them changes the statistic, the cells or the counts. They need no further review.
Clearing `DECLARATION_PENDING` still waits on P0. Its summary must set `GAMMA` and
`TARGET_TIME`; the design test enforces both.

| severity | count |
| --- | --- |
| blocker | 0 |
| major | 0 |
| minor | 4 |
| nit | 4 |

## Commands run (quoted outputs)

All runs used `/home/user/cleverly-tmle/.venv/bin/python` with `OMP_NUM_THREADS=1` and
`PYTHONPATH=/home/user/cleverly-tmle`. Scratch work was under `.../scratchpad/designB` (deleted).
No repository file was modified.

1. `pytest -q tests/unit/test_survival_calibration_local_design.py` returned
   `36 passed in 18.66s`.
2. `pytest -q tests/unit/test_study_seed_roots.py tests/unit/test_study_provenance.py` returned
   `249 passed in 29.39s`.
3. Gate arithmetic (`family_pass_probability`, `*_pass_probability`):
   ```
   gated 19
   (0.05, 0.85, 0.95, 0.05) 0.9742      (0.05, 0.85, 1.0, 0.05) 0.9989
   (0.05, 0.80, 0.95, 0.05) 0.8522      (0.055, 0.85, 1.0, 0.05) 0.9206
   size@0.05 0.99991  size@0.06 0.89654
   pow1000@.85 1.0000  @.80 0.96709  @.78 0.60787
   m1@.95 0.98758  @.93 0.61264
   ctrl@.05 1.0000  @.15 0.98677  @.17 0.68091
   P0 joint max (0.003399, p=0.783)
   O only @.055: 0.9595   @.05: 0.9994
   ```
   The plan's family-wise numbers, 0.974 and 0.999, are confirmed over 12 size, 4 power and 3
   mutation/control gates. The plan's P0 bound of at most 0.0034 is confirmed: the maximum is
   0.003399, at a true power of 0.783.
4. One smoke-stream key per kind (`cell_record` and `read_fit` on `SMOKE_STREAM`):
   ```
   O1 1.22 s {'grid_end': 1.28907, 'survival_p': 0.0281, 'censoring_p': 0.3012, 'survival_withheld': False}
   M1 1.32 s {'survival_p': 1.3e-145, 'censoring_p': 1.8e-116}
   fit s 3.47 est.random_state 1301588277 fit_seed 1301588277 True
   record grid_end 1.3003269703621578 oracle-form 1.3003269703621578
   arm code == A: True
   X equal oracle X: True
   read_fit both+M2 s 1.95
   {'survival': {'p': 7.0e-08, 'statistic': 5.27, 'global_p': 0.884, 'observed_share': 0.445},
    'censoring': {'p': 0.9986, 'statistic': -2.98, 'global_p': 0.926, 'observed_share': 0.358}} permuted_p 0.0716
   D1 key total s 4.76 True True
   ```
5. An end-to-end oracle against the shipped function. I fitted one F1 smoke key and replaced its
   record's four arrays and `grid_end` with the true curves (`dataclasses.replace`). I then called
   `local_calibration(result)` and compared it with `read_oracle("C", frame, fit_seed, None)`:
   ```
   shipped 0.6350371061870942 0.2945886914518866
   oracle  0.6350371061870942 0.2945886914518866
   fitted record grid_end 1.2924115382710784 oracle 1.2924115382710784
   ```
6. The skewness of the null terms `f_i` and their one-term Edgeworth size,
   `alpha - skew (2 z^2 + 1) phi(z) / (6 sqrt m)`, on 4 oracle draws each of C, Cc and Ch. These
   were drawn on a scratch stream, not a declared one:
   ```
   C  0  surv t=-0.39 skew=+1.08 size=0.0462 | cens t=+0.93 skew=+1.34 size=0.0453
   Cc 0  surv t=-0.06 skew=+0.63 size=0.0478 | cens t=+1.76 skew=+1.50 size=0.0448
   Ch 1  surv t=-0.24 skew=+1.51 size=0.0447 | cens t=+1.21 skew=+0.49 size=0.0483
   (all 24 runs: skew +0.42 to +1.56, implied size 0.0446 to 0.0485)
   ```
   The skew is positive in every run. That makes the studentized one-sided upper tail
   conservative, so the O cells should read 0.045 to 0.05 and pass with probability about 1.

## Findings

### m1 (minor). A D-cell defect suspect is "routed like a red cell" with no stated route

**Where:** plan section 5, "Red-cell reading", last bullet. Driver `reading_verdict` (`:698`) and
its module docstring (`:45-47`). `summarize_properties` sets `passed=False` on it.

The defect-suspect check covers more null runs in the driver than in the plan. The driver adds
the censoring run of D5, D5c and D6 and the survival run of D7; see n1. Every other red reading
has a declared consequence. This one does not say which rule it narrows, or whether it blocks.

**Remediation:** declare a route before the run. Either:
- (a) a blocker for that run's rule until diagnosed, as an O-cell red; or
- (b) the route of the same-family F cell: a single-cause D cell (D1, D3, D5, D6, D7) as F1 red,
  which leaves the rule descriptive, and a competing-risks D cell (D2, D4, D5c) as F2 red.

I recommend (a). The null of each such run is the same `C ⊥ T | x` statement that the F and O
cells test, so a defect there is not law-specific.

### m2 (minor). A withheld reading on a null D run counts as a non-rejection, the favourable side

**Where:** driver `rejects` (`:443-448`) keys on the role only. A D cell's null run has role
`READING`, so a withheld test counts as no rejection. That is the side that hides a defect
suspect. The driver docstring (`:47-49`) and regenerate.py (`:30-31`) say a withheld test counts
as a rejection "in a size reading". `either_rejects` (`:562`) also drops withheld tests, and
`gates.csv` carries no withheld count.

**Impact:** practically nil at n = 2000. A withheld test needs `s_f = 0` (the 1-to-24 smoke keys
had none), but the declared rule and the code should agree.

**Remediation:**
- Pass `cell.null(run)` into `rejects` and count a withheld null run as a rejection.
- Add a `withheld` column to `gate_verdicts`; the per-fit record already holds `{run}_withheld`.
- Add a design-test assertion that covers both.

### m3 (minor). The global test's blindness on the selected sizes is measured but not declared

**Where:** plan section 5 ("Laws", `CINT`: "the global test's blind spot"); registration ("the
scope sentence states ... the power on the declared interaction sizes"). The driver records
`{run}_global_p` per key; the design test does not read P0's `global` rates.

The case for Part B is that D1 to D4 are misses the global test cannot see. The pilot shows this
at γ = 0.55: global 0.022 on INT55, 0.03 on CINT, 0.028 on CINTc. INT55c has no reading yet. If
P0 raises a law to γ = 0.7 or 0.8, the global test may start to see the miss. A pass of D1 to D4
would then no longer show local power beyond the global test. Nothing declared says what the page
says in that case.

**Remediation:**
- Declare now that the scope sentence and the page quote the global test's rejection rate on the
  same D1 to D4 draws beside the local rate.
- Declare that a law is called "invisible to the global test" only when that rate's Wilson upper
  limit is at most a stated bound, for example 0.10.
- Have the design test read P0's `global` rate for each selected group and print or assert it.

### m4 (minor). One sample size against an open-ended scope (`n_min` 2000, no `n_max`)

**Where:** plan section 5, "Registration"; `check_scope_containment`
(`_interpretation.py:2863-2969`) accepts `n_max=None`.

For the O cells, the size above 2000 follows from the theory: the Edgeworth term shrinks as
`m^{-1/2}`, and item 6 shows it is conservative here. The F-cell effect is different. Plan section
2.4 says it does not vanish with n, and that its direction is "measured, not proved". It is
measured at n = 2000 only. The default regressor's capacity is fixed (100 iterations, 15 leaves,
`min_samples_leaf` 40), so the plan's `q` does not grow with n. The argument therefore extends,
but nothing measures it. This matches Part A's precedent, and the framework allows it, so it is
not a blocker.

**Remediation:**
- The scope sentence and the method-evidence page say "measured at n = 2,000". They also say that
  above it the size rests on the O-cell theory and on the conservative-direction argument of
  section 2.4.
- Optionally, add an undeclared-gate reading cell of 500 fits of `C` at n = 8000, about 3 CPU-h,
  read only. It would show the fitted-curve effect keeps its sign.

### n1 (nit). The plan's table differs from the driver: D5c, and D5 to D7 read both runs

The driver splits the plan's two-law D5 row into D5 (INT) and D5c (INTc), 500 each. The counts
are the same.

D5, D5c, D6 and D7 also read both runs. Each extra run is a null run: the censoring run of D5,
D5c and D6, and the survival run of D7. Each carries the defect-suspect check, which is an
improvement.

**Remediation:** update the plan's cell table, and the driver docstring's table row
`D5, D5c ... survival (saturated signal)`, to name D5c and list both runs.

### n2 (nit). The plan header reads "Rev 3"

The driver, the properties module, the design test and regenerate.py all cite "plan-B rev 4".
**Remediation:** bump the header.

### n3 (nit). The budget figures are stale

regenerate.py (`:34-35`) and plan section 5 assume 4.9 s per fitted key and about 29 CPU-h.

| item | measured |
| --- | --- |
| F key, smoke | about 6 s |
| D1 key with M2, my single-thread run | 4.76 s |
| O key | 1.22 s |

At 6 s per fitted key the run is about 16,000 × 6 s + 9,500 × 1.3 s + 1,000 × 3 s, which is
about 31 CPU-h. Two 4-core shards take about 4 h. **Remediation:** update both texts to the smoke
timings.

### n4 (nit). The family-wise product treats M2 as independent of D1

M2 reads D1's fits, so the two gates share data. M2 passes with probability about 1 at the pilot
rate of 0.011, so the product is unaffected. **Remediation:** a docstring clause in
`family_pass_probability`.

## Checks with no finding

- **Null laws.** Every law draws `T1`, `T2` and `C` from independent exponentials given
  `(A, L1, L2, L3)`, so `C ⊥ T | x` holds exactly (`_survival_calibration_laws.draw`). `X`
  holds every covariate that either hazard reads.
  - The O cells read the true curves, so each run's null is exact.
  - Each F-cell run is null up to the fitted-curve effect the plan describes.
  - `Cell.null` marks exactly the runs whose model is main-terms Cox. INT55's and INT55c's
    censoring runs are null, as are CINT's and CINTc's survival runs. The design test holds this.
- **Power laws.** The omitted `γ L1 L2` is symmetric in `L1` and `L2`, which are independent
  N(0, 1), so its marginal shift is small. In the pilot the global test rejected 0.022 (INT55),
  0.03 (CINT) and 0.028 (CINTc), and the local test 1.00, 0.94 and 0.944. My D1 smoke key read
  local `t` = 5.27 against a global p of 0.88. INT55c waits for P0 (m3).
- **M1** (`same_half`, true curves of C) trains on the rows it tests. The pilot read 40 of 40
  and my smoke key `p` about 1e-145 and 1e-116. It shows that a lost split would turn the O gates
  red. The floor of 0.90 at R = 500 passes with probability 0.988 at a true rate of 0.95.
- **M2** (`permute_x` on D1's fits) uses the same split seed and the same model seed as D1's
  survival run. The permutation comes from a child of the split seed (`_pit.py:637-639`), so the
  control is paired with D1's run. The global bin-shift caveat holds: a permuted `X` leaves only
  the intercept, so M2 rejects in proportion to INT55's global miss. That is 0.022 globally and
  0.011 for M2 in the pilot, well under the 0.20 ceiling. A leak through the rows, such as a
  training set that includes test rows, survives the permutation and would turn M2 red. The
  target failure is visible.
- **The O cells measure the statistic's own size.** The Edgeworth reading (item 6) and the pilot
  (0.050 and 0.050 on 400 draws, sd of `t` 1.02 to 1.04) predict about 0.045 to 0.05. At 0.055
  the six O gates would still pass jointly with probability 0.96.
- **F cells.** Their gate is only an upper limit. The plan says the F cells cannot see a
  moderate defect of the statistic and makes the O cells binding.
- **Replications and pass probabilities.** The size gates at R = 3000 pass with probability
  0.9999, 0.993 and 0.897 at true rates of 0.05, 0.055 and 0.06. The power gates at R = 1000 pass
  with probability above 0.9999 at 0.85 and 0.967 at 0.80. The family-wise numbers are 0.974 and
  0.999 (item 3). At a common true power of 0.80 the family-wise number would be 0.852. P0's rule
  of 170 of 200 keeps the joint risk at 0.0034 at worst, so this is acceptable.
- **Seeds and streams.**
  - `SEED` 2026120631 and `RESAMPLING_SEED` 2026120632 differ from Part A's 2026120231.
  - The streams `x131b-<cell>` differ from Part A's `x131-<cell>`.
  - The smoke stream and P0's stream are separate. P0 uses Part A's root on the `x131b-p0`
    stream, and the design test checks that its sample seeds are disjoint from every declared
    key's.
  - Oracle seeding: `_oracle_regressor(fit_seed, index)` reproduces
    `SeedSequence([seed, 131, index]).spawn(2)` and `seed_unset`. The fit's
    `estimator.random_state` equals `fit_seed` (item 4), and the end-to-end comparison is exact
    (item 5).
  - `test_study_seed_roots` passes.
- **The driver reads the shipped path.** `read_fit` calls `diagnostics._local_reading(result,
  run, None, None)`. That is the body of `local_calibration`, whose only other work is argument
  validation. The fit's `X` equals the oracle's `X`: the arm code equals `A` (item 4). The fit's
  `grid_end` equals the oracle's cut, the largest observed time at or before `t80`.
  `top_deviation` is computed the same way on both paths.
- **M2 wiring.** `cell_record` sets `permuted=True` only for D1. `_readers` writes `M2__survival`
  from D1 keys. `gate_verdicts` reads M2 from group D1. `fit_records` excludes M2 rows. A lost D1
  fit loses both cells' rows (`_cells_of`). A withheld permuted reading counts as a rejection, the
  unfavourable side. The design test holds all of this.
- **Red-cell mapping against `check_scope_containment`.**
  - Outcome family is the only categorical axis that varies across the cells. Survival is covered
    by F1 and F3 and by power D1 (or D3). Competing risks are covered by F2 and by D2 (or D4).
    `causes` is checked as a subset of the passing size cells' causes.
  - F2 red: narrowing to `{"survival"}` and `{1}` leaves F1 and F3 as the share cells.
  - F3 red: the share range is recomputed from F1 and F2.
  - F1 red: the rule becomes descriptive. The checker would accept the narrowed rule, but no
    share interval excludes C's configuration, so the conservative choice is right.
  - Power-cell narrowings and their intersections are correct.
  - The O cells are not named and are not read for shares, as declared.
- **Budget.** It is feasible at about 31 CPU-h (n3). The shards hold contiguous blocks of every
  cell, and the primary phase runs on the last shard.
- **Every check measures something.** The D5 and D5c power readings are expected to saturate
  (pilot `t` 8.2 and 5.0). They are readings that tie Part B to Part A's laws, where the global
  test read 0. Their added null runs carry the defect-suspect check.
- **Tiering.** The design test is in `tests/tiers.py`.

## Remediation (plan rev 5; cleverly-tmle 5380b0a7)

| finding | adopted or rejected | change | note |
| --- | --- | --- | --- |
| m1 | adopted | a D or L size reading on a correct run above the ceiling blocks that run's rule until diagnosed (plan red-cell reading, driver and regenerate.py docstrings) | |
| m2 | adopted | `rejects(p, role, null)`: a withheld test on a correctly specified run counts as a rejection; `either` counts a withheld run; `gates.csv` has a `withheld` column; design test asserts both | |
| m3 | adopted | plan Registration: the page quotes the global rate beside the local one on D1 to D4 and calls a miss invisible only under a global Wilson upper limit of 0.10 | the design test does not gate it: it is a wording rule read at registration |
| m4 | adopted, with the optional cell | the scope sentence says "measured at n = 2,000"; new reading cell L1, law `C` at `n = 8000`, 500 fits | L1 costs 7.9 CPU-h (57 s a key), more than the review's 3 CPU-h estimate; kept on statistical merit, since the scope has no upper limit on `n` |
| n1 | adopted | plan table: D5 and D5c, D5 to D7 read both runs | |
| n2 | adopted | plan header rev 5 | |
| n3 | adopted | budget at the smoke's costs, about 39 CPU-h with L1 | |
| n4 | adopted | `family_pass_probability` docstring notes M2's dependence on D1 | |
