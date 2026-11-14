# Fix-9 plan review of revs 3.2 and 3.3

Reviewer: Opus, cloud subagent, 2026-11-14. Plan reviewed: `rows/Fix-9/plan.md` at plans HEAD
`5f3709a` (rev 3.3; rev 3.2 is `e9e4250`). Scope:

- whether every finding of [plan-review-31.md](plan-review-31.md) is resolved, and whether the
  evidence for each fix holds;
- what is new in rev 3.3: 3.8 and W15, the gated `LTMLE` and `SDR` cells of 5.1 with their sizing,
  control, timing and runner split, section 7's merge order, and C8.

Code was read with `git show` at `0ffb28e5`. Scratch runs imported cleverly and its `tests/` from an
extracted `0ffb28e5` tree. The scripts and outputs are in `rows/Fix-9/probes/review33/` (new) and
`probes/review31/`. Run them with `/home/user/cleverly-tmle/.venv/bin/python`; their `sys.path` lines
point at `/tmp/claude-0/fix9-review31/src0`.

## Verdict

**Amend, then implement.** Implementation of PR 4 and PR 5 can continue: the 3.6 and 3.7 code
design is sound. 3.8's truncation-curve rows are wrong, though. W15 as written would encode them as
"works" (finding 1).

Counts: **1 blocker, 2 major, 3 minor, 1 nit.**

## Review 3.1 findings: all resolved

| # | resolved? | evidence checked |
| --- | --- | --- |
| 1 (blocker) | yes | Classifier DR cells are reported at 2,000. The 8,000 arms and the wrong scaling sentence are gone (5.1). |
| 2 | yes | 3.7 now names every public signature and every `"density"` check, with when it runs. I confirmed the sites at `0ffb28e5`: `collaborative.py:1687`, `drift.py:1672`, `methods.py:1157`, `estimator.py:8269` (SequentialIPW's `kwargs.get("ratio", "density") != "density"`), and `_Baseline` subclasses at 7924, 8148 and 8425. W13 has one row per class and a mutation. |
| 3 | yes | The bound is taken over `train ∩ fit_mask`. `steps(dose, rows, fold, train)` receives `keep`. W11b(iii) has a censored case with a mutation. |
| 4 | yes | W11d is added, and the longitudinal default now has gated cells (5.1). I spot-checked eight of the route-audit citations (`canonical_longitudinal_mtp.py:391`, `canonical_policy_point_mtp.py:418`, `canonical_mtp_boundaries.py:307`, `canonical_mtp_tuning.py:237`, `canonical_shift_policies.py:221`, `canonical_longitudinal_sdr.py:460`, `ovb_limit_coverage.py:301`, `canonical_mtp_pricing.py:274`) plus `longitudinal_sdr_properties.py:588`. All read as the plan says. |
| 5 | yes | `clusters2.json`: the eager control warns on G in 7 of 20 draws at 2,000 and 14 of 20 at 20,000, and on T in 0 of 40. Jeffreys predictive P(at most 6 of 220) = 4.0e-9. |
| 6 | yes | The re-costed lines recompute: classifier calibration 271.0, pilots 61.5, DR 32.0. The total is 828.9, or 1,036.1 with margin. |
| 7, 8 | yes | W11c's mutation is now "the design differs". Degenerate columns are dropped per fold on training rows, which is leak-free; W11e covers it. |
| 9 | yes | `clf5.jsonl` medians: Gcap rev 3 steps 0.270 against 0.0796 with the lowered-map steps (3.4 times). Bp2 0.0726 against 0.0389 (1.87 times). |
| 10 | yes | The ceilings recompute as G 3, T 6, C 2, S 2, B 8, U 4 (`betabinom.ppf(0.95, 20, k + 1/2, M - k + 1/2)`). The control on a broken reading is declared. |
| 11, 12, nits | yes | Tneg medians (`clf5.jsonl`): top-region bias 0.000 with the steps, 0.209 without, 0.222 with the support term dropped. |

Command for rows 9 to 11: the `clf5.jsonl` and `scipy.stats.betabinom` one-liner in this review's
session. Its output is in the evidence column above.

## Findings

### 1 (blocker). The truncation curves do not truncate an MTP fit's ratio on any route; 3.8 and C8 call them "works", and W15 cannot tell

3.8 and C8 say that `truncation_curve` and `longitudinal_truncation_curve` "work on each route",
because they reuse the cached ratio arrays. They do reuse them, but the bounds never act on those
arrays.

- **Point curve.** `truncation_curve` sweeps `g_bounds` (`positivity.py:1397`, retarget
  `tmle.py:4915`). A point policy fit on a continuous dose has an empty propensity
  (`Propensity(np.zeros((n, 0)))`, `_nuisance.py` 2322 on the classifier route and 2370 on the density route). None of `_TRUNCATION_RULES`
  (`positivity.py:1313-1318`) refuses it.
- **Longitudinal curve.** `longitudinal_truncation_curve` sweeps the cumulative bound. That bound
  acts on the categorical running denominator, not on a continuous node's ratio.

Measured on law G, n = 1,000, linear learners (`review33/trunc.py`, output `trunc.txt`). Columns are
bound and `psi`:

```text
classifier: 0.001 0.752928 | 0.050 0.752928 | 0.200 0.752928 | 0.400 0.752928   (ratio max 5.75)
density:    0.001 0.734795 | 0.050 0.734795 | 0.200 0.734795 | 0.400 0.734795   (ratio max 12.5)
```

`LTMLE` on longitudinal-mtp's continuous law, n = 600, bounds 1e-4 to 0.6 (`review33/ltrunc.py`,
`ltrunc.txt`): `ey_regimen[up]` reads 0.582717 at all five bounds on the classifier route. Every
estimand is identical across the bounds on the density route.

The functions' own docstring says a flat curve "says the estimate does not hinge on the truncation
choice". On an MTP fit that statement is false: the ratio, the only weight in the estimate, is never
truncated. This is exactly the case Eric's requirement excludes: an operation that neither works nor
refuses. W15 accepts any call that runs. Its route check, "a curve at the fitted bound equals the
fit's estimate to 1e-10", passes trivially when nothing moves. So stage PR 5 would ship the silent
flat curve under a passing witness. That is why this is a blocker for the code starting now.

**Remediation.**

1. In 3.8, change both truncation rows to "refused on a policy fit whose only weight is the density
   ratio".
2. The point curve refuses with a reason: no ratio bound exists on a point fit, and point
   `ratio_trim` is refused (`_POINT_RATIO_TRIM`).
3. The longitudinal curve either refuses when no categorical or censoring factor is bounded, or
   sweeps `ratio_trim`, which the longitudinal engines already take. A sweep is a design change and
   would need its own row in 3.8.
4. Add a `_TRUNCATION_RULES` entry.
5. Add a W15 check: on any truncation curve that runs, a bound that binds on at least one row must
   move the estimate. Its mutation (the refusal removed) must fail.
6. Correct C8's conclusion. The curves read the corrected arrays but do not truncate them.
7. Re-check every 3.8 row marked "works" for the same pattern: an operation whose parameter never
   reaches the ratio. The `weights` plot's `mtp` kind and `targeting_curve` are the candidates.

### 2 (major). The gated `LTMLE` and `SDR` cells do not say which estimands they gate, so the family sizing may be wrong

The longitudinal arms use longitudinal-mtp's continuous law with its four plans. One fit reports
seven estimands: four `ey_regimen` and three `ate_regimen` (`ltrunc.txt`). 5.1 says "as calibration"
and sizes ten arms as ten SE-ratio tests (0.9975 each, family 0.975). If each arm gates several
estimands, the family has more tests. Seven per longitudinal arm makes 22 tests, and at R = 3,200 the
family product would be about 0.9975^22 ≈ 0.95. That is borderline, before any departure from target.
The shrunken-SE control likewise needs a named estimand.

**Remediation.** Name the gated estimand or estimands per arm (for example `ate_regimen[up vs
natural]`, which carries the steps on the capped shift). Recompute the family product over every
gated test and raise R if it falls below 0.95.

### 3 (major). Merging the code before the moved studies are regenerated leaves the validation grid describing code that no longer runs

Section 7, items 7 and 8: one PR merges stages PR 1, PR 4 and PR 5 with only `mtp-density-tails` and
RM18 regenerated. The 5.3 studies follow "in later PRs within the row". The fast suite stays green
because verdicts are read from committed artifacts and module hashes are not gated. Between the
merges, though, main's validation grid and method-evidence pages claim evidence for about ten studies
(`vector-mtp`, `mtp-boundaries`, `mtp-pricing`, `dose-response`, `hazard-mtp` and others) produced by
the pre-fix density reading.

Eric's rule as relayed in C11 is that a row's PR "opens only after its studies pass and are
committed". Reading "its studies" as the new study alone is an interpretation. The plan does not show
that Eric made it.

**Remediation.** Either get Eric's explicit confirmation of the split and record it in
`guide/decisions.md` or `progress.md`, or put the regenerations in the first PR. If the split stands,
the first PR labels each unregenerated study's evidence page and grid row as "pre-Fix-9 reading,
regeneration pending" until its PR lands, as `pending_reference` does for comparators.

### 4 (minor). The longitudinal re-timing does not support "the steps add no measurable cost"

The with-steps fits (`LTMLE` 109.7 and 110.6 s, `SDR` 223.6 s) are faster than the no-steps fits
(125.6 and 240.2 s; `ltime.txt`, `ltime2.txt`). Each was a single contended run with two processes
sharing the machine. At the point stack the steps cost 1.65 times (T, 10 fits each). At 1.65 times,
the longitudinal lines become about 662 CPU-h, not 401.6, which exceeds the whole 25% margin of 207.
That is computed in this review's session as
`3200*110.2*1.65 + 3200*223.6*1.65 + 1000*110.2*1.65 + 800*(110.2+223.6)*1.65` seconds.

**Remediation.** Budget at the larger of the two measurements, or at the point factor, until the
pilot re-times. Drop the "no measurable cost" sentence. The runner split already scales with the
pilot's time.

### 5 (minor). The new refusal of an explicit classifier with `density_bins` breaks an existing e2e test

`tests/e2e/test_policy_fit.py:189-208` (`test_a_cross_fitted_clustered_policy_fit_runs`) passes
`ratio="classifier"` with `density_bins=10`. Under 3.7 that is refused. The no-compatibility policy
allows the change, but the PR 5 test list should name it, and the grep for "classifier with
`density_bins`" should cover `tests/` and the docs. `longitudinal-tmle.md:756, 806` describes them as
alternatives, which is consistent.

### 6 (minor). W15 should state what "works" means for a sensitivity row whose policy axis answers

The `omitted_confounding`, `robustness_value`, `elements` and `contour` rows use "the cached ratio as
the Riesz representer". This is the same pattern as finding 1: W15 checks only that the call runs or
refuses. Add one numeric check on the capped-shift kind: the reported representer equals
`nuisance.policies`' ratio. Its mutation (a constant representer) must fail.

### Nit

1. The `clf5.jsonl` Bp2 rows show a larger bottom-region bias with the steps than without (median
   0.36 against 0.043). Those rows hold about 0.01% of the squared error (`share2_bottom` 0.0 to
   0.0001), so it is harmless. A one-line note in Table 3c would stop a later reader from reading it
   as a regression.

## Checks that pass (no finding)

- **3.6 steps callable.** `steps(dose, rows, fold, train)` with `train = keep`. Columns are dropped
  per fold on the stacked training rows, and prediction reads the retained columns. The bounds come
  from the fold's training rows. For `by_fold`, the steps use `by_fold[f]`'s lowered map, while
  `evaluate_at` uses `policies`' doses, matching `assigned_by_fold` (`policy.py:4380-4430`). This is
  leak-free and consistent with `classifier_ratio`'s fold loop (`density_ratio.py:166-178`).
- **3.7 resolution.**
  - The resolution covers TMLE, point CTMLE, DR-TMLE, adaptive IPTW and IPSI (through
    `_ratio_refusal` and `== "classifier"`), LTMLE, SDR, sequential and iterated mean, hazard,
    `SurvivalCTMLE`, `SurvivalDRTMLE`, `SequentialGComputation`, `SequentialIPW`,
    `ParametricGFormula`, dose-response, the MSM and declared mechanisms.
  - `study.py:6230` already reads `!= "classifier"`.
  - `refute`'s refit on the recorded route is well defined in every case. A route recorded as
    density because of `density_bins` or a `bin_design` learner refits as density, and no recorded
    classifier route can meet a refused combination.
- **5.1 arithmetic.**
  - The at-target fallback is cited correctly.
  - The arm pass probability is 0.9975 at R = 3,200 and 0.9922 at 2,800.
  - The `SDR` split is 3 x 1,067 draws at 223.6 s, which is 66.3 CPU-h or 16.6 h per part on 4
    cores. The 324 s ceiling equals 24 h.
  - The shrunken-SE control fails both clauses with probability 1.
- **5.3 route audit and the route assertion as its guard.** The audit is sound. The RM18 regeneration
  and the `sequential-pricing.ipynb` rerun are correctly placed in the first PR.
