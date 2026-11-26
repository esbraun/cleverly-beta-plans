# Review of `plan-cg.md` rev 1 (X112 parts (c) to (g))

Reviewed at cleverly-tmle `origin/main` = `648d434e2`, the plan's base, so no line number has
moved. Throwaway worktree, probes in the session scratchpad (`p/c.py`, `d1.py`, `d2.py`, `e.py`,
`f2.py`, `l8.py`, `r.py`, `g51.py`), run with `-W error::RuntimeWarning`.

## Verdict: approve with changes

The verdicts hold, and so do the examples I re-ran. The f0 diagnosis is right: this is a bug, not
a design choice. Three items block f0 and one blocks PR f, because as planned f0 would cause a
regression and its tests would miss one. Each fix is small.

## What I re-ran (all match the plan unless noted)

| example | full size | fast-tier size | label |
| --- | --- | --- | --- |
| (c) price rise, n = 2,000 | `-0.042 (-0.0634, -0.0217)`, fit 0.39 s, no warning; summary prints `Policy ratio: classifier (default: ...)` | n = 200: runs, `SparseInfluenceWarning` only (not an error under `pyproject.toml:133-136`) | `supported`, row `G39.ltmle.tau3`; the row's limits carry "variance='policy_weighted' is experimental on this row" |
| (d) longitudinal trend line | intercept 0.4505 (0.403 to 0.498), slope 0.1709 (0.139 to 0.203), 0.54 s. The least-squares line through the truth (0.419, 0.644, 0.780) has slope 0.1805 and intercept 0.434: inside both intervals | n = 200 runs | both `supported` |
| (d) survival trend line | time 0.117 (0.104 to 0.130), arm1 x time -0.029 (-0.047 to -0.012), 0.36 s | n = 200 runs | all four `supported`, row `G60.survival` |
| (e) four estimators, seed 1, `horizons=(4,)` | tmle -0.146, sdr -0.146, gcomp -0.149, ipw -0.147. The key `ate_regimen[arm1 vs arm0 @ t=4]` exists with `horizons=(4,)`, which closes the plan's "verify during implementation" | n = 200 runs (one `SparseInfluenceWarning`) | tmle `supported` (`G14.continuous_time`), the rest `experimental` |
| (f) L-4 clusters, n = 600 | 12 clusters. `influence_curve` passed explicitly is accepted. CI 0.165 to 0.504, df 10, 0.09 s; jackknife 0.141 to 0.528, 0.63 s | n = 200: 4 clusters, df 2, both run | `supported` (`G07`) and `experimental` |
| (f) L-5 SMART (planner's `f6.py`) | 0.4375 (0.3753 to 0.4951), 0.15 s, under both sets of names | hand-built frame, not shrunk | `supported` (`G21`) with `A1/A2/C1/C2`; `experimental` "differing on qualifiers (first and second and stayed and stayed2)" otherwise. **Defect confirmed** |
| (f) L-8 `LearnedRegimen` | (0.7346, 0.8111), 0.37 s; `describe()` prints 0.97 to 1 and 0.94 to 1, disagreement 0.0315 and 0.144 | n = 200 runs, with a `SparseInfluenceWarning` | `supported` |
| refusals (`r.py`) | `MSM.linear()` over plans gives `DataError`; a design without `design_kind` gives `CapabilityError`; with a working model, `isotonic=True` and `policy_weighted` give `CapabilityError`; `ipsi` on `TimeToEvent` gives `CapabilityError`; `sdr` with `survival_model="hazard"` gives `MethodConfigurationError`; `.ci` of `gcomp` with a scikit-learn learner gives `CapabilityError` | | |

Other facts I checked: the grid rows `G19`, `G20` (`_support_rows.py:5000-5011`), `G21` (`:5013-5018`), `G33.known`
(`:5186-5192`), `G39.*` (`:5503-5570`), `G45.*` (`:5436-5460`), `G47`, `G51.declared` (`:6581-6590`)
and `G60` exist and match the plan's use of them. `policy_weighted` is licensed at two and five
nodes and experimental at three (`POLICY_NOTES`, `_support_rows.py:3056-3085`;
`longitudinal-tmle.md:2885-2888`). The cap holds a row at its own dose (`interventions/policy.py:337-345`),
so `Scale(1.1, cap=8.0)` never leaves the band. Revenue's declared support is [0, 10]
(`datasets/pricing.py:553`). The X54 floors are 6 in sample and 4 cross-fitted on the measured designs,
and 20 for every other design (`_inference_status.py:136-215`). Every anchor the plan links exists.
The only inbound link to the renamed heading is `msm-projections.ipynb:1546`.

## Blocking

1. **f0 breaks a second reader of `key.qualifiers`.** `longitudinal_key` passes the qualifier set
   to `_longitudinal_nuisance_learners(estimator, data, key.qualifiers)` (`_support.py:1443-1445`).
   That function compares it by column name with `data.decision_name(t)` and
   `data.censoring_names` to decide whether the treatment and censoring learners are used
   (`_support.py:821-835`). With position-keyed qualifiers, `set(decisions) <= known` never holds.
   A declared mechanism would then count the unused treatment and censoring learners. A clustered
   fit on the `t` tier with a default (adaptive) treatment learner would gain `adaptive_nuisance`
   (`_adaptive_qualifiers`, `:773-789`) and could move to `experimental`. The plan never mentions
   this consumer.
   *Change:* pass the name-based `known_factors` argument, not `key.qualifiers`, to
   `_longitudinal_nuisance_learners`, and build the positional qualifiers separately. Add a test:
   a clustered `t`-tier declared fit with an adaptive treatment learner gains no
   `adaptive_nuisance` (a nonzero witness for this branch).

2. **The f0 tests do not pin the parts of the new key.** The rename witness plus its by-name
   mutation control (plan §4, PR f0) catches only a return to names. A mutation that drops the
   node index (`known_treatment`) or the role (`known@1`) also passes the rename witness, and so
   would over-cover G21 and G45. CLAUDE.md "Scientific changes" asks for a control that fails when
   a component is wrong.
   *Change:* add two controls. (a) A partial declaration must not reach the full-declaration row:
   treatment declared at both nodes but retention only at node 1 must not match `G21`. (b) A
   position swap must not reach a positional row: retention declared at node 2 instead of node 1
   must not match `G45.*`. Also update the existing tests that assert names:
   `tests/unit/test_support_rows.py:440,444` (the `G01`/`G21` changed-axis cases use
   `frozenset({"A1"})` and `{"A1", "A2"}`) and
   `tests/unit/test_known_mechanism_weights_longitudinal.py:603-604`. The plan only says to "check"
   for such tests.

3. **Take the censoring position from the loop index, never from the `time>=g` name.** The plan
   says "`time>=k` is the generated censoring name; key it as `known_censoring@k`". The generated
   name is `f"{time}>={g}"`, with `time` the user's time column and `g` the grid value
   (`longitudinal/data.py:1688-1689`). So the `G45`/`G51.declared` qualifiers already depend on the
   user's names *and* on the grid values. Probe `g51.py`: the `survival-dr-tmle` known-scenario fit
   reads `supported` (`G51.declared`). With `time` renamed `followup` and `A` renamed `arm` it reads
   `experimental`, differing on `arm and followup>=2 ...`. And the grid value is not the node: the
   study declares `censoring_probabilities` keyed 1 to 4, and the key holds `time>=2` to `time>=5`.
   Parsing the name would also break `architecture-invariants.md:155-156` ("Do not parse
   user-visible names ... retain a structured index").
   *Change:* emit `known_treatment@{t}` and `known_censoring@{t}` inside `_known_factors`'s loop,
   or in a sibling helper (`longitudinal/estimator.py:1767-1772`). Recompute the five rows'
   qualifiers from node positions, and confirm them against `tests/studies/support_cases.py`
   (`G21` `:1831`, `G33.known` `:1958`, `G45` `:2133-2134`, `G51` `:2902`). Leave
   `config.known_factors` as names: the summary prints them (`longitudinal/_summary.py:119,168,970,1054`)
   and the tests assert names (`test_known_node_mechanisms.py:630,711`, and others).

4. **PR f, the jackknife sentence is false.** The plan's prose says the jackknife has "no study
   [that] covers it yet, so it reads `experimental`". The two floor studies did compare it:
   "admissible from 6 clusters" for in-sample `LTMLE` and "from 10 clusters" for cross-fitted
   `LTMLE` (`inference.md` "Cluster jackknife", table at `:756-761`). The label is experimental
   because "No support row lists the jackknife" (`:763`).
   *Change:* say that the few-cluster studies compared it with the default interval, and that it
   stays experimental because no support row lists it. Link `inference.md#cluster-jackknife`.
   Also link its refusal table rather than listing three of its four conditions: it also refuses
   `repeats`, learned rules, policy-weighted variance and continuous or vector nodes (`:740-745`),
   which the review's L-4 fix names.

## Non-blocking

1. **Is the name-keyed qualifier intended? (open question 2): no.** No test, doc or comment says
   the key holds column names. The `SupportKey` docstring says "A longitudinal key holds the known
   factors" (`_support.py:366-367`). The keying arrived with the rows themselves (#638 and its
   merges, 2026-11-13). The neighbouring `separable_first` already states the rule this fix follows:
   "The key holds the position and not the label, which no row can name" (`_support.py:1351-1355`).
   No row relies on a partial declaration matching by name. Each of the five rows is the full or
   positional declaration of its own study. Two more witnesses are worth adding because they show
   the defect is general. A `LongPanel` fit always names its nodes `"offer@t"` / `"active@t"`
   (`longitudinal.md:93-102`), so before f0 no declared long-panel fit can reach `G21`. And a column
   named `adaptive_nuisance` or `tilted_mechanism` would today enter the key as that qualifier.
2. **f0 moves no study verdict.** Verdicts come from committed cells. No committed artifact stores a
   support key or qualifiers: the only `"qualifiers"` hits outside `src/` are in prose (searched
   `tests/canonical`, `docs`). Each study's own case is built with the study's names, and so it
   still lands in its re-keyed row. Labels and nothing numeric change: both namings give the same
   CI, and only `band_support` and `support_for` read the row. Do add to f0's docstring edits the
   `known_factors` parameter docs (`_support.py:343-344`, `:2324-2325`) and the row comment
   "(the qualifier ``time>=1``)" (`_support_rows.py:5429`). Re-read the
   `sequential-offers.ipynb` sentence "the nearest one differs in the treatment ... and in the
   logged probabilities": the nearest-row reason may change wording once qualifiers are positional.
   The label stays `experimental` (three levels). Run that notebook's fast-tier test.
3. **(e) reading overclaims.** "The four agree ..., so neither the outcome models nor the weights
   pull the targeted estimate" turns a check into a guarantee. Agreement is what you expect when no
   set of models is badly off; it does not show that any of them is right. Here `check_truth` gives
   -0.127. That is inside every interval, but 0.02 from all four estimates. Write "a large gap would
   say one set of models is off; here they agree to within 0.003", and optionally print the truth
   once.
4. **(e) IPSI row: a different question.** The section's premise is "the same risks"; IPSI
   estimates the risk under a change in the odds of treatment, not under arm1 versus arm0, and is
   not doubly robust (`longitudinal-tmle.md:3240`). Say so in its cell ("a different plan: an odds
   change at each time point; the treatment model must be right"), or move it under the table.
5. **Namespace list is incomplete.** `survival.md` binds the plotting functions `notes`, `overlap`
   (`:99`) and `curve`, `learners`, `overlap`, `weights` (`:337`); `longitudinal.md` binds `overlap`
   (`:65`). PR e's loop variable `learners` rebinds the plotting `learners`. Nothing uses it later
   today, so nothing breaks, but rename it (`models`) and complete the list.
6. **(f) L-8.** Print the label as well as `.ci` if the prose claims `supported`. Say "the rules
   disagree across folds on 3% of rows at the first time point and 14% at the second", not "two
   folds' rules". Add the two-node limit to the refusals, since the review lists it as one a first
   user hits.
7. **(f) L-4 example.** In `make_longitudinal(..., cluster_size=50)` the `id` column is the clinic
   label (12 values for 600 rows). Say so in one clause, since a reader takes `id` for a person.
8. **(f) L-5 example.** `stayed_2` is all ones with declared chance 1. Say why in one clause (no one
   leaves after the second treatment; the design takes one retention column per time point).
   Otherwise the reader reads it as a trick to get the label.
9. **(c) optional.** `cleverly.datasets` ships `PRICE_BANDS`, `price_rise(factor)` and
   `pricing_truth(factors=...)` (`datasets/pricing.py:215-296,441`). Keep the hand-written band and
   `Scale` (they teach the declaration), but one sentence could name them. The plan's "no truth for
   this plan" is correct: `price_rise` caps at the band ceiling, not at 8.
10. **Settled decisions: no objection.** f0 within the row, moving (not copying) the dose-interval
    paragraphs, and the heading rename with the notebook link edit all hold. The moved paragraph
    must keep its opening context ("the bootstrap does not help there"), because the reader now
    meets it outside the bootstrap section.

## PR split and scope

The order holds: c, then d, then f, then g on `longitudinal.md`; e beside them on `survival.md`,
rebased after d; f0 in parallel and merged before f. PR c moves `:423-439` and PR f shortens
`:401-408` in the same section, which is fine in sequence.

Scope coverage for (c) to (g) is complete. Against `reviews/ug-time.md`, the plan covers:

- L-2: the declaration, cap, both routes, evidence, `q_bounds`, the `policy_weighted` refusals
  (linked), vector nodes, tuned caps, `RiskRatioTilt`, the six studies plus `sequential-pricing`,
  and the `LongPanel` rows.
- L-3: both pages, with the collinear (rank-deficient) refusal.
- S-6: including competing events.
- L-4, L-5, L-6, L-7, L-8, X-1, and N-1.

Only blocking 4 (the jackknife conditions) and non-blocking 6 (the two-node limit) were missing.
