# X154 findings review 2 (narrow re-review of the remediation)

Reviewer: fresh findings reviewer, 2026-12-07. cleverly-tmle `bcf54f01` (clean), plans branch
`claude/project-thread-0lvstd` at `78e21c1e`. Scope: the issues of
`rows/X154/review/findings-review-1.md`, the new F7 and F8, and the new coverage verdicts. No
repository file edited. Scratch scripts in `/tmp/x154-review/` (`r2_width.py`, `r2_w300.py`,
`r2_a15.py`, `r2_a17.py`, `r2_p07counts.py`, `r2_p01w.py`), each under 2 min, BLAS on one thread,
no fit above 1,000 rows.

## Counts

| severity | count | items |
| --- | --- | --- |
| blocker | 0 | none. Every first-review issue was addressed and no finding's severity has to change |
| major | 0 | none |
| minor | 6 | (1) coverage A15 cites a test that does not exist; (2) coverage AIPTW `planned_fits` ratio is wrong (475/135 is 3.5x, not 2.3-2.4x) and the 2x line needs an explicit judgment; (3) p02, as rewritten, would allocate about 17.7 GB per copy at p = 300 and gets killed, so F1's repro command crashes; (4) F2's n = 600, p = 10 row still gives the numeric-coded widths, and its root-cause bullet still says the full path runs "once on all rows"; (5) no default-configuration R1 usability class is recorded for AIPTW (section 4); (6) F8's evidence lives only in `/tmp` |
| nit | 7 | off-by-two bias widths (10,896 and 127,080 should be 10,898 and 127,082; X141 table "psi = 2 phi"); F1 "about 4 GB per (10k x J) copy"; F3's title range; F7's line range and C4 paraphrase; coverage "falls back to the outcome learner"; p06 docstring claims A15; F8 should say the docs name no size |

## Issues from review 1: were they fixed?

| issue (review 1) | verdict | evidence |
| --- | --- | --- |
| F1 mechanism (major) | **Fixed, accurately** | Two-stage root cause. All line references check out at `bcf54f01`: `_working_basis.py:86` (`__init__(n_knots=5, interactions=True)`), `133-165` (`transform` to `return np.column_stack(blocks)`), `432` (`raw = _with_constant(...)`), `550-554` (`_with_constant`), `atmle.py:222` (`self.x`), `242` (`self.z`), `716` (fold `_RLoss`), `atmle_result.py:922` (`plan_trial_effect`). The fit's `WorkingDictionary.fit` receives a (800, 355) matrix at n = 1,000, p = 100 (patched-in counter, `r2_width.py`), and that matrix matches p02's `get_dummies(drop_first=True)` exactly: 355 inputs, 63,540 transform columns, 62,835 pairs. Record: `memory_budget`, 42.8 s, peak 13.98 GB RSS (finding says 13.0 GB; this is the 13 GB budget stop, fine) |
| F1 widths / p02 table (b) | **Fixed, with a nit and a new probe defect** | Widths are right (`r2_w300.py`): p = 10/20/40/100 harness law gives 13/71/142/355 inputs and 126/2,626/10,293/63,540 columns, matching the X141 table. Bias raw width is `[1, A, rest, A*rest]` = 2(J+1) (`_working_basis.py:446-452`), so 127,082 and 10,898, not 127,080 and 10,896. p02 dropped the `+2` (`Jpsi = 2 * J`, with J excluding the constant), which makes it two columns short. The first version of p02 was right (nit). **New minor:** p02 still loops to p = 300 and now one-hot encodes, which gives 1,051 inputs and 553,876 columns. `transform` at n = 4,000 is then 17.7 GB per copy and about 3 copies at once, so the probe gets OOM-killed on the 16 GB box after it prints p = 100. F1's Repro runs it. Also F1's numeric-only figures (5,448 effect; p = 300 at 92,700 and 74 GB) are no longer printed by any committed probe (X141 labels them "first version of p02"; F1's table says "(p02)"). Fix: drop 300 from the loop or compute the width from `fit` (levels, knots, `pairs_`) without `transform`, and keep a `codes` column |
| F1 guard (c), WorkingBasis public? | **Fixed, accurate** | `WorkingBasis` is not exported: it appears in neither `cleverly` nor `cleverly.estimators` (`dir()` check), and outside its module it appears only in a docstring reference to the private module (`atmle.py:2131`) and by name in `docs/technical-reference/adaptive-tmle.md:111`. "Private today, so the guard needs it exported or described" is right. The method refuses `max_memory_bytes` (`_refuse_unguarded_memory`, `methods.py:1525`) |
| F1 "about 4 GB per (10k x J) copy" | nit (new wording) | 10,000 x 63,541 x 8 B = 5.1 GB. The 4 GB is at the 8,000 selection rows, which is what review 1 said |
| F2 widths (minor) | **Partly fixed** | The p = 20 rows are now right. But the n = 600, p = 10 row still says "93 effect, about 190 bias columns", which are the `codes` widths. p01 uses the harness default (`category`), and the fit there keeps **121 effect and 242 bias** columns from 13 encoded inputs on 480 rows (`r2_p01w.py`) |
| F2 "once on all rows" (minor) | **Partly fixed** | The Observed paragraph now says the all-rows path stops at the chosen penalty (`atmle.py:730`, verified). The root-cause bullet still says it "solves the whole 100-penalty path once per inner fold plus once on all rows". Grid size 100 verified (`_N_LAMBDA`, `penalty_grid` docstring) |
| F2 hot-spot regime split | **Fixed** | The numeric-only row (146 s; 58% `solve`, 12% objective) and the harness-cell split are both stated, and the disposition requires a faster solve as well as the incremental objective. Line refs `332`, `372`, `426`, `671` check out |
| F3 magnitude and disposition | **Fixed**, nit on the title | Disposition now requires the fix inside F2's work through `learners/_threads.py` (the cached controller exists: `_controller`, `set_thread_limit`). The title's "30 to 80-fold" is not an upper bound. The finding's own censored run (685 of about 5,000 solves in 300 s) projects to about 36 min, about 200x. Suggest "30-fold or more". (Pre-existing nit: `_feature_sign` spans `atmle.py:372-452`, not `372-460`) |
| F5 siblings | **Fixed** | Names `TMLEResult` (`base.py:1868`, verified `def plot`) as the sibling and leaves Mediation/DoseResponse to their rows |
| Nits (922, 1868) | **Fixed** | verified |
| Missed 1: refusal keyword | **Filed as F7, accurate** | see below |
| Missed 2: AIPTW R1 | **Fixed**, nit | 10 folds, 135 = 55 + 80, CatBoost, labelled as extrapolation. The route passes `reduced_outcome_learner=ctx.learners["regression"]` explicitly, so "falls back to the outcome learner" misdescribes the route (nit). "135 fits" verified in `/tmp/audit-X154/out/aiptw-10k/record.json` (`counted_fits` 135) |
| Missed 2: AIPTW `planned_fits` note | **Added, but wrong (minor)** | Coverage says "2.3 to 2.4x (475 vs 135 at K = 10; 225 vs 95 at K = 5)". 475/135 = **3.5x**. p07's own count at K = 10 is 55 + 150 = 205 (2.3x) (`r2_p07counts.py`: K = 3, 5, 10 give 6+48, 15+80, 55+150 against 132, 225, 475). So the ratio runs from 1.9x to 3.5x depending on how many reduced iterations run. Section 1 makes "`planned_fits` off by more than 2x" major. The row should state 3.5x and say why a documented "at most" bound (and the stated `min_fits`) is not "off". I agree that it is not a finding, but the coverage line has to make that call on the correct number |
| Missed 3: A7, I8 | **Fixed** | see F8 and coverage below |
| Missed 4: A17 explicit folds | **Fixed, verdict supported** | see coverage below |
| Missed 5: A15, A16 | **Rows added**; A16 is supported, A15's citation is false | see coverage below |

## F7 and F8

| finding | verdict | evidence |
| --- | --- | --- |
| X154-F7 (minor, refusal) | **Confirmed. Minor is right.** | `atmle.py:733-743` raises `CapabilityError` with `alternative="Pass a smaller or less collinear basis=, ..."`. `basis=` is `fit_adaptive_tmle`'s keyword (`atmle.py:2091`), and `AdaptiveTMLEMethod(basis=None)` raises `TypeError: ... unexpected keyword argument 'basis'` (run). The method's keyword is `working_basis` (`methods.py:2748`, passed on as `"basis"` at 2834). The disposition rightly avoids naming the private `WorkingBasis`. Nits: the `if` is at 732 and the raise ends at 743, so the range is 732-743. "In the user's own terms" paraphrases C4; C4 says "names what is missing, before any expensive work" |
| X154-F8 (minor, docs) | **Confirmed. Minor is right.** | Records: AIPTW default cell `completed`, cold wall **1,222.9 s** (cpu_self 1,213.9 s, so it was not starved), worker `OPENBLAS/OMP_NUM_THREADS=1`, loadavg 0.28 at start, n = 3,000, p = 5, `categorical="codes"`, binary outcome, planned "at most 475 fits, 8,550 candidate fits, upper bound". atmle default cell: cold wall **474.0 s**, planned 75 exact, n = 3,000, p = 5, codes, continuous outcome. The two ran one after the other (atmle started at 12:13:53 when AIPTW ended). The default library uses no CatBoost (HGB + RF with `n_jobs=1`), so the single-thread setting matches cleverly's own default learner thread limit. Docs: `adaptive-iptw.md:56` "The default learner library takes 30 to 120 seconds per fit" and `methods-learners.md:219-220` "a fit takes 30 to 120 seconds" (verified). 1,223/120 = 10.2x. **Severity:** section 1 lists "a stale docs sentence" as minor. Section 4 makes an unusable default major only "with no up-front cost statement". Here `planned_fits` states the fit count before running and both pages name the cheaper option ("pass explicit learners"), so at most it is information for Eric. Minor docs is right. Nit: neither doc names a row count, so F8 should say the measurement is at a small size (3,000 x 5) and that the cost only grows from there. Minor: the records are only in `/tmp/audit-X154/def/`, and their specs use absolute route paths. Commit spec and record under `rows/X154/results/` with a Repro line, as F1 and F2 do |

## New coverage verdicts

| verdict | supported? | evidence |
| --- | --- | --- |
| A7 pass (atmle default library, 474 s, "minutes") | **Supported** for the cell stated (n = 3,000, p = 5, numeric) | record above; `trial-with-external-data.md:84` says "takes minutes at a few thousand rows". F2 covers wider p |
| I8 fail -> F8 | **Supported** | record above |
| **Missing: default-config R1 class (section 4)** | gap (minor) | Section 4 gives every route's default configuration an R1 wall-time class. AIPTW's default (the default library) takes 20 min at 3,000 x 5 with 8,550 candidate fits, so by extrapolation it is clearly unusable at R1. That calls for an information line to Eric (cost stated by `planned_fits`, cheaper option named), not a finding. Coverage's R1 line extrapolates only the L1 CatBoost configuration. atmle's default at R1 is already F1's OOM |
| A15 pass | **Behavior right, cited evidence false (minor)** | Coverage says the 50-pass `ConvergenceWarning` path "is covered by `test_atmle_engine.py` (read, not rerun)". No test triggers `_not_converged` (`atmle.py:2596`). The test files have no `ConvergenceWarning` or "did not meet the stopping rule" match for atmle, and the only related assertion is `atmle.MAX_PASSES == 50` (`test_adaptive_tmle_trial_design.py:445`). I checked the behavior directly by forcing `_stopped` to report failure (`r2_a15.py`): pooled and cv both run `passes=50`, `converged=False`, one `ConvergenceWarning` "...did not meet the stopping rule in 50 passes". The verdict can stay pass with that evidence, plus a note that the library has no test of the path. p06's docstring also claims A15's warning, which it does not exercise (nit) |
| A16 pass | **Supported** | p06 rerun: S share 0.545/0.541/0.541; S x Y cells per fold [25,37,42,30], [24,36,42,31], [25,36,42,30], within one row |
| A17 not applicable | **Supported** | p06 rerun: psi diff -0.0281 with the outer folds permuted alongside the rows (engine), about 0.2 SE (SE about 0.12 from the CI). Cause verified: inner folds come from `stratified_partition(..., int(seeds[index]))` over row positions (`atmle.py:2336-2343`), not from the user. The study-API refusal claim is true, but p06 does not show it (only a comment; its `fit(folds=...)` path is never called). Verified separately (`r2_a17.py`): `SplitPlan.from_folds` with the permuted labels raises `DataError: split-plan repeat 0 differs from the split its record draws (seed 11, 3 requested folds) at 269 row(s)` |
| AIPTW R1 | **Supported as an extrapolation** | see the table above (nit on "falls back") |
| AIPTW `planned_fits` | **Arithmetic wrong** | see the table above |

## Bottom line

The first review's substantive issues are fixed, and F7 and F8 are accurate at the right
severity. Before the row closes:
- Correct the A15 citation and the `planned_fits` ratio (with the 2x judgment).
- Make p02 safe at p = 300 (count the columns from `fit`, or drop 300).
- Fix F2's p = 10 widths and its root-cause "once on all rows".
- Add the AIPTW default-configuration R1 information line.
- Commit F8's spec and record.

The nits are optional.
