# X151-F5 D3 declaration: library fits that select the floor

Development study D3 of [the fix plan](../plan.md), rev 4.1, section 6 (step 4 of section 8).
Owner: X151. Status: declared and smoked, not run. Library: cleverly-tmle `a8e33bfe` (full hash
`a8e33bfe54560aaab0459c1cd89ac5bfeda4e109`), with no library change. Plans run commits, recorded
in [runner-brief.md](runner-brief.md):

- `RUN` = `9c733212` (`9c733212db63bcc9aaf71992b59404b010375ec0`): the commit that holds `d3/` (driver, cells, laws, truths, routed set, rule). It is
  committed before the first D3 replicate. Phase A runs at it.
- `RUN_SL`: the later commit whose only change under `d3/` is `decisions.json` recording
  `"E2": "fund"`. Phase A-SL runs at it, and only if E2 is funded.
- `RUN_B`: the later commit whose only change under `d3/` is `detector.json`, written by
  `d3_select.py detector`. Phase B runs at it.

Runner brief: [runner-brief.md](runner-brief.md). Smoke record: [smoke.md](smoke.md).

The rule is the plan's: section 6 item 5, rules 1, 2, 3 and 6, as `d3_select.py` applies them.
This file records what the plan leaves to the implementation. Where the plan text and this file
differ, the plan's text wins and the difference is a defect of this file.

## Question

Which candidate F in {60, 80, 100, 120, 150} (then 200, 300 under rule 6) is the smallest that
passes rules 1-3 on fresh `C=1` library fits? Does the default SuperLearner raise it? Does a
bootstrap variant qualify for the registered study? If no candidate passes, or the first one that
does not fail is unresolved, no floor is shipped and the plan returns to review. No cell is rerun
and no rule is reread to change that outcome.

## What is fixed before the run

- **Laws** (`d3laws.py`): n = 2000, W ~ N(0, I_6) as S1's `_law`, D2's outcome law without a
  cluster effect. The families are mix (k, hi, lo), smooth and mirror (g_min, b), weighted (mix30
  with weights exp(σz) × fac in the low clusters, normalized to mean 1), 3-arm, and D2's
  `iid_equal100` and `ct_equal100` drawn by D2's `point_draw`. Each law is as plan section 6
  item 1 states it.
- **Cells** (`d3cells.py`; `python d3cells.py` prints them and writes `cells.json`):

| phase | block | cells | R a cell | unit | fit |
| --- | --- | --- | --- | --- | --- |
| A | `C=1` ladder | L{0.01, 0.02, 0.03, 0.04, 0.05, 0.07, 0.10, 0.12} × {id, noid} (16) | 2000 | 250 | cross-fitted |
| A | mix6 | mix6_id (ATE only), mix6_noid (2) | 2000 | 250 | cross-fitted |
| A | ATT ladder, lo 0.02 | ATT30 hi {0.85, 0.8, 0.7} × {id, noid}; ATT30 hi 0.6 noid; ATT15 hi 0.8 noid (8) | 2000 | 250 | cross-fitted |
| A | smooth | S(g_min, b) at (0.01, 2), (0.01, 4), (0.02, 2), (0.02, 3), (0.02, 4), (0.03, 3), (0.04, 4) (7) | 2000 | 250 | cross-fitted |
| A | mirror | SATT at (0.01, 3), (0.02, 2), (0.02, 3), (0.03, 3) (4) | 2000 | 250 | cross-fitted |
| A | weighted | W (lo 0.05), W0.16; σ 0.5, fac 1.5; ey0, ey1, ate (2) | 2000 | 250 | `cross_fit=False` |
| A | 3-arm | A3 (p_low 0.03), A3_0.12; p_high 0.2, shift 0.3; every arm mean and contrast against arm 0 (2) | 2000 | 250 | `cross_fit=False` |
| A | controls | iid_equal100, ct_equal100 (2) | 2000 | 250 | cross-fitted |
| A | bootstrap pilot | BOOTis and BOOTcf on L0.02_id, L0.02_noid, mix6_noid (6); `n_bootstrap=200` | 600 | 50 (is), 25 (cf) | in-sample, cross-fitted |
| A-SL | SL count pre-pilot | SLpre_L{0.03, 0.04, 0.05, 0.07}_noid, default `TMLE()` (4) | 10 | 10 | default |
| A-SL | SL mix6 | SL_mix6_noid, report-only (1) | 300 | 10 | default |
| B | SL detector | SLdet_noid at the lo in `detector.json`; ATE, EY1 (1) | 600 | 10 | default |

  The 43 `C=1` cells have 158 cell-estimands. The no-id ladder, ATT ladder, mix6 no-id, smooth
  and mirror cells read the ATT. With `id` the ladder and ATT ladder read the ATE, EY1 and EY0.
  mix6 with `id` reads the ATE only. Phase A totals 452 units and 89,600 replicates (86,000
  `C=1`, 3600 bootstrap). Phase A-SL is 34 units and 340 replicates, and phase B is 60 units and
  600 replicates.
- **Learners**: D2's (`LogisticRegression(C=1)` for g and Q) in phase A. Phases A-SL and B use
  the library's default `TMLE()` SuperLearner. The library's default bounds apply throughout.
- **Truths** (`truths.json`, `python d3.py truths`): Gauss-Hermite quadrature
  with 120 nodes in each of w0, w1 and w3, the only covariates that Q and g read. The plan said
  "computed by Monte Carlo before the run". The quadrature is more exact. It agrees with D2's
  Monte Carlo truths to 3e-5 on the shared laws. The two controls take D2's `truths.json` values.
  The weights are independent of (W, Y^a), so the weighted truths equal the unweighted ones. The
  detector cell's truths do not depend on lo (the mix truths read only W), so they are fixed now.
- **Seeds**: replicate `rep` of cell `c` uses `SeedSequence(crc32("x151-f5-d3"),
  spawn_key=(crc32(c), rep))`. That is exactly the rep-th child that `.spawn` gives of the cell's
  sequence (entropy `crc32("x151-f5-d3")`, spawn key `(crc32(c),)`). Its `spawn(2)` children seed
  the data draw (`default_rng`) and the learners' `random_state`. Every earlier X151 seed, D2's
  `SeedSequence([crc32("d2:" + c), rep])`, D1's prefixes and the F5 probes' integer seeds
  (`default_rng(300 + s)`, `default_rng(20261209)`), has an empty spawn key, so the pools are
  disjoint by construction. The smoke used the seed names `x151-f5-d3-smoke` and
  `x151-f5-d3-smoke-ctl`, and the selection's bootstraps use `x151-f5-d3-select`. All are distinct
  from the run's. `test_d3_select.py` checks the spawn equivalence and the disjointness from D2.
- **Checkpoints, keyed on commit**: each unit (a cell's replicates [a, b)) is written atomically,
  to a temporary name and then renamed, to `DIR/<plans commit[:10]>_<cleverly commit[:10]>/<cell>/<a>-<b>.csv.gz`.
  A restart at the same commits skips every unit whose file exists and refits the rest with the
  same seeds. A run at any other commit writes to another key and never mixes.
- **Routed set** (`routed.json`, from `make_routed.py` on `probes/out/oc_floor2.txt` part A,
  fixed now): 43 cells and 158 cell-estimands. 59 are routed: 51 by the rule (κ p1 ≥ 450) and the
  8 of the two controls. 99 are gated. (Plan rev 4 gave "51 of the 150", which counts the rule's
  routed set over the 41 non-control cells. Confirmation 2, m3.)
- **The rule**: `d3_select.py`, its docstring and the readings below. `test_d3_select.py` (15
  tests) exercises the pass, fail, unresolved and none outcomes, each clause of rules 1-3, the
  Holm step, the bootstrap seeding, error and NaN handling, the detector's lo rule and the routed
  counts.
- **Decisions**: `decisions.json` records E2 (`null` now). Phase A does not read it. Phases A-SL
  and B refuse to run unless it records `"fund"`.
- **Run guard** (`d3.py run` without `--smoke`): refuses unless the plans files the run reads
  (this folder, D2's `d2.py`, `cells.py`, `family.py`, `truths.json`, and S1's `_law.py`) are a
  clean git checkout with no untracked files, cleverly-tmle is at `a8e33bfe` with `src` clean, no
  `--reps`, `--cells`, `--unit` or seed name other than `x151-f5-d3` is passed, and, for A-SL and
  B, E2 is `fund` (B also needs `detector.json`). Every unit row records the plans and cleverly
  commits and the seed name. Each shard writes its provenance JSON beside the units.
- **Load check** (`d3_select.py` without `--smoke`): it reads the key of the phase's pin from
  [runner-brief.md](runner-brief.md). It refuses if the pin is unset, any declared unit is missing,
  any unexpected unit file exists, a (cell, replicate, estimand) row is duplicated, or any row's
  provenance differs from (pin, `a8e33bfe…`, `x151-f5-d3`).

## Estimators and what is stored

Each replicate fits `TMLE` once on the cell's law, with the cell's learners and `cross_fit`
setting, and `id=` on the id cells only. "No id" cells are real unclustered fits. Per replicate
and estimand the unit files store: `psi`, the truth, the library's SE and interval, its label and
grid row, κ, and per arm the Kish count, the variance-share count, the bound share and the Kish
count on 1/p alone (`kishu`), each on the fitted bounded propensity (`r.nuisance.bounded_propensity`)
and on the true propensity clipped to the same bounds (the `t_` columns). The bootstrap cells add
the bootstrap SE, the percentile interval, the bootstrap label and the failed-refit count.
Errors are recorded per replicate with the CPU time. A unit holds 250 `C=1` replicates (fewer on
the bootstrap and SuperLearner cells, see the table).

## Readings of the design (where the plan leaves a choice)

1. **κ** (`d3laws.kappa`): for arm a, h = w / p_a over the rows with A = a, and κ is the Kish
   count (Σh)² / Σh². EY1 reads the treated arm and EY0 the control arm. The ATT reads h = w p_1 /
   p_0 over the control rows at the library's ATT bounds (`g_bounds_conditional`). The ATE and
   each 3-arm contrast read the minimum over the arms involved, and EY[a] reads arm a. On the
   weighted cells w is the sampling weight. Elsewhere w = 1. A NaN κ (an arm with no rows) never
   reads as supported.
2. **The 3-arm cells** are fitted without `estimands=`. Their defaults are `ey[a]` and `ate[a vs
   0]`, which `d3cells.ARM3` lists. For the rule's groups, `ate[...]` are contrasts and `ey[...]`
   arm means.
3. **The controls** are fitted without `id`, as D2 fitted them. The library reads them
   `experimental` with no grid row at `a8e33bfe` (smoke.md). Rule 3 reads κ only.
4. **The bootstrap pilot** has four variants: {in-sample, cross-fitted} × {normal reference on
   the bootstrap SE, percentile interval}. Each is judged as plan section 6 item 3 states. For
   each of the ATE, EY1 and ATT pooled over the cells: the 99% CP lower end is at least 0.92 and
   the point at least 0.935. No (cell, estimand) SE ratio has a 99% bootstrap upper end below
   0.96. mix6 with `id` is not a pilot cell.
5. **The detector's lo** (`d3_select._rung_lo`): it takes the pre-pilot rung whose
   SuperLearner-fitted median treated count lies in [1.0F, 1.2F] and is nearest 1.1F. If no rung
   lies there, lo is interpolated linearly in log median between the bracketing rungs. A target
   outside the rungs is extrapolated from the end pair and printed `EXTRAPOLATED`. Fewer than two
   rungs, or medians that do not rise with lo, stop with a return to review.
6. **The detector's tests** read the replicates with κ ≥ F_C1 only. Coverage flags when the 99%
   CP upper end is below 0.95. The SE ratio flags when r + 2.576 × (bootstrap sd of r, 2000
   resamples) is below 0.96, the normal reference of rule 1. Each flag raises F one step in
   (60, 80, 100, 120, 150, 200, 300).
7. **Errors**: an errored replicate leaves every denominator and is counted. A cell above 0.5%
   errored replicates is printed for diagnosis before selection, and the flag stops nothing by
   itself. A missing interval is not covered. The SE ratio reads the replicates with an SE.

## Readings of the rule (`d3_select.py` docstring)

1. **Bins**: per gated cell-estimand, edges F × 1.5^j while the last edge is at most the largest
   κ. Bin b holds F 1.5^b ≤ κ < F 1.5^(b+1), and replicates below F are in no bin.
2. **Rule 1**: every bin with n ≥ 200 gives the coverage p-value `binom.cdf(x, n, 0.95)` and the
   SE-ratio p-value Φ((r̂ − 0.96) / ŝ), where r̂ = mean(se) / sd(psi, ddof 1) and ŝ is the sd of r̂
   over 2000 resamples seeded by `SeedSequence(crc32("x151-f5-d3-select"), spawn_key=crc32 of
   (cell, estimand, F, bin))`. Holm runs at 0.01 over the candidate's m p-values. The candidate
   fails if Holm rejects any. With m = 0 rule 1 cannot fail.
3. **Rule 2**: per group, the b = 0 bins are pooled over the group's gated cell-estimands. With
   fewer than 400 the group is unresolved. Otherwise the group fails if the CP 99% lower end
   (`beta.ppf(0.005, x, n − x + 1)`) is below 0.92 or x / n is below 0.935.
4. **Rule 3**: both controls read κ ≥ F in at least 0.99 of their non-errored replicates on every
   estimand. A missing control estimand fails.
5. **Selection**: the candidates are taken in order 60, 80, 100, 120, 150, 200, 300. The first
   whose outcome is not `fail` is taken: `pass` there gives F_C1, and `unresolved` there gives
   `review@F`. If every candidate fails the result is `none`. Review and none both return the plan
   to review with no floor. A pass at 200 is also a return to review before registration (plan
   section 6, rule 6: no calibration cell at 200).
6. **Routed readings** are printed with coverage and CP lower end. At R ≥ 2000 a CP lower end
   under 0.92 is marked as a separate finding, filed before registration. It does not enter the
   rule.
7. **Reports** (no verdict): the per-bin table at F_C1 (at 100 if no floor), the library's label
   against κ ≥ F per family, the pilot, and the offline readings of plan section 6 item 4
   (mutation shares and coverage, and the variance-share and bound-share quintiles).

## Rule 3: ct_equal100's ATT count (correction to plan rev 4)

Plan rev 4 said the controls' counts are "about 820, so this holds for every candidate". That
holds for iid_equal100. ct_equal100 assigns treatment by cluster, and with no `id` this becomes a
spread in the fitted g. Over 500 smoke replicates its ATT κ has p1 169 and median 534. Its share
with κ ≥ F is 1.000, 1.000, 0.998, 0.996, 0.992, 0.972 and 0.902 at F = 60, 80, 100, 120, 150,
200 and 300. Its ATE share is 0.990 at 200 and 0.970 at 300 (smoke.md, "Rule 3"). The rule is
unchanged. At R = 2000 it holds with margin at F ≤ 120, sits near its bar at 150, and is expected
to fail at 200 and 300. Rev 4.1 of the plan states this. A rule 3 failure at 150 is a real
reading, not noise to waive.

## Confirmation 2 minors (plan-review-1.md), where each is fixed

- **m1** (the boundary rows' joint pass): plan section 7 now states it. Each row keeps the
  per-row predictive trigger of 0.95. The joint predictive pass of the four rows is then as low as
  about 0.81 if all four sit just at the trigger. The true pass of a row at the cap is at least
  0.995 for a true coverage of at least 0.935. A per-row trigger of 0.9875 (joint 0.951) would
  move a calibrated row (true 0.95) with probability 0.074-0.300 instead of 0.015-0.111
  (`probes/m1_boundary.py`, `probes/out/m1_boundary.txt`). The plan keeps 0.95 and reports the
  joint figure.
- **m2** (fallback budget): plan section 7 words the +5.1-5.3 CPU-hours as a conservative upper
  bound. A moved row replaces its row. At F = 100 the net is 33,600 fits against 41,200, which is
  about 1.2 CPU-hours less at 0.57 s.
- **m3** (counts on one basis): above, and in plan section 6.
- **m4** (the lo 0.05 weighted and 3-arm rows): plan section 7 marks them report-only at
  F ≤ 100. They are gated only at a floor where a selection rule admits them.
- **m5** (the boundary claim's count range): plan section 7 states that the claim covers the κ
  range the boundary rows read: the supported replicates (κ ≥ F) of their cells, where a moved row
  reads a cell with a median of up to about 1.35F.

## Smoke (smoke.md)

All 43 `C=1` cells at 20 replicates (860, 0 errors), the bootstrap pilot cells at 4 replicates
(0 errors, 0 failed refits), and one default SuperLearner fit ran. `d3_select.py select --smoke`
reads them end to end and gives `review@60`, as 20 replicates a cell must. `detector --smoke
--assume-floor 120` runs, and with one rung it stops as declared. The 15 tests pass. The smoke
also measured the costs below and found the rule 3 correction above.

## Cost

Measured at `a8e33bfe` on 4 cores (smoke.md, "Timing"): `C=1` 0.24 s a replicate cross-fitted and
0.16 s in-sample, bootstrap 4.7 s in-sample and 29.0 s cross-fitted, and one default SuperLearner
fit 155 s (`d3cells.COST`).

| phase | units | replicates | CPU-hours | plan rev 4 |
| --- | --- | --- | --- | --- |
| A | 452 | 89,600 | 22.4 (5.6 `C=1`, 16.9 bootstrap) | about 31 |
| A-SL (E2) | 34 | 340 | 14.6 | about 14 |
| B (E2) | 60 | 600 | 25.8 | about 25 |
| total | | | 62.8 | about 70 |

The plan's 31 and 70 were upper bounds. Its 0.57 s a `C=1` fit was the probe machine's figure.
Phase A's unit files total about 35 MB (about 100 bytes a stored row, 330,000 rows).

## Placement

Cloud, run-only runner threads, one per shard. Each shard is cost-balanced by `d3.py plan`:

- **Phase A**, at `RUN`: four shards of 113 units, 22,400 replicates and 5.6 CPU-hours each,
  about 1.4 hours on 4 cores.
- **Phase A-SL**, at `RUN_SL`, only if E2 is funded: two shards of 17 units, 170 replicates and
  7.3 CPU-hours each. They can run in parallel with phase A.
- **Phase B**, at `RUN_B`, after phase A and A-SL are selected and `detector.json` is committed:
  three shards of 20 units each, about 8.6 CPU-hours and 2.2 hours.

Every runner pushes its units to the plans branch `claude/project-thread-rnoq4v` under
`rows/X151/fixes/F5/d3/result/units/<key>/`. Shards write disjoint files, so a fetch-and-rebase
retry never conflicts.

## After the run

1. The row thread checks that every shard of the phase reports finished and that the phase's
   units are on the branch. The commits between `RUN` and `RUN_SL` (and `RUN_B`) must change
   nothing under `d3/` except `decisions.json` (`detector.json`) and the two markdown files:
   `git diff --stat RUN RUN_SL -- rows/X151/fixes/F5/d3 ':!*.md'`. Nobody reads a unit file before
   that.
2. `python d3_select.py select > result/select-output.txt`. The selection is the printed
   `SELECTED:` line. Its outcome is final, including `review@F` and `none`.
3. If F_C1 is a regular candidate and E2 is funded: `python d3_select.py detector` writes
   `detector.json`. Commit it, and record that commit as `RUN_B` in runner-brief.md. Then run
   phase B, and run `python d3_select.py detect > result/detect-output.txt` for the shipped floor.
   If E2 is not funded, the shipped floor is F_C1 and the registered study carries no
   SuperLearner claim.
4. Write `result/result.md` and take the floor, the pilot verdict and the D3 count distributions
   to the registered study's declaration (plan section 7). A separate finding marked on a routed
   reading is filed before registration.

## Open points for the row thread

- Eric's E2 decides whether phases A-SL and B run. If they do, `decisions.json` changes to
  `{"E2": "fund"}` in a commit recorded as `RUN_SL`, before phase A-SL starts.
- Rule 3 at F = 150 sits near its bar on ct_equal100's ATT. If 150 is the first candidate that
  rule 1 and 2 admit, a rule 3 failure there leads to 200, and through rule 6 to review.
