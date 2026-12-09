# X151-F1 registered study review 1: `cluster-mass-concentration`

Reviewer: Opus (adversarial study design review), 2026-12-09. Code: cleverly-tmle
`a45a98ec` (branch `claude/project-thread-rnoq4v`). Plans head `eb6eed3b`.
Read: `tests/studies/cluster_mass_concentration.py`, `_laws.py`, `_rule.py`, `_inputs.json`,
`tests/unit/test_cluster_mass_concentration.py`; `plan.md` rev 6 (sections 3, 4, 4a, 6, 8),
`runner-brief.md`, `d2/result/d2_select-output.txt`, `inventory.md`.

Checks I ran (scratch only, nothing committed in cleverly-tmle):

- `python -m tests.studies.cluster_mass_concentration plan`: 61 cells, 236,800 replicates,
  8.97 core-h, four shards of 2.24. Powers as stated (raw J, arm mass, V0, df gate, label-Tw 1.0;
  `Krho_ik - 1` 0.940; "no condition" 0.903). Family 0.156 over 92 readings.
- A decomposition of `pass_probability`: the module's posterior predictive (`_simulate`), and the
  same simulation with the truth fixed at D2's point, each at R, 2R and 20R (table under finding 1).
- `power("no condition", R)` at 1,000, 1,600 and 2,000.
- A grep for `cmc:`, `cmc-boot` and `20261209` across `tests/` and `src/`: only the study module
  uses them; `test_seed_streams_are_distinct_and_private` already enforces it.
- `git log` between D2's library (`7fec4e78`) and `a45a98ec`: X151-F2 (#1012) and learner changes
  landed in between.

**Verdict: run after fixes.** Every fix is to the declaration (module constants, `family`, the
safety pool, owners) and to plan section 8's sizing sentence. No law, rule or fit changes. The R
changes add about 0.4 core-h. Because the declaration must be committed before the first
replicate, `RUN` moves and the runner brief's pin moves with it.

## What holds

- **Laws.** The size laws in `_laws.sizes` match plan section 4 and D2's cells (fewlarge 4 x 15%
  plus 96, ltmle5 K0 = 4.5, psu_giant0.5 1,000 + 40 x 25, geom/lnorm/pois20 renormalised draws,
  `unif2_18_J10` not renormalised as in few-cluster-point-estimands). The JK1 columns are
  delete-one with factor J/(J-1). They pass X151-F2's type-pattern check at HEAD
  (`jk1_iid_lnorm1_J60` is in the unit smoke).
- **Controls.** All seven counted mutations have a witness whose D2 reading puts the counted
  clause far from its bar, except "no condition" (finding 5). "sum w" is a unit-witness control and
  counts nothing, correctly.
- **Seeds.** Replicate streams `SeedSequence([crc32("cmc:"+cell), rep])`, bootstrap
  `crc32("cmc-boot|cell|est")`, power `[20261209, crc32(key)]`: distinct, private, tested.
- **Resume.** Checkpoints live under `<out>/<head12>/<cell>/<a>-<b>.npz`, written atomically;
  `load` refuses mixed HEADs; the run guard refuses a dirty tree. The brief pins `RUN` and checks
  `rev-parse HEAD`, so an unpushed HEAD cannot run.
- **Runner brief.** Mechanical and complete: foreground `sleep 300` polling with fallbacks, pushed
  checkpoints after poll 4 and every 6th, relaunch after restart and one relaunch on a Python
  exception, the measured-rate check at 15 minutes, report target (the row thread), the Scratch
  line, and `summarize` left to the row thread.
- **Cost.** 8.97 core-h measured at `a45a98ec`; shard balance is within a unit.

## Findings

### 1. (major) The family probability mixes D2's uncertainty with the run's noise; plan 8's sizing rule cannot be met and the module's reason for that is partly wrong

`_simulate` draws the true ratio from N(D2 point, sd_D2) and the true coverage from a Jeffreys
posterior on D2's hits, then simulates the run. So `family()` is a posterior predictive. R reduces
only the second part. Fixing the truth at D2's point separates the two:

| reading | D2 cov, ratio (99%) | R | predictive R / 2R / 20R | at D2 point R / 2R / 20R |
| --- | --- | --- | --- | --- |
| jk1_iid_lnorm1_J60 EY1 | 0.934, 0.972 (0.929, 1.017) | 4,400 | 0.52 / 0.75 / 0.96 | 0.73 / 0.99 / 1.00 |
| iid_pois20_J100 EY1 | 0.941, 0.977 (0.941, 1.018) | 4,000 | 0.80 / 0.93 / 1.00 | 0.96 / 1.00 / 1.00 |
| iid_lnorm1_J30 EY1 | 0.968, 1.072 (1.016, 1.138) | 8,000 | 0.86 / 0.78 / 0.57 | 0.99 / 0.99 / 0.96 |
| cv_fewlarge ATE | 0.973, 1.083 (1.046, 1.123) | 4,000 | 0.89 / 0.78 / 0.39 | 0.96 / 0.91 / 0.09 |
| jk1_iid_lnorm1_J60 ATE | 0.944, 0.985 | 4,400 | 0.90 / 0.97 / 1.00 | 0.99 / 1.00 / 1.00 |
| iid_pois20_J100 ATE | 0.950, 0.992 | 4,000 | 0.94 / 0.99 / 1.00 | 1.00 / 1.00 / 1.00 |
| iid_lnorm1_J30 ATE | 0.971, 1.061 (1.022, 1.107) | 8,000 | 0.95 / 0.92 / 0.80 | 1.00 / 1.00 / 1.00 |
| ltmle_re_lnorm1_J30 contrast | 0.965, 1.064 (1.021, 1.112) | 4,400 | 0.96 / 0.92 / 0.76 | 1.00 / 1.00 / 1.00 |
| iid_fewlarge ATE | 0.969, 1.069 (1.037, 1.100) | 4,000 | 0.97 / 0.94 / 0.75 | 1.00 / 1.00 / 1.00 |
| **family (88 readings)** | | | **0.16 / 0.23 / 0.02** | **0.64 / 0.88 / 0.09** |

The family at 20R at D2's point is 0.09. Almost all of that is `cv_fewlarge`: its point, 1.083,
lies beyond the 1.07 band, so a large enough run reads it red.

The rows fall into two classes, which need opposite treatment:

- **Noise-limited (class A).** At D2's point the reading passes once the run is large enough:
  jk1 EY1, pois20 EY1, and to a lesser degree jk1 ATE/EY0, pois20 ATE and ct_equal100 EY0. The
  module docstring says these sit low "from a D2 point near an edge ... not from too few
  replicates", and that doubling R cannot help. At D2's point the opposite holds for jk1 EY1
  (0.73 to 0.99) and pois20 EY1 (0.96 to 1.00). What R cannot remove is D2's own R = 2,000
  posterior width. That is a forecast of how likely a red is, not something the design can size away.
- **Truth-limited (class B).** D2 puts real mass beyond the band on the conservative side, and the
  pass probability *falls* as R rises (finding 2).

Plan 8 says the declaration "raises R in steps of 400 until [the family] is at least 0.95". On a
posterior predictive that includes class B rows, that target is unreachable at any R. The module
correctly declines to raise R, but the plan still states the rule. Under exact calibration, the
standard the project's sizing rule uses (roadmap X13: "pass probability of at least 0.90 under
exact calibration"; per row, not group-averaged), the multiplicity cost of 92 readings is
negligible. The 99% CP and bootstrap bands are not the problem, and lowering a bar is not the fix.

**Fix.**

1. Make `family()` and `plan` print three numbers per gating reading: predictive at R, at D2's
   point at R, and predictive at 20R (the limit R cannot change).
2. Size R per reading on the *point* probability: the smallest multiple of 400 that brings each
   class A reading to at least 0.99, raised only where R moves it (finding 4).
3. Require the point family over the readings that gate to be at least 0.95.
4. Publish the predictive family and the per-row forecasts as the declared expected-red forecast.
5. Amend plan 8 (rev 6.1) to say exactly this, in place of "raise R until 0.95".

Computed: with the pois20 and jk1 cells at 2R and the nine class B readings of finding 2 out of the
product, the point family is 0.973. The predictive family is 0.51, and that 0.51 is the honest
forecast.

### 2. (major) Nine readings test whether V3 is more than 7% conservative at few effective clusters; declare their owner and route before the run

The class B readings are those whose predictive pass at 20R is below 0.90 with a D2 ratio above 1:

- `iid_lnorm1_J30` EY1, ATE and EY0
- `cv_fewlarge` ATE
- `ltmle_re_lnorm1_J30` contrast and EY(never)
- `iid_fewlarge` ATE
- `re_fewlarge` ATE
- `iid_giant0.3` ATE

Each would read red through the `wide` clause (lo > 1.07). The clause fires only when the run shows
the ratio is above 1.07, so a red there is a correct finding about V3, not a design fault. Moving
the band would game it, and raising R makes it more likely. Their joint predictive pass at the
registered R is 0.62.

Plan 4a routes such a red to "diagnosis, never a rerun". By method-benchmarking's Red cells rule,
the route must be declared before the run. Without a declared route, a red here becomes an
undecided F1 blocker.

**Fix.** List these readings in the declaration as "at risk, conservative side". Name the owner row
for "V3 conservative beyond 7% at K below about 30" now, as X151-F4 and X151-F5 are named for the
ATT and mix readings. Whether X151-F6 takes it or a new row does is the row thread's choice. Declare
the reporting route: publish red under `reporting` with the owner, and word the docs "conservative
by up to X%" from the run's interval. Keep them reading under G1, not exempted. Their red is the
result the study exists to show, and its probability is the forecast in finding 1.

### 3. (major) `jk1_iid_lnorm1_J60` gates F1 on a variance F1 does not change

Plan section 6 says the JK1 replicate variance and its df are unchanged by F1; only the
`concentrated_psu_plugin` status is added. The cell's three calibration readings therefore test
today's JK1 path. Its EY1 (coverage 0.934, ratio 0.972) is the single worst row of the family
(predictive 0.52). D2 also ran at `7fec4e78`, before X151-F2 landed. F2 adds refusals only, and the
smoke shows these columns are accepted, so the readings remain comparable, but the prediction
inherits the drift.

**Fix.** Gate F1 on that cell's label/status and G3 share only. Print its three calibration
readings with the JK1 replicate-path owner, which the row thread names (X151-F2's successor or the
replicate-weight study). If the row thread prefers to keep them gating, R = 8,800 brings EY1 at
D2's point to 0.99 for about 0.21 core-h. Either way, record the choice before the run.

### 4. (minor) `iid_pois20_J100` is noise-limited at its registered R

EY1 at D2's point passes with 0.964 at 4,000 and 1.000 at 8,000; ATE moves from 0.997 to 1.000.
This is a V3-path cell, so R helps the claim F1 makes.

**Fix.** Set R = 8,000 (+4,000 point fits, about 0.16 core-h) under finding 1's point rule.

### 5. (minor) The "no condition" control sits on `MIN_POWER`

Power is 0.903 at the witness `ltmle_iid_giant0.5`'s R = 1,000. A rounding change in a library could
push `test_mutation_controls_have_power` under 0.90, which is the kind of brittleness the tooling
policy forbids. The power is 0.978 at 1,600 and 0.990 at 2,000.

**Fix.** Set that cell to R = 2,000 (+1,000 LTMLE fits, about 0.03 core-h). Update the unit test,
which asserts `R == R_WITHHELD` for it, and the 236,800 total.

### 6. (major) The pooled safety reading of plan 4a is not implemented

Plan 4a and (D-d) declare one pooled safety reading over the `iid_geom_J20` and `iid_lnorm1_J20`
arm means. The module instead makes four separate safety readings. At the registered R these have
about 66 and 160 supported replicates each, so each 99% CP upper bound clears 0.935 even at a true
coverage well below it. `family()` leaves all four out, because D2 recorded no per-reading
coverage. D2 did record the pool: 162/174 = 0.931, below the 0.935 bar.

For the pool at about 456 supported, the pass probability is 0.87 predictive and 0.99 at D2's
point. This reading is at risk and currently unforecast.

**Fix.**

1. Implement the pool as plan 4a says: one safety reading over the supported replicates of the
   four readings.
2. Add it to `family()` from D2's pool (162 of 174).
3. List it with the finding-2 readings, with an owner and route. Coverage at very low supported
   shares is X151-F6's undiagnosed part, or the row thread names another owner.

### 7. (minor) Seed derivation hygiene

For LTMLE cells, the law's integer seed is `ss.generate_state(1)[0]` from the same `SeedSequence`
that seeds `default_rng(ss)`, so the integer equals the low word of the generator's first state
word. TMLE also takes `random_state=rep`, so cells with the same J share fold assignments at the
same rep. Neither is a collision between data streams, and neither moves a reading materially.

**Fix (optional, free before the first replicate).** Take `rng_ss, law_ss = ss.spawn(2)` and derive
the fold seed from the cell's sequence.

### 8. (note) Part 2 and the few-cluster-point-estimands property rerun

Part 2's table (about 620 core-h) matches the inventory. The inventory lists about 49,000 property
cells of few-cluster-point-estimands, on the `unequal_*` laws, that F1's rule moves and that were
not drawn. If they are not rerun, the published property record describes pre-fix inference on
unequal sizes.

**Recommendation.** Include the rerun (about 419 CPU-h) in Part 2, but sequence it after this
study's verdict, because its result depends on the rule this study confirms. If it is deferred
instead, the row thread must mark that record stale in the docs, with an owner, in the same change.

## Summary of changes to the declaration

| change | cost |
| --- | --- |
| `family`/`plan`: per-row predictive, point and limit; point-family gate at least 0.95 | none |
| plan 8 rev 6.1: replace "raise R until 0.95" with the point rule | none |
| finding 2: class B readings listed, owner and route declared | none |
| finding 3: jk1 readings printed with an owner (or R 8,800) | 0 (or 0.21 core-h) |
| `iid_pois20_J100` R 8,000 | 0.16 core-h |
| `ltmle_iid_giant0.5` R 2,000 | 0.03 core-h |
| pooled safety reading, forecast from D2's 162/174 | none |

## Remediation

Declaration at cleverly-tmle `a8e33bfe54560aaab0459c1cd89ac5bfeda4e109`; plan rev 6.1; the
runner brief pins that commit as `RUN`.

1. **Sizing.** `forecasts()` gives every gating reading its predictive, point (exact, truth at
   D2's point) and limit (predictive at 20R) probability, and `plan` prints them. R is sized on
   the point probability: every gating reading outside the at-risk route reaches at least 0.99,
   and the point family (`point_family()`, the pool included) is 0.973 against the bar 0.95. The
   predictive family, 0.388 over the 85 gating readings and the pool, is published as the
   expected-red forecast. Plan section 8 (rev 6.1) and the module docstring say so.
2. **Class B.** The nine readings (`AT_RISK`) take a declared route: a red reached only through
   the SE ratio's lower end above 1.07, with the coverage lower end at least 0.92, is published as
   "conservative by up to X%" under X151-F6 and does not fail G1. Their coverage and
   anti-conservative clauses gate in full. No R raised, no band moved. Routed, each passes with
   probability at least 0.99 (unit test).
3. **JK1.** `jk1_iid_lnorm1_J60` gates on its label and G3 share only (it joins
   `G3_SHARE_CELLS`); its calibration readings are printed under X151-F2. R stays 4,400.
4. `iid_pois20_J100`: R = 8,000 (EY1 point 0.9999; 5,200 would reach 0.99).
5. `ltmle_iid_giant0.5`: R = 2,000 (power 0.99, from 0.90).
6. **Pool.** The four `iid_geom_J20`/`iid_lnorm1_J20` arm means are read as one safety reading
   (about 452 supported replicates), which gates and is in both families: point 0.991,
   predictive 0.878, limit 0.542. The bar stays 0.935. A red fails G1 and is diagnosed under
   X151-F1, since the `supported` label of those replicates is F1's rule (plan 4a).
7. **Seeds.** `replicate_seeds()` spawns three children of each replicate's sequence: the draw's
   generator, the LTMLE law's seed and the point fit's fold seed (`random_state`). Seeding only.
8. **Part 2.** The few-cluster-point-estimands property rerun (about 419 CPU-h) is a row of
   Part 2, run after this study's verdict; Part 2's total is about 1,039 core-hours.

**Cost.** 241,800 replicates (196,600 point, 39,800 LTMLE, 5,400 JK1), about 9.2 core-hours; four
shards of 302, 303, 302 and 302 units, 2.29 core-hours each.

## Confirmation

Reviewer: Opus (read-only confirmation), 2026-12-09. Code: cleverly-tmle `a8e33bfe` (on
`origin/claude/project-thread-rnoq4v`, tree clean). Plans `47019c98`.

Checks run: `git diff a45a98ec a8e33bfe` (four files under `tests/studies/` and the unit test; no
change to `src/`, to `cluster_mass_concentration_rule.py`, or to any of `BAND`,
`COVERAGE_FLOOR`, `UPPER_END`, `MIN_POWER`, `LABEL_SHARE`, `G3_SLACK`, `SAME_TOL`,
`FINITE_SAMPLE_COVERAGE`); `pytest tests/unit/test_cluster_mass_concentration.py` (32 passed);
`OMP_NUM_THREADS=1 python -m tests.studies.cluster_mass_concentration plan`, which printed
61 cells, 241,800 replicates, "no condition" power 0.990, 86 gating readings (85 and the pool),
**point family 0.973 (bar 0.95)**, predictive family 0.388, **9.16 core-hours**, shards of
302/303/302/302 units at 2.29 core-hours each. These match the Remediation and plan section 8.

**Verdict: run as declared.** No blocker or major.

| finding | status |
| --- | --- |
| 1 sizing | Fixed. `forecasts()` gives predictive, exact point (`_point_pass`) and limit at 20R; R sized on the point probability; `point_family()` excludes only `AT_RISK` and includes the pool; the unit test asserts every other gating reading at 0.99 or more. The predictive family is published as the forecast, not as a gate. Plan 8 says this, replacing "raise R until 0.95". |
| 2 class B | Fixed. `read()` routes only a red with `lo > 1.07` and `clo >= 0.92` on the nine `AT_RISK` keys, after (D-c), to "conservative by up to X%" under X151-F6. The coverage, narrow and finite-sample wide clauses still gate. No band moved, no R raised. This is decision (c)'s "both, with a docs line" (conservative side documented and not gated, coverage and anti-conservative gated). |
| 3 JK1 | Fixed as the review's first option. Owner X151-F2, readings under `reported`, cell added to `G3_SHARE_CELLS`, R stays 4,400. |
| 4 pois20 | Fixed. R = 8,000; EY1 point 1.000. |
| 5 no condition | Fixed. R = 2,000; power 0.990; unit test and total updated. |
| 6 pool | Fixed as plan 4a says. The four members leave the individual G1 readings; `pool_reading` reads one exact upper end at 0.935 over their pooled supported, non-errored replicates, with the same coverage definition as `read()`. It gates under X151-F1. Forecast from D2's 162/174: point 0.991, predictive 0.878, limit 0.542. |
| 7 seeds | Fixed. Three spawned children (draw, LTMLE law, fold seed) replace the shared integer and `random_state=rep`. This is seeding only, before any replicate. |
| 8 Part 2 | Fixed. The property rerun is a row of Part 2 (about 419 CPU-h), sequenced after this verdict; the total is about 1,039. |

Runner brief: pins `RUN=a8e33bfe54560aaab0459c1cd89ac5bfeda4e109`, checkpoint key
`a8e33bfe5456`, unit and replicate counts per shard matching `plan`. Polling, push, restart,
relaunch and report steps are mechanical and complete. The forbidden flags and actions are listed.

Minors (none blocks the run):

1. The at-risk route extends decision (c) beyond its stated premise. (c) was written for designs
   where the variance is today's to 1e-12. The nine readings are on V3, so a conservative red
   there is information about F1's variance, not about today's. Plan 4a cites (c) but does not say
   it extends it. Say so in one line, so Eric can see it in the PR body.
2. Section 10's docs line names X151-F6's conservatism only under cluster-level treatment at about
   40 clusters. If an at-risk reading routes, the docs change must add the line "conservative by
   up to X%" for those designs (few large clusters, lognormal sizes at J = 30). Record this
   obligation in section 10 or in step 12.
3. The runner brief says the per-fit rates were "measured at `RUN`". They were measured at
   `a45a98ec`, and plan 8 says so. The seed change does not move cost. This is wording only.
4. `pass_probability(..., at_point=True)` on an `AT_RISK` key, unrouted, is printed but not used.
   The `plan` printout gives no routed point column for those readings; the unit test covers it
   (0.99 or more routed).
