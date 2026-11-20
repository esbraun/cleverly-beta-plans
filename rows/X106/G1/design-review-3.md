# X106 part G design review, round 3 (G2, G3, G5)

Stage: **plan review** (procedure "Review the plan before implementation"), third round, narrow
scope. Reviewed, each rev 3 of 2026-11-20: `rows/X106/G2/comparison-plan.md`,
`rows/X106/G3/comparison-plan.md`, `rows/X106/G5/comparison-plan.md`, with the evidence in
`rows/X106/G5/evidence/2026-11-20-pilot/rev2/`. G1 is unchanged since round 2 (rev 2). Rounds 1
and 2 are [design-review.md](design-review.md) (findings 1 to 37) and
[design-review-2.md](design-review-2.md) (findings 38 to 56). This file checks findings 38 to 55
and numbers new findings from 57. Binding context, not reopened: `rows/X106/plan.md` rev 3
sections 2 and 3.7. Code: cleverly-tmle main `6e54011d`. Independent design review, 2026-11-20.

A plan-review READY permits implementing the reviewed proposal. It accepts no optimization claim.

## Verdicts

| component | verdict | gating findings |
| --- | --- | --- |
| G1 replayable subset and banded-placebo draws | READY | none (nit 56 still open) |
| G2 refutation fit-count preview | READY AFTER FIXES | none major (59, 60) |
| G3 checkpoints and progress | READY AFTER FIXES | none major (62) |
| G5c `future_treatment` control fit without band | READY | none |
| G5e longitudinal: refusal split and static-regimen shortcut | READY AFTER FIXES (57 before implementation, 58 before the pilot) | 57, 58 |
| G5e point, clustered: cluster members once | READY AFTER FIXES | none major (61) |
| G5g point refits skip the band | READY | none |
| G5a, G5b, G5d, G5f, G5e point iid "assessed, below threshold" | READY AFTER FIXES (63 before the packet records them) | none major |

Counts of new findings: **blocker 0, major 2, minor 5, nit 2.** Round 2 (38 to 55): 14
resolved, 4 partly resolved, 0 not resolved.

## How the checks were made

Small read-only probes on this container, `OMP_NUM_THREADS=1`, main's `src/` through the
repository venv. Scripts are in the session scratchpad (`review3/static_probe.py`,
`review3/cluster_probe.py`). No number here counts toward any pilot.

- **Static-regimen shortcut.** On the censored binary fixture of
  `tests/unit/test_longitudinal_plasmode.py` (n = 600, 36 units censored after node 1), with
  regimens `always`, `never`, a per-node static `(0, 1)`, `RULE` and `COIN`, enumerated and
  64-draw Monte Carlo truths. A shortcut that, for `type(regimen) is Regimen`, resolves the plan
  once on a 10-row all-reachable history panel and broadcasts `values[0, node] == 1.0` gave the
  same truth and Monte Carlo SE in `float.hex` as today for every regimen and both truth kinds.
  A variant that resolves once on `law.support` and reads `plan.values[rows, node]` changed the
  truths of `always` and `(0, 1)`, enumerated and Monte Carlo (finding 57). A one-row panel is
  refused by `LongitudinalData.subset` (`MIN_OBSERVATIONS` is 10).
- **Clustered point draw.** `PlasmodeLaw._rows` against a version with `labels` and `members`
  computed once, n = 100,000, 1,000 clusters, integer and float labels, 5 seeds: identical rows
  and ids. 40.2 ms per draw today against 3.3 ms cached (integer labels; `CausalData` stores
  cluster codes, `causal_data.py:963`).
- **Profile arithmetic** from `long_plasmode-profile.txt` (finding 58), and code reads cited at
  each finding.

## Round 2 findings

| # | component | status | note |
| --- | --- | --- | --- |
| 38 | G2 | partly | `nominal` keyword and `min_fits` rule adopted; the continuous-survival engine has no nominal bootstrap plan to thread (59) |
| 39 | G2 | resolved | floor when no draw fails, stated in notes and docstring, W1 fixtures free of failures |
| 40 | G2, G5e | resolved | refusal split adopted, made on G2's branch; W9 pins zero law fits in the preview. See 60 for the errors that are not refusals, and 58 for where the split's gain is measured |
| 41 | G2 | resolved | replay copy for every `hold_rule` test, noise seeds and frozen folds as at `refute.py:5545-5561`, W9 pseudo-outcome fixture |
| 42 | G2, G3 | resolved | both plans define the preview's reading of `checkpoint` and `progress`; G3 W9 pins it |
| 43 | G2 | resolved | seed-spread baselines priced exactly (`refute.py:5577` refits the original data at known child seeds); total column named |
| 44 | G3 | resolved | constructor-signature walk, callables by module and qualname, lambda refusal, provenance fallback, estimates part. See 62 for the objects the walk does not reach |
| 45 | G3 | resolved | `request.json` records the resolved seed and the refusal names it; W3 case |
| 46 | G3 | resolved | digested candidate directories with a mapping and collision refusal; cache hit and version granularity documented |
| 47 | G5b, G5c | resolved | three learner cases, `learner_name`, swap case longitudinal only |
| 48 | G5c | resolved | five pairs in `g5c_pilot.jsonl` (ratios 12.7, 14.7, 11.6, 10.9, 13.6, identical `float.hex`); the formula gives n = 7 (mean log ratio 2.53, SD 0.12, `s_80` 0.19, margin 0.46) |
| 49 | G5e | partly | memo dropped and the shortcut restricted to `type(regimen) is Regimen`, which is the right condition; the stated readout ("one resolution on the support") is wrong on censored or survival supports (57) |
| 50 | G5e | partly | projection redone correctly (about 12 s, ratio 3.06), but G2 lands the split, so G5's baseline already has one build and the measurable ratio is about 1.74 (58) |
| 51 | G5e | resolved | no memo, nothing filed in the cache; build warnings appear once, the PR says so |
| 52 | G5g | resolved | continuous survival recorded as unchanged with the reason |
| 53 | G5g | resolved | `g5g_long.jsonl` recorded (band built on the fit, 1.24 s against 1.04 s, one pair, identical values); warnings listed in the PR |
| 54 | G5e point | resolved | verdict scoped to iid; clustered path changed under bitwise mode. See 61 |
| 55 | G5 | partly | point profiles now print `argv` and environment, but they were rerun after the figures were quoted, and the longitudinal profiles predate the `argv` line (63) |

## Findings: G5e longitudinal

The refusal split is sound. Inside `_longitudinal_plasmode_target` every `CapabilityError` is
raised before `LongitudinalPlasmodeLaw.fit` (`refute.py:2318-2332`): the structure loop, then
`_held_parameter` (its MSM, estimand and binary-node refusals, `:2363-2391`). In the callers the
process checks (`_validate_generated_process`, the Gaussian, `arm_effects`, intermediate,
family, `q_bounds` and classifier refusals, `:2461-2508`) and, on a survival panel,
`_validate_hazard_process` (`:2459`) run before the call. After the fit, the only refusal-capable
code is `resolve_plans` inside the truths: `refuse_continuous_assignments` cannot fire on the
binary nodes the structure loop admits, and `refuse_regimen_rules` is a configuration check the
fit already passed on the same regimens. The body needs only the built `_LongitudinalPlasmode`
(`contrasts[name]`, passed as `target=` at `:5741`), which the build returns as today, so the
body's `_validate_generated_eligibility` call must keep building while `_refuse_generated_eligibility`
calls the refusal-only path.

The condition `type(regimen) is Regimen` is the right one. `Regimen.__post_init__` refuses any
drawn node (`Stochastic`, modified treatment policy, tilt; `longitudinal/regimen.py:210-217`),
so no stochastic node can hide in one, and `_resolve_plan` returns `Plan(regimen, values)` with
`policy=()` for it (`:1193-1196`), so `_policy_density` always takes the `values[:, node] ==
1.0` branch. Dose nodes and non-binary levels are refused upstream, and so are held baseline
decisions and identity nodes (`n_decisions != n_times`). Survival horizons only shorten the node
loop. The draw arithmetic is unchanged and the generator consumption too (the Monte Carlo branch
still calls `rng.random(rows.size)`), which the probe confirms.

### 57. Major (G5e). The static readout must not come from the support's plan

The plan says `plan.values[:, node]` "is the same on every row, so the density is read from one
resolution on the support and broadcast". It is the same on every row of the simulated history
panel, because `_histories` sets `uncensored` to ones and zeroes every event
(`_longitudinal_plasmode.py:575-595`). It is not the same on `law.support`, the fitted panel:
`encode_assignment` writes the code only on rows that are uncensored and event-free through
`t - 1` and leaves 0 elsewhere (`longitudinal/data.py:3637-3678`). The natural reading of the
sentence, `resolve_plans((regimen,), law.support)` then `plan.values[rows, node]`, gives density
0 to every history whose support unit was censored (or had the event) before the node. The probe
shows it changes the enumerated and Monte Carlo truths of `always` and of `(0, 1)` on the
censored fixture. Reading one fixed support row is right only when that row happens to be
reachable.

The witnesses would catch the censoring case, since the fixture of
`test_longitudinal_plasmode.py` is censored. They would not catch the survival case, because that
file has no survival target and the plan names no other.

Remediation: state the readout exactly. Either resolve once per regimen and node on an
all-reachable panel (`_histories` on at least `MIN_OBSERVATIONS` = 10 rows, since `subset`
refuses fewer) and broadcast `float(values[0, node] == 1.0)`, or compute the code the way
`encode_assignment` does for a reachable row (the index of the level in
`support.treatment_levels[node]` that equals `regimen.values[node]` by `==`, raising the same
`DataError` when none does). If the first route is chosen, change the counting witness from "no
`_histories` call" to "no `_histories` call on the full history panel". Add a survival plasmode
fixture with events before the last node to the equality witnesses, and a mutation control that
reads `plan.values[rows, node]` from the support's plan and must fail on both the censored and
the survival fixture.

### 58. Major (G5e). The acceptance baseline already contains the split

The projection takes 36.7 s to about 12 s by removing one build (15.8 s) and most of the
remaining build's `_policy_density` (8.9 s). The arithmetic checks against the profile:
`_longitudinal_plasmode_target` 31.6 s over 2 calls, `truth` 31.2 s over 8 calls (4 per build),
`_policy_density` 17.8 s over 16 calls, of which `_histories` 7.2 s and nearly all of
`encode_assignment`'s 10.2 s (its 20 refit calls run on 100k rows, the 16 truth calls on 64 times
that). So 36.7 − 15.8 − 8.9 ≈ 12.0 s, ratio 3.06.

But the plan also says G2's branch makes the split, and G5's branch is cut from G3's head, which
contains G2. Plan 2.2 defines the baseline as the main commit the part branches from. G5's
baseline therefore already builds once, and the comparison G5 can run is about 20.9 s against
12.0 s, a ratio of about 1.74. Against the stated threshold of 2.0 the plan 2.2 formula has no n
(pilot ratio at or below the threshold), so the claim would be REVISE as written. G2, in
information mode, declares no performance acceptance, so the split's own gain is measured
nowhere.

Remediation, before the pilot: pick one and write it down.

- Measure the split where it lands: G2's packet carries a paired comparison of the longitudinal
  plasmode refute stage against its own baseline (projected ratio 36.7 / 20.9 ≈ 1.76, so a
  threshold such as 1.4), and G5e's threshold is set for the shortcut alone on the post-G2
  baseline (projected 1.74, so a threshold such as 1.4, with the 5-pair pilot setting n).
- Or declare under plan 2.2 that G5e's comparison uses the commit before G2's split as its
  baseline arm (both changes together, threshold 2.0), with the B1 isolation sentinel naming that
  commit.

Either way, keep the descriptive facade run, and fix the table's "Inside the 8 truth calls per
build" to 4 per build (8 over the two builds).

## Findings: G2

The nominal design is feasible on the TMLE family and the longitudinal engines: their bootstrap
rows already build a nominal plan (`tmle.py:2535-2568` with `FitCounter(..., nominal=True)` for
the extras; `ctmle.py:3337-3347`; `longitudinal/estimator.py:6954-7012`). The replay copy is
fit-free (`frozen_rule_replay` is a `copy.copy` with the rule set, `learned.py:853-873`), and
`freeze_learned_rule`'s repeated-split refusal is already raised by the request rules
(`refute.py:1767-1774`), so building the copy after the preflight raises nothing new.

### 59. Minor (G2). Two engines have no nominal plan to thread

- The continuous-survival engine counts its bootstrap replicates exactly, one realized resample
  at a time (`_plan_bootstrap`, `survival/engine.py:1114-1161`). `survival/` has no
  `FitCounter(nominal=True)` and no `min_fits` rule, so "threading `FitCounter(nominal=True)`
  through the plan the engine already builds for its bootstrap replicates" has nothing to thread
  there. Its placebo and subset rows are upper rows (the unit is
  `_for_estimate_refits()._planned_refit(...)`), so the nominal mode is new code in
  `_planned_fit_data`.
- `EPEstimator._planned_refit` previews through a fresh point `TMLE` (`ep.py:1534-1536`), so its
  nominal mode is TMLE's, plus the final learner's curves.

Remediation: say both. Define the survival engine's nominal count (each learner at its nominal
folds, no constant-fold skip) and its `min_fits`, and add a continuous-survival placebo case to
W1's upper-row interval check.

### 60. Minor (G2, G5e). Errors that are not refusals move from the request rules to the body

Refusal parity holds (see the G5e section above). But the build can also raise errors that are
not `CapabilityError`, before any draw: a `DynamicRegimen` rule or a `Stochastic` density that
raises or returns a bad value on the simulated histories (`DataError`, `regimen.py` `_evaluate`
and `policy_density`), or a `LinearRegression` on a node with no present unit. Today
`_refuse_generated_eligibility` catches only `CapabilityError` (`refute.py:1793-1797`), so these
propagate out of the request rules, which means out of `refute_refusal`, the capability row that
calls it (`assessment.py:3140-3154`) and the facade's `_require`. After the split they raise only
from `refute()`'s body. That is an improvement for the capability row, but the preview then
accepts a request that `refute` rejects before its first draw. Remediation: add these to the
"not previewed" paragraph and the record's notes, and scope W3's parity statement to refusals.

### 64. Nit (G2). The point plasmode law fits more than its treatment model

`PlasmodeLaw.fit` fits the treatment model unless the mechanism is known, plus a frozen logistic
model for missing outcomes, missing treatments and an intermediate where the data have them
(`_point_generated.py:782-815`). The plasmode row's preparation should count each, and none for a
known mechanism.

### 65. Nit (G2, G3). Witness order

Both plans list W9 before W8. Renumber, since the packets cite witnesses by number.

## Findings: G3

The seed design is sound: `resolve_assessment_seed` draws fresh entropy only when neither the
call nor the estimator is seeded (`utils/random.py:70-82`), and passing the stored seed as
`random_state=` reproduces the root seed for every test, so the resumed call equals an
uninterrupted seeded one. The request key uses the resolved seed, not the raw argument. Default
`TMLE` and `LTMLE` configurations normalize through `_normalize` with no address in any part
(probe).

### 62. Minor (G3). The key walk does not reach callables inside configuration objects

The walk adds two cases to `_normalize`: learners with `get_params`, and callables. Every other
configuration object (`learned_rule`, `regimens`, `interventions`, `policies`, `stopping`,
`split_plan`, `effect_modification`) falls through to `_normalize`'s `repr` fallback
(`_assessment_cache.py:107-108`). The shipped reprs there are process-stable
(`DynamicRegimen` prints `d:<name>` or `q:<name>`, `regimen.py:576-646`), but a nested learner's
repr is not when it holds a callable (`FunctionTransformer(func=lambda ...)` inside a
`LearnedRule`), and the lambda rule never sees it. A `functools.partial` has no `__qualname__`
and its repr carries an address. Both make every resume refuse as "estimator differs". That is
safe, but it contradicts "never through `repr` of a configuration" and the subprocess case of
W1. Remediation: walk dataclass objects by their fields and a `partial` by `func`, `args` and
`keywords`, so the lambda rule applies inside them. Otherwise, state the fallback and add a W3
case showing that such a configuration refuses with a message naming it.

## Findings: G5e point, clustered

The change is bitwise: `np.unique` and `np.flatnonzero` over the same frozen array give the same
labels and members, and the generator call and the concatenation order are unchanged (probe,
integer and float labels). `_rows` also runs inside the arm-retry loop of `draw`
(`_point_generated.py:939-953`), so the saving is per attempt.

### 61. Minor (G5e point). Pilot, n and field placement

- The acceptance names a threshold (1.10 at 1,000 clusters) from the review's probe alone. The
  projection (0.048 s removed from about 0.24 s per draw, a ratio of about 1.2 to 1.25) leaves
  a margin of about 0.09 to 0.13 in log ratio. That is enough only if the paired SD is small,
  and the 0.24 s denominator is the iid refit, not a clustered one. Add the 5-pair pilot of the
  implemented change and n by plan 2.2, as G5e longitudinal does.
- `PlasmodeLaw` is a frozen dataclass with array fields. Compute `labels` and `members` in
  `__post_init__` as `field(init=False, repr=False, compare=False)` set with
  `object.__setattr__`, so `dataclasses.replace` and any direct construction cannot carry stale
  members.

## Findings: G5 evidence and below-threshold verdicts

### 63. Minor (G5). The quoted point figures come from a run the files no longer hold

The six point profiles were rewritten at 12:07 to 12:08, after the plan's figures were taken, and
the current files differ:

| figure | plan | current file |
| --- | --- | --- |
| point plasmode `replacement` | 0.321 s over 10, 32 ms | 0.279 s over 10, 28 ms (14.8% of the 1.882 s refute) |
| frozen `cumsum` | 0.016 s, 1.6 ms | 0.014 s, 1.4 ms |
| measurement-error `sample` | 0.300 s over 40, 7.5 ms | 0.316 s over 40, 7.9 ms |
| negative-control draws | 1 | `argv` passes 2 (the test makes one refit) |

The longitudinal and survival profiles (11:51) predate `lprof.py`'s `argv` line, so they still do
not record `R`, though the plan says the profiles now print their arguments. No verdict moves
across 5%. Remediation: quote from the files as they stand, or restore the run the figures came
from, and rerun or annotate the longitudinal profiles with their `R`.

## Checks with no finding

- **G5c.** The text matches review 2's finding 47 and the five-pair pilot. The witnesses assert
  that the baseline built a band, so the equality is not vacuous.
- **G5g.** The rule and its scope are unchanged from round 2. Continuous survival is settled with
  the reason the code gives (`survival/engine.py:833`, `inference/multiplier.py:1032-1060`).
- **G2 routing and refusals.** The placebo refits run on the estimator itself without
  `hold_rule` (`refute.py:5439-5444`), as the table prices them, and the noise and seed-spread
  refits hold the rule (`:5554-5578`), as the replay-copy rule says.
- **G3 storage and order.** Unchanged since round 2. They resolve round 1's findings 19 to 21.
- **G1.** Not revised. Nit 56 (`_SAFE` fragments) is still open and does not gate.
