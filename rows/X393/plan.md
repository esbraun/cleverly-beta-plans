# X393 Warn about node bounds in longitudinal variance refits
Rev 3, 2026-12-30

Keep every estimate and interval. Tell the user when targeting stopped short
in a variance refit with a declared node bound. This repairs silent reporting.
The interval can still miss badly. There is no calibration claim.

## 0. Sources read

Library at `f692d5fe2474410363e82ca6718dda70aaa77f76`. Below, E, S and H
mean `src/cleverly/longitudinal/estimator.py`, `sequential.py` and
`hazard.py` in that directory. Other source paths start at `src/cleverly/`.

- `docs/technical-reference/longitudinal-tmle.md:52-86,469-491,2034-2048`
  gives the fixed-plan recursion, score, scales and held hazard cells.
  `docs/technical-reference/inference.md:2773-2805,2897-2904` gives the
  documented limit, existing exceptions and sensitivity check (PR 1375).
- `CLAUDE.md:19-48`, `docs/architecture-invariants.md:10-42`,
  `docs/roadmap.md:228-237,367-385` and
  `docs/development/testing-strategy.md:140-158,315-330` set evidence,
  saved-result and testing requirements. No external theorem is used.
- [Scope](scope.md), [first check](independent-plan-review-check.md),
  [second check](independent-plan-review-2-check.md) and
  [second review](independent-plan-review-2.md) establish the two stops.
  [X369 build report](https://github.com/esbraun/cleverly-beta-plans/blob/ed5371ff/rows/X369/build-report.md) lines 11, 17, 44 and
  [later check](https://github.com/esbraun/cleverly-beta-plans/blob/ed5371ff/rows/X369/independent-review-2-check.md) describe pending changes.
  Their implementation is unavailable here. No claim below depends on it.
- Run the named scripts under [probes](probes/) from the workspace root with
  absolute `tmle/src` then `tmle` on PYTHONPATH, Python 3.13, one numerical
  thread. Matching text files contain the results. The trial runs in memory.

## 1. Scope

One recorded `DataWarning` per qualifying LTMLE variance calculation,
including calls through a study. No new option, refusal, label, support
reason or change to an estimate, failure, interval, covariance or band.
Keep all targeting controls and the original centre. A different solve
estimates the spread of a different statistic. No change to full-fit status,
influence-curve inference or point TMLE. This supersedes both stopped plans.

**S3 stays.** A silent risk with two opt-ins can be large. This is a documented finite-sample limit of opt-in inference, with no evidence of incorrect covariance arithmetic. No usage data.
[replay3.txt](probes/replay3.txt) on main gives these converged fits,
both labelled `experimental`, neither with any warning.

| seed and target | estimate | SE | 95% interval | SE without bound |
|---|---:|---:|---|---:|
| 90000, mean one, truth .08 | .041900 | .015618 | [.003684, .080116] | .028258 |
| 412, risk one at 1, truth .10 | .066801 | .010744 | [.040511, .093091] | .017255 |

[frequency3.txt](probes/frequency3.txt) finds no exposure in 648 archived
default fits (288 longitudinal). In [rates3.py](probes/rates3.py), seeds
39310 onward, eight balanced clusters, the predicate fires on 0/12 unbounded
means, 0/12 bounded common means (.32), 6/24 bounded rare means (.10)
and 6/24 hazards (.10). Of the last two groups 6 and 5 previously had no
warning. All 12 have an interval. These small screens measure frequency
on these laws only. See [counts](probes/adjacent3.txt) at end.

## 2. Theory and exact rule

For a fixed regimen, identify its mean by backward conditional expectation
from the final outcome (event indicator through the horizon for a risk)
under consistency, sequential exchangeability including censoring and
positivity. Write Q_t for the conditional mean under that plan, Q_{T+1}=Y,
psi=E Q_1 and H_t for cumulative treatment and observation ratios.
The curve is Q_1 minus psi plus the sum of H_t times (Q_{t+1} minus Q_t).
A difference subtracts curves. The targeted intercept solves the corresponding
weighted residual equation. A declared range can preclude a root. S:5011-5042
then keeps the initial predictions. In hazards the bounded walk can stall
even with events left (H:4034-4051). This can compress the spread.
There is no general sign or coverage guarantee.

Keep the existing targets including fold-specific policies, nuisance assumptions,
weights, score checks and variance conditions. Smooth inference still needs
regular fits, adequate overlap, representative independent clusters without
a dominant unit or a valid replicate design, and bounds that do not disrupt
the expansion. For fixed plans the usual product errors and any unsolved
score remain. The change adds identically zero to the estimator, curve and
remainder on every sample. There is no new estimated-index regression or
linear remainder, and no extension of inference to active constraints.

For deletion vectors z_g keep (J−1)/J times the sum of outer products about
their mean. For replicate vectors keep scale times the sum of rscale-weighted
outer products about the full estimate for MSE, otherwise the arithmetic
mean over positive scales (`inference/cluster_jackknife.py:484-509`,
`inference/replicate.py:308-319`). Keep every failure check, boundary
supplement, df and critical value. Dropping the private payload restores
precisely the old ordered inputs to both variance routines.

**Predicate and output.** Use these steps in order.

1. Inspect only returned inner results of the two variance workers.
   For the jackknife use the existing positive-mass cluster tasks. For
   replicates inspect only `rw.rscales[r] > 0`. A raised refit or a
   no-follower short circuit supplies no witness. Keep processing zero-scale
   columns exactly as today for all other purposes. Count returned results
   even if some or all of their estimates are withheld. The message describes
   targeting attempts and makes no claim that any particular SE used them.
2. In repeat order take B = `draw.replay_recipe.node_bounds` of the refit.
   Skip empty B. These are resolved pairs, excluding the outcome range
   (E:1944-1946,12621-12738). In `draw.fits.values()` order do the following.
   Return the first witness only. No match gives None.
   - Without a hazard record, scan stored steps in order. Match when
     `s.time in B.get(f.cause, {})`, `s.fluctuation is not None` and
     `not s.fluctuation.converged`. Use that bound, `f.regimen.label`,
     `f.cause`, `f.horizon` and `s.time`. Fold conjunction at S:6932-6940
     already sees a later failure. Ignore the joined reason.
   - With a hazard record h, require `not h.converged`. Scan B in stored
     cause order then node order within cause. Match the first node
     `t <= f.horizon` across causes. A shared record can match through any
     horizon carrying it. Use that bound and its cause and node. Report
     `tuple(dict.fromkeys(target[0] for target in h.targets))` as the
     targeting set (H:1539-1549), without ranking or assigning failure.
     Joint scores can couple causes. Never read exclusion, pinning or
     failure codes as an arm locator. No threshold on the event fraction.
3. Count each matching task once. If zero, emit nothing. Otherwise after the
   existing failed-refit warning, call `_warn(..., DataWarning, stacklevel=3)`
   once in the parent variance method. Use the first match in task order.
   No gate on full convergence, separation, constant outcomes, status,
   reporting subset or projection. No change to warning suppression.
4. Exact message, joining these parts with one space. Choose the lead by route and the detail by the first witness. Format counts and
   one-based node indices in decimal. Use Python repr for strings, tuples,
   cause (None means no named cause), `float(bound.time)` and `bound.reported`
   (S:570-590). Never convert an internal cluster code to a user ID.

   - For the jackknife start with “Targeting did not converge in {count} returned
     cluster jackknife refit(s) with node_bounds. The first such refit omitted
     internal cluster code {code}.”
   - For replicates start with “Targeting did not converge in {count} returned
     positive-scale replicate refit(s) with node_bounds. The first such refit
     used column {rw.columns[r]}.”
   - For a mean add “The solve for regimen {label}, cause {cause}, horizon
     index {horizon} stopped short at node {t} (grid time {time}, outcome
     bounds {pair}).”
   - For a hazard add “Hazard targeting for regimens {labels} stopped short.
     The refit declared hazard bounds {pair} for cause {cause} at node {t}
     (grid time {time}). This does not locate the failure within the walk.”
   - Finish with “A bound can reduce refit variation and make standard
     errors too small. This fit-wide check cannot establish the cause or
     identify affected intervals. If scientifically reasonable, repeat
     with the same design and seed without node_bounds and compare estimates
     and standard errors. Report sensitivity before relying on intervals.”

The user can check the indicated deletion or weight column for sparse follow-up,
and compare the entire curve, contrasts and bands. If removal changes the
scientific assumptions, report that limitation. If the comparison withholds,
report its status. Never select by significance or promise a sound fallback.
This gives the user observed information beyond a general warning in a manual.
A cap on a bounded solve can alert too. A converged but distorted refit can
escape. Silence certifies nothing.

## 2a. Early challenge

**1. Can it work at all?** [Choice](probes/choice3.md) and
[first check](probes/check3.txt) preceded the remaining work.
The gain required is an observable alert on both silent witnesses with no
numerical loss and silence on converged and unbounded controls. A truth
oracle with the same fits, statuses and availability could flag a miss
where the comparison covers. At 412 the unbounded interval [.02459,.10903]
covers .10. At 90000 both intervals cover .08. We catch the former and
also alert on the latter. Both bounded controls and four unbounded controls
are quiet. The oracle and warning each improve coverage by exactly zero
under the preserve-all rule. A rule claiming to correct SEs would fail.

[oracle3.txt](probes/oracle3.txt) rereads all eight archived J by p cells,
600 each, .03 floor, 12 rows per cluster. Both intervals show in 4,732,
bounded alone in 68, unbounded alone and neither in zero each for the
mean and difference. The archive's open-refit-only flag selects 530
(164,116,85,13 at J=8 and 119,25,8,0 at J=20 in increasing p order).
It is a proxy, since it omits some failures and lacks per-node records.
Among those 530, both cover 361 means, unbounded alone 125, bounded alone
zero and neither 44. For differences the counts are 493,11,0,26.
These are descriptive paired counts, with no post-selection coverage claim.
Zero intervals removed, including the 334 contrasts (320 covers) and
437 policy intervals (424 covers) lost under rev 2
([review](independent-plan-review-2.md), lines 303-307).

**2. Which routes reach the code?** Searching both worker names finds
only E:9495-9508 for longitudinal fits. The point workers
(`estimators/tmle.py:5527-5536`) are separate. Test IDs below refer to §4.

| route | disposition |
|---|---|
| Direct fit, study options, nested or saved-estimator refit | covered T1,T6 via `methods.py:2007-2010`, E:9085-9091,9244,12032-12049,12102-12138 |
| One split, weighted and grouped folds, static, dynamic, fold-average, policy and mixed arms | covered T1,T4. Use the returned fits, never relearn for the warning |
| Configured repeats, replicate cross-fitting, competing variances, missing design, inadmissible learners, continuous treatment, learned regimen, invalid fold mass | existing refusals T4 per E:8080-8209,10025-10041. No new refusal |
| Supplied folds and seeds | E:12162-12182 accepts overrides. T4 checks the actual worker draw. Multiple supplied splits on main still use draw zero for variance. X369 owns this and the supplied cross-fit replicate refusal |
| Iterated means, survival, repeated outcomes, competing causes, projection, hazard per horizon, one-step and backward walks | covered T2,T3. S:1316-1321,1445-1449, H:4220-4230,5284-5292 and `longitudinal/hazard_backward.py:1220-1248` supply convergence |
| Zero mass, zero scale, no followers, empty cells, separated, constant or unconverged, exception | covered T1,T4,T5. Existing failures keep precedence for inference |
| Contrasts, ratios, restricted means, stored draws, bands, replay | values untouched T3,T6 per E:2968,3085,3374,9553-9580,11927,15846. The warning belongs to the whole fit only |
| SDR, IPSI, baselines, working models with bounds, separable effects and other constructions unable to request both options | existing refusals or outside workers, E:8117-8127,13636-13642,13809-13812,14132-14135 and `methods.py:232-244` |
| Planning calls, point estimators, influence curve, linearized variance, bootstrap and truncation replay without these workers | untouched T6, E:9467,10464-10467,12184,15883 |

**3. Hardest inputs.** [attack3.txt](probes/attack3.txt),
[detail3.txt](probes/detail3.txt) and [final3.txt](probes/final3.txt).

- Hazard 412. Deletions 5 and 7 leave 6/105 events below .065 with
  no exclusion (second review line 73). SE falls 37.7%. Both algorithms
  alert twice by task, once by fit. Iterative gives `bounds_pinned`,
  one-step `max_iter_reached`. Adding zero gives a joint target list for both
  regimens. The list is truthful, naming one as the culprit would be a guess.
- Isotonic 400. Deletion 6 averages .33893 and .33362 into .33627
  (second review line 15). The later fit alone gives the witness, horizon
  2 at node 1. Both intervals stay, SEs .0588025 and .0360113.
  Projection replaces levels while preserving steps (E:5100-5124).
- Custom replicate 408. Absent or zero-scale extra column gives no alert
  and SE .0219978 (MSE) or .0219972 (live centre). Scale one yields
  exactly one match and .0220745 or .0220645. Counting columns regardless
  of scale would give a spurious warning.

**4. Stop.** Retain the documented limit alone if a faithful implementation
cannot surface both primary examples and the pooled witness, assigns a joint
failure to a particular arm, warns on the zero-scale-only or full-range controls,
or requires changing statistical output. Diagnose a failed test first.
Do not fall back to either stopped rule.

## 3. Code

- In E near `_SequentialEstimator` (E:7755) add a private pure witness
  function taking a returned LongitudinalResult, returning the detail string
  or None. Build it inside each worker after the existing exception handler,
  outside suppression. Never turn an error in diagnostics into a failed refit.
  [final3.py](probes/final3.py) gives the exact fields. Earlier
  [check3.py](probes/check3.py) used the largest fitted horizon across
  records. Use the carrying fit instead to avoid associating an early
  per-horizon stop with a later declaration. Single-horizon counts coincide.
- E:8213-8316 and 8339-8420 only. Wrap each existing worker triple with
  that optional string, None on all early exits including errors. Keep
  KeepingError propagating. In the parent strip the payloads in input order,
  passing all triples unchanged to `refit_estimates` or `jackknife_estimates`
  (`inference/replicate.py:1052-1096`, `inference/cluster_jackknife.py:750-775`).
  Reuse worker code for cluster and `rw.columns[code]` for column.
  Never mutate shared state. No extra fits, RNG, score evaluation or
  result fields. [trial3.py](probes/trial3.py) prototypes transport with
  abbreviated text. No runtime patching in the library.
- Use existing task ordering (`utils/parallel.py:143-205`), recording
  (`_warnings.py:126-156,250-272,327-358,403-426`, E:2695) and summary
  (`longitudinal/_summary.py:1092-1105`). Respect filters, including
  warning-as-error. Keep suppression of inner messages. The parent result
  saves the record even under an ordinary ignore filter. No migration.

## 4. Tests

Add `tests/unit/test_longitudinal_bound_refit_warning.py` with compact
parametric fits. Use `tests.conftest.FAST_KWARGS` where compatible.
Test information and behaviour, never snapshot prose. Re-run each positive
fixture with the helper returning None and compare all numbers, support,
failure lists and previous warning records. Use exact equality on the same
deterministic path, absolute tolerance 1e-10 plus relative 1e-8 for independent
arithmetic. A mutation that always returns None must fail each positive test.

- **T1.** Recreate `replay3.py` mean. Assert full convergence, two matches
  and one recorded DataWarning with count, cluster code, regimen and grid
  time. Directly count raw events on deletions as an independent witness
  (one of 42 below .03 versus two of 48). Recover the covariance from
  the eight returned vectors. Include the other arm and difference. Reflect
  Y and swap to upper .97, then use 10+20Y with declared range [10,30]
  and lower 10.6. [limits3.txt](probes/limits3.txt) shows two matches
  and SE .312361 on that scale. Require reported units. Check None, {},
  full range, tiny floor and converged control. A short capped bounded
  walk can warn even when no exclusion is recorded. No message here for a
  cap without node bounds.
- **T2.** Seed 412 with one and two regimens. Require empty exclusion
  lists on the two witnesses and the actual targeting set. Test the
  one-step branch with a small step budget or a copied nonconverged record
  to keep CI fast. Mutate a copied pair of per-horizon records so only the
  first fails with only a later bound. Require silence, then attach the
  failed shared record to the later fit and require a match. Test another
  cause's bound, non-integer grid time and a backward record whose first
  node converges but another fails. Require the aggregate verdict.
- **T3.** Seed 400 from `attack3.py`. Check the actual pooled deletion,
  single alert, witness horizon 2 and both retained intervals. Check an
  unpooled control, stored risks, restricted means and a derived difference.
  The diagnostic scans all fits even when only earlier levels are reported.
- **T4.** `rates3.py` policy 39310, five folds, 20 clusters. Three of 20
  returned refits have a later failure with first fold converged and
  joined failure None. Require three matches on this base and unchanged
  joined records. With X369 remeasure counts against the actual returned
  folds. Include a mixed fixed plan, a single frozen grouped split,
  repeat and cross-fit refusals, and a zero-mass cluster (seven tasks
  and two hits in `limits3.txt`). Constant-zero outcomes give eight hits
  and keep their supplement. Exercise a lost arm, separation and injected
  exception, including the no-return branch and KeepingError propagation.
- **T5.** Custom design 408, both centres and all three scales of §2a.
  Require the column name and zero extra alerts for absent and zero.
  Change only the extra scale to one. Check the outer-product sum directly.
  Include a zero-weight follower failure and an existing failed-refit
  warning beside a successful match. Check a replicate band with t reference.
- **T6.** Through the study and direct APIs compare serial and parallel
  ordering. Check filtered and muted records, nested suppression, summary,
  same-version dumps/loads and saved-estimator refit. Recompute contrast
  and ratio (`detail3.txt`, SEs .057464 and .351011). No duplicate warning
  on access, replay without the workers, or load. Include negative point,
  unbounded, influence-curve and linearized controls. Exercise a refutation
  that reruns the estimator and check its existing warning collection.

## 5. Studies

**Zero studies move, zero stand with changed numbers, zero rerun.**
[studies3.py](probes/studies3.py) reads the registry
(`tests/studies/evidence/registry.py:610`), manifest study modules, runner
and property sources and committed summaries. [Inventory](probes/studies3.txt)
covers 250 studies, 4,257 summary and 420,984 property rows. No source
set in this screen names both node_bounds and either variance keyword.
The only study declaring node bounds uses the default variance
(`tests/studies/canonical_survival_node_bounds.py:205-224`).
The source scan is a filter. Its broad jackknife string count includes
reference and aggregate rows and its initial detail list omits the mixed
point and longitudinal study. Use the following executed check for paths.

[smoke3.py](probes/smoke3.py) instruments the trial on property draw 0
of each adjacent fit cell from committed rows. [adjacent3.txt](probes/adjacent3.txt)
lists every row of these four, including all unfitted primary, aggregate,
reference, floor and control rows. Draw means the source fit ran, including
the source of derived controls. No verdict was regenerated.

| study directory under tests/canonical | draw sets | returned variance refits | CPU s |
|---|---:|---:|---:|
| few_cluster_floor_tmle, in-sample LTMLE | 38 | 546 | 8.09 |
| few_cluster_floor_ltmle, cross-fitted | 26 | 468 | 45.06 |
| replicate_weight_ltmle, L31 BRR and JKn | 2 | 94 | 3.45 |
| survival_node_bounds, sources for 26 property rows | 2 | 0 | 2.08 |

None of 1,108 returned refits resolved a bound. See
`tests/studies/few_cluster_floor_tmle.py:612-642`,
`few_cluster_floor_ltmle.py:264-298,346-358`, `replicate_weight_ltmle.py:215-226,581-590`
and `survival_node_bounds_properties.py:350-363,496-508` in that directory.
The other 246 have no fit in the smoke. All their rows screen outside the
intersection. No absent replicate table was needed. No new statistical
claim, gate, comparator, supported label or floor. No fix to a measured
quantity or evidence invalidating a verdict. All 250 are unaffected.
No Recorded before entry. Repeat the screen at build and investigate
any hit or runner error before classifying. Never treat a failed call as clearance.

Registered budget 0 CPU-hours, no study shards. Inventory 41.77 CPU s,
smoke 58.69 CPU s, together .028 CPU-hours. One serial verification shard
per tree fits the 8-hour, four-core, 14 GB budget. Budget .1 CPU-hours
for two checks. No calibration sizing, power, .92 gate or red-cell
reinterpretation applies. If a number or availability changes, stop at
the first discrepancy, diagnose and return to review. Never drop a cell
or infer calibration from retained intervals.

## 6. Plots and assessment

No result class, fitted method, engine, target, estimand, support key, kind,
plot matrix entry or exemption added. Every plot and assessment keeps the
same numerical inputs and eligibility. Existing calls that refit can collect
the warning, including `validation/refute.py:4026,6870-6918,7218` and
`sensitivity/_simulated_confounding_longitudinal.py:825` under their own
filters. Learner checks switching to linearized variance bypass the replicate
worker (`validation/_learner_assessment.py:496-500,633-634,724`).
Never promote a nested alert to a statement about the original fit.

## 7. Docs

- Update `docs/technical-reference/inference.md:2773-2805,2897-2904`.
  Keep the measured table and selection caveat. Replace blanket silence
  claims with §2, including the distinction between slow targeting and a
  binding constraint, exceptions, missed cases and the sensitivity workflow.
- Update `docs/technical-reference/longitudinal-tmle.md:489,2048` and
  `docs/technical-reference/replicate-weights.md:76-81` with the warning,
  units, hazard scope and link to that workflow. Add the same pointer
  to E:13429-13454. Keep learner choice and validation with the user.
  No X393 entry exists in `docs/roadmap.md` at this pin.

## 8. Order and dependencies

Independent challenge before code. Recheck X369 on the build base and
preserve its split guards and policy handling if present. No dependency
on unmerged fields. Run failing tests, implement, check both variance suites,
node-bound tests, serialization, summaries, assessment and the screen.
Run Ruff, mypy, static tier, docs impact, prose and docs build per
`docs/development/contributing.md:152-166`. Use targeted tests in a lean
checkout and full fast suite in CI. Independent finished-change review
before handoff. Rechallenge a change to the rule.

## 9. Open questions

- **Withhold instead?** No. The observed event warrants a sensitivity
  check. It cannot select invalid intervals. Keep all intervals and labels.
- **Warn on a full-fit warning too?** Yes. A count of returned variance
  refits is additional information, including when another status withholds.
- **Identify a particular hazard arm?** Only name the targeting set.
  Identifying the binding cause would need information the record lacks.
  No unresolved decision blocks review.
