# RM42 plan review (rev 1, code at bb7a0ce)

**Verdict: amend then implement.** The five-part split and the order (codes first) are right, and
most code citations hold. Four design defects would make a fit's status disagree with its evidence,
or let a gate pass for the wrong reason. Each needs a plan amendment before code starts. None needs
a replan.

| severity | count |
| --- | --- |
| blocker | 4 |
| major | 11 |
| minor | 11 |
| nit | 0 |

Reviewer: adversarial statistician and code reviewer (Opus), 2026-10-14. Read: the plan, the support
inventory, `docs/roadmap.md` (Eligibility, Classify, Red-cell owners, RM42), Eric's source plan
(sections "Classify the analysis", 3 and B0), `AGENT-BRIEF.md`, the repo `CLAUDE.md`, and every
file:line the findings cite. No repository file was edited.

## Verified plan claims

| claim (plan section) | verdict |
| --- | --- |
| 228 `raise CapabilityError`, 434 `DataError`, 13 `MethodConfigurationError`, 5 `LongitudinalError`, 1 `NotFittedError`, 451 `ValueError`, 34 `TypeError` (3.1) | confirmed (command 1) |
| no exception class carries attributes, `exceptions.py:33-60` | confirmed |
| `_inference_status.py:46-53` Literal, `:119-166` `StatusRecord`, `:174-322` `NON_INFERENTIAL` in precedence order, `:337` `supplies_inference` | confirmed |
| `test_inference_status_registry.py:101-104` requires every reason to withhold all three accessors | confirmed (lines 100-104) |
| "consumers branch only on `supplies_inference` and the record" (3.2) | confirmed, and this is why B1 holds: about 30 sites read the predicate |
| `influence.py:934-976` `to_dict` adds `inference` at a non-`influence_curve` status | wrong as stated: it adds the column when `not self.supplies_inference` (`:956`), and its docstring promises "exactly one of `std_err` and `inference`" (`:947-948`) |
| status hooks `tmle.py:732`, `drtmle.py:563`, `ctmle.py:865`, `longitudinal/estimator.py:2691` | confirmed |
| constructors `tmle.py:805`, `drtmle.py:532`, `ctmle.py:1002,1902`, `estimator.py:2988`; `methods.py:322` `Inference`; `base.py:123` `TMLEConfig`; `estimator.py:775` `LongitudinalConfig` | confirmed |
| `CVTargeting.summary` at `base.py:526` | off: the method is `:484`; `:526` is inside it |
| `POINT_BOOTSTRAP_INFERENTIAL = True` at `tmle.py:469`; `LICENSED_BOOTSTRAP_DESIGNS` at `estimator.py:425` | confirmed |
| `_refuse_replay` at `estimator.py:521`; tipping row at `assessment.py:4099` | confirmed |
| misfiled sites sampled: `study.py:3406`, `evalue.py:567,648`, `assessment.py:2702,2706`, `estimator.py:254,260,4949-4966`, `positivity.py:1726,1740`, `omitted_variable.py:691`, `msm.py:1175,1180`, `tmle.py:3031`, `refute.py:1538,1710-1761`, `_simulated_confounding_request.py:663-797`, `_derived.py:47`, `study.py:1968,2180,2188,2216`, `validate.py:117`, `causal_data.py:1453`, `positivity.py:844`, `targeting.py:342`, `estimator.py:503-512,4243,4462`, `crossfit.py:1505`, `msm.py:292` | sites exist; `crossfit.py` "repeated" raise is `:1507`. Classification errors in M5, M6, m7, m8 |
| `serialize.py:52-68` pickles the whole result after a header | confirmed (`_write`, lines 54-68, joblib) |
| `test_serialization.py:330,516` walk the whole graph | confirmed (test names at those lines) |
| 55 studies with a comparator; 13 without; 1 without property cells (`learned-rule-cvtmle-boundary`) | confirmed (command 2) |
| `registry.py:237-241` forbids a reference when truth varies by replicate | confirmed |
| `VALIDATION_STUDIES` at `test_method_evidence.py:53`; byte gate `:2211-2224`; reporting-off-grid test `:2259`; `_matrix_policy_findings` `:2492` | confirmed |
| `document.py:183` `agreement_table`; `fill()` blanks the block when `reference is None` (`:604`) | confirmed; regeneration writes `docs/` only (`fill`, `write_lines(document, ...)`) |
| probe: 486 point and 404 longitudinal IC-reporting cells; 73 and 45 covered | confirmed (command 3), with the caveat in m10 |
| "No committed study result moves" (5) | holds for committed artifacts. It does not hold for study behavior on regeneration (M3, M6) |
| "Dependencies: none on other open rows" (7) | incomplete (M11) |
| "RM18 owns dispositions" (1, out of scope) | wrong: no `### RM18` section remains in `docs/roadmap.md`; only the `RM18-` owner ids remain (B4) |

## Findings

### B1. blocker: the predicate change drops the `experimental` label at the precedence and at most consumers

Evidence:
- Plan 3.2 step 3 makes `supplies_inference("experimental")` return `True`, and step 7 passes
  `"experimental"` into `precedent_status`. `precedent_status` keeps only
  `{status for status in statuses if not supplies_inference(status)}`
  (`_inference_status.py:404`). It therefore discards `"experimental"` and returns
  `"influence_curve"`. Every hook that composes statuses goes through it: `drtmle.py:590`,
  `ctmle.py:909`, `longitudinal/estimator.py:2858`, `inference/results.py:126`,
  `validation/simulation.py:437`, `assessment.py:4090`.
- About 15 consumer sites attach the status label only under `not supplies_inference`. At
  `experimental` they print and publish nothing:
  - frames: `estimators/base.py:466-467`, `longitudinal/estimator.py:1842-1843, 2002-2004, 2062-2063, 2159`;
  - headers: `base.py:526-528`, `longitudinal/estimator.py:2193-2208`;
  - simulation: `validation/simulation.py:397-398, 439, 461`. Line 439 orders `status_counts` by
    `[*NON_INFERENTIAL, "influence_curve"]`, so an `experimental` count is silently dropped;
  - validation: `validation/score.py:457, 467`, `validation/nuisance.py:653, 665`;
  - derived outputs: `variable_importance.py:112-120`, `sensitivity/omitted_variable.py:1173-1174, 1879`,
    `sensitivity/evalue.py:426`, `assessment.py:3014-3024`, `study.py:1758`.
- Plan 3.2 step 4 lists five surfaces: `to_dict`, `repr`, three summaries, the bootstrap line and
  the band header. It misses the curve and totals frames, `CoverageStudy`, variable importance, the
  E-value, the omitted-variable bound and the assessment items.
- The roadmap requires "Each estimate and interval carries the label".

Remediation:
1. Keep two predicates. `supplies_inference(status)` means that the interval is available.
   `is_labelled(status)` (`status != "influence_curve"`) means that a label column and a reason are
   printed.
2. Make `precedent_status` iterate `STATUS_RECORDS` (every non-`influence_curve` status, with
   `experimental` last), and filter on `!= "influence_curve"`.
3. Route every site listed above through the right predicate. Restate the `to_dict` contract:
   `inference` is present if and only if the status is labelled, and `std_err` is present if and
   only if the status supplies inference. Update `inference.md:97-99` and the architecture
   invariant table (`architecture-invariants.md:133-160`).
4. Add one witness: an experimental point fit and an experimental longitudinal fit whose label
   appears in `to_frame`, `curve`, `totals`, a `CoverageStudy` summary, variable importance, an
   E-value and an assessment item. Add a monkeypatched `precedent_status` mutation that must fail
   it.

### B2. blocker: the support key cannot see options that the inventory itself records as uncovered

Evidence:
- Plan 3.3 step 1 and Q6 keep only eight axes and three qualifiers. Inventory 2.1 folds
  `DRTMLE(guard, reduction, reduced_crossfit, update_order, randomized)` into one engine value.
  Inventory U12 records "bivariate reduction, nested reduced cross-fit, partial guards with
  estimated g" as uncovered.
- `canonical-drtmle` runs one setting: `guard`, `reduction`, `reduced_crossfit` and
  `update_order` from `CONFIGURATION` (`tests/studies/canonical_drtmle.py:375-378`). The defaults
  are at `drtmle.py:535-542`.
- Under the plan, a stacked DR-TMLE fit with `reduction="bivariate"` therefore matches D01 and is
  labelled supported.
- The same failure applies to `multiplier_kind` (inventory U22: every band study uses
  `rademacher`). It also applies to the options that X33 and X22 add (ratio trimming, Markov order,
  pooled censoring).

Remediation:
- Give each row an "estimator options" component that pins the values its evidence study ran,
  read from the runner's `CONFIGURATION`.
- A fit whose option differs from the row matches no row and classifies `experimental`.
- Keep an explicit allowlist of options that the documentation records as "not a different
  estimator", each with its citation: the learner choice, numeric `g_bounds`, the `n_folds` count.
  Print that list on the support page.
- Add a per-option mutation witness, as for the axes.

### B3. blocker: rows are transcribed by hand, and the runner test passes if a runner lands on any supported row

Evidence:
- Plan 3.3 step 5, bullet 4 only requires that each runner configuration "classifies as supported
  or point-only". A runner that lands on a row whose evidence is a different study passes.
- Spot checks of the inventory rows against the runners (9 rows: T01, T02, T06, T08, T09, T19,
  T29, T33, D01) found three faults:
  - T01 reads "bin x bounded cont". The continuous scenario of `canonical-tmle` passes no
    `q_bounds` (`tests/studies/canonical_tmle.py:240-250`). Inventory 2.3 defines that outcome
    class as "continuous with `q_bounds=None`". Only the stacked study declares `Q_BOUNDS`
    (`canonical_cvtmle.py:210`).
  - T29 writes five two-valued axes ("bin x cont", "bin x 3", "none x fixed", "IS x stk",
    "iid x 100 clusters"). Plan 3.3 step 1 lets a row "cover a set of values on one axis", which
    reads as a product of 32 combinations. `mar-attributable` runs 7 specific scenarios
    (`canonical_mar_attributable.py:10-20`). It has no stacked weighted fit, no stacked clustered
    fit and no three-arm clustered fit.
  - T33 omits the known-mechanism qualifier of the `#59` bootstrap cell
    (`ate__known_g__q_wrong__percentile`, `canonical_known_mechanism.py:102`).
- T02, T06, T08, T09, T19 and D01 match their runners (D01 apart from B2).

Remediation:
- Declare each row as explicit tuples. Allow a product only when every combination in it is a run
  cell.
- Make the test classify each study's runner configuration and each property-cell configuration.
  Assert that it maps to a row whose `evidence` names that same study and cell.
- Generate the axis values from runner metadata wherever the runner records them.

### B4. blocker: the S/r rule (Q3) cannot be computed from the real ledger and contradicts plan 3.3 step 2

Evidence:
- `tests/studies/evidence/red_cells.py` `OWNERS` maps each red key to an owner id. Dispositions
  exist only as prose in the roadmap's "Red-cell owners" table (`docs/roadmap.md:477-560`).
- The red-cell rule forbids an unfixed defect from ending as an owner row
  (`roadmap.md:484-487`). The branch "unavailable when the ledger records a defect" is therefore
  always empty.
- The `X20-bootstrap` owner reads its cells as heavy tails and a finite-sample shortfall. The rule
  therefore makes the cross-fitted and clustered bootstrap kinds `experimental`. Step 2 says they
  "stay diagnostic under any opt-in".
- "Licensing cells" is undefined. D05's red cells are `control`-role `iid_t_control` rows
  (`red-cells.md:131-134`).
- A kind with mixed green and red cells, such as G03 under `RM18-ordinary-weighted` (calibration,
  type I error and targeting-necessity cells red), stays "supported" with no stated limit.
- RM18 is delivered and has no section in the roadmap. Eric's plan, section 3, asks for "a public
  disposition for each failure: fixed, scoped limitation, experimental, or unavailable". That work
  now lands in RM42 part (c). It cannot sit in an out-of-scope bullet.

Remediation:
- Replace Q3 with a declared disposition table: red key → (row id, inference kind, disposition).
  The disposition is one of: supported with a stated limit, experimental, withheld.
- Count `positive`-role cells only.
- Get Eric's decision on the table with a decision card.
- Add a test that every red positive-role cell of every row's evidence study has exactly one
  entry, and that the `X20-bootstrap` kinds are withheld.
- Print each limit in the row's note on the support page.

### M1. major: the classification of withholding and below-floor configurations is unspecified

Evidence:
- The gate fires when the "Wald row" is experimental (plan 3.3 step 3). A configuration whose
  status withholds by design has no Wald row.
- The probe has 119 such point cells: C-TMLE greedy 40, C-TMLE OAT 66, DR-TMLE with estimated
  weights 13 (command 3). Six C-TMLE rows cover a small subset of them.
- Clustered fits below the floor take `few_cluster_plugin`, and no study covers them.
- The plan does not say whether these now refuse without the opt-in, which changes today's
  point-estimate output. It also does not say whether they read `point_only`, which labels an
  unstudied point estimate as backed by evidence.

Remediation: state the rule, and get Eric's decision on it. One option: a `point_only` row exists
only for a studied configuration, and an unstudied withholding configuration is `experimental`
under the opt-in. Add a witness for each of the two branches.

### M2. major: the blast radius of Q1 "opt-in required" is not measured or planned

Evidence:
- `tests/unit` holds 974 `.fit(` calls in 176 files (command 4). `docs/` holds 10 notebooks.
- `TMLE()` defaults to stacked cross-fitting with `simultaneous=True` (`tmle.py:815-843`). A
  default fit of a regime, a policy, an incremental intervention or an MSM is therefore uncovered
  (inventory U6). Inventory section 4 lists 23 uncovered groups.
- The plan adds no rule for tests or examples.
- A session-wide `experimental=True` fixture would make the gate invisible to the fast suite, so
  the gate would pass for the wrong reason.

Remediation:
1. Before the gate raises, ship a classify-only switch that logs and does not raise. Run the fast
   suite and the notebooks with it, and record the count in `RM42-progress.md`.
2. Pass `experimental=True` only in a test that tests an uncovered configuration's mechanics.
   Forbid a global default.
3. Move documentation examples onto covered configurations. `AGENT-BRIEF.md` says that examples
   show working workflows, not refusals or experimental opt-ins.
4. Give Eric the count with the Q1 card.

### M3. major: property modules and measurement studies can meet the gate, and the plan cannot detect it

Evidence:
- Property modules build their own fits. Examples: the known-mechanism bootstrap
  (`known_mechanism_properties.py:165-175`) and the 25 refitted shapes of
  `default-simultaneous-bands`, three of whose bands are red.
- A study that measures a red or withheld kind would lose that kind on regeneration. Examples: the
  categorical LTMLE band of `#67`, and the cross-fitted bootstrap of `#68`.
- `CapabilityError` stops a study (`validation/_failures.py:31-42`, `FATAL`).
- The plan's test reads only the runner configuration.

Remediation:
- Cover the property cells in the B3 test.
- Give runners a measurement path that computes a withheld quantity, as the C-TMLE studies read
  `plugin_std_error`.
- Queue one local classify-only smoke per registered study: 2 replicates, nothing committed.

### M4. major: retarget and refit paths are not classified

Evidence:
- The hooks take `data` only (`tmle.py:732`).
- Several paths retarget new estimands on a fit that requested others:
  `sensitivity/_derived.py:35-38` retargets `("rr",)` on a fit that may have asked only for the
  ATE, and `positivity.py:1647` and `tmle.py:4752` retarget too.
- Refute, bootstrap and variable-importance refits run on changed data. A subset can cross a
  cluster threshold.
- The plan does not say whether these classify again, inherit, or refuse. The result is a label
  missing on an uncovered target, or an assessment item that silently turns `UNAVAILABLE`.

Remediation:
- Define the rule. A retarget classifies the retargeted estimand set and keeps the parent's
  opt-in. A refit inherits the parent's classification, and a refit whose classification differs
  refuses with `INFERENCE_GAP`.
- Add a witness: `_derived` RR on a clustered stacked P1 fit (row T09 covers P1 only).

### M5. major: moving exception classes breaks the predicates that catch them

Evidence:
- `simulated_confounding_refusal` catches `CapabilityError` and returns it as the refusal. It
  catches `(TypeError, ValueError)` and returns `None`, which reads "available"
  (`sensitivity/_simulated_confounding_request.py:984-987`).
- The plan moves `:663-797` to `DataError`. Those raises sit in
  `_validate_binary_parameter_state` (`:563`), which `_validated_parameter` calls (`:1108`). A
  declared refusal therefore becomes "available" while the call raises.
- The other predicates catch `CapabilityError` only:
  - `validation/refute.py:1168` reaches `_validate_generated_eligibility`, which holds `:1538`;
  - `validation/refute.py:1209` reaches `_validate_measurement_error_eligibility`
    (`:1727-1763`, and through `:1768` the checks at `:1693-1724`);
  - `assessment.py:1970` is `run_all`.
- `_simulated_confounding_common.py:105-108` and `_simulated_confounding_fixed.py:360-361` wrap a
  `DataError` back into a `CapabilityError`, which undoes the plan's change.
- `_simulated_confounding_fixed.py:119, 146` catch `ValueError`, so they would rewrap an inner
  `CapabilityError` and drop its code.

Remediation:
- Decouple the reason code from the class. A refusal that a predicate catches can keep its class
  and carry `INVALID_DECLARATION`. Move a class only where every `except` on its call path is
  updated, and list those clauses in the plan.
- Make a wrapper carry the inner `reason`.
- Add a test that each capability row's predicate and its call give the same class and code.

### M6. major: the class moves change which failures a study records

Evidence:
- `validation/_failures.py` treats `CapabilityError` as `FATAL` (it stops the study) and
  `DataError` as `RECORDED` (it records a failed replicate).
- `targeting.py:342` raises when grid doses fall outside the *estimated* treatment support. That
  check depends on each draw, and `DataError` is the right class. Moving it to `CapabilityError`
  would stop a dose-MSM study on one bad draw.
- The moves in the other direction turn a refusal that can be systematic into a recorded failure:
  - `longitudinal/estimator.py:254, 260`, an estimate out of range for the log or logit scale;
  - `longitudinal/msm.py:1175, 1180`, a non-converged logit projection, which the L9 logit cells
    of `#46` reach;
  - `tmle.py:3031`, fewer than 2 clusters in a validation fold.

Remediation: keep `targeting.py:342` as `DataError`. For each class move, state its effect on
`_failures.py` and check the committed `failure-accounting.csv` of each study that reaches the
site. Decoupling as in M5 avoids most moves.

### M7. major: `_EValueRefusal` breaks under the required reason, and the AST check cannot see it

Evidence:
- `class _EValueRefusal(CapabilityError)` (`sensitivity/evalue.py:263-278`, 20 raise sites,
  command 4) takes `__init__(self, status, reason)`. Its `reason` is the message text, and it
  calls `super().__init__(reason)` with no code.
- Under plan 3.1 step 2, each of these raises becomes a `TypeError`, which `run_all` does not
  catch.
- The planned AST test checks `CapabilityError(` calls, so `raise _EValueRefusal(...)` escapes it.
- The class does not unpickle today either: its `args` hold one value, and its `__init__` takes
  two.

Remediation:
- Rename the parameter and pass the code.
- Run the AST test over every constructor of a `CleverlyError` subclass.
- Make `__reduce__` rebuild subclasses through keyword state, and add a pickle test for
  `_EValueRefusal`.

### M8. major: several reason-code assignments are wrong

Evidence:
- **Repeats helper.** "Set it once in the helper" files every `refuse_after_repeats` under
  `INFERENCE_GAP`. Two of them are API redirections: `contrast()` and `ratio()`
  (`base.py:996-1001, 1085-1090`) carry the alternative "Request the contrast as an estimand
  before fitting". The omitted-variable sensitivity after repeats (`omitted_variable.py:479`) is a
  different case again.
- **Replay refusals.** `_refuse_replay` as `IMPLEMENTATION_GAP` misfiles the codes in
  `scope-and-refusals.md:268-300`. An unseeded random state, a non-integer state and an
  unclonable learner are invalid declarations with a working fix. Under Q4 they would also need a
  roadmap id that does not exist.
- **Wrong by construction.** The rows of `scope-and-refusals.md:335-404` split across four codes,
  and the plan gives no mapping:
  - different estimand: `g_bounds` on an incremental fit, C-TMLE on an incremental fit, a fitted
    `cap`;
  - inference gap: an estimated density, a learned rule, an estimated MSM design;
  - invalid declaration: frequency weights, off-grid censoring, splitting a cluster across folds;
  - API redirection: a `Stochastic` odds tilt (use `incremental=`), `kind="or"` (use `kind="rr"`).
- **Pages missing from the plan.** Three method pages have a `kind` column that names the old
  sections: `msm-projections.md#variations`, `longitudinal-tmle.md#variations` and
  `validation-methods.md`. The plan does not list them.

Remediation:
- Put a per-site code table in the plan, not only in the progress file.
- Pass the code into each helper.
- Map the wrong-by-construction rows one by one, and keep the "wrong number if done anyway"
  warning as row text.
- Update the three pages and `tests/unit/test_refusals.py`.

### M9. major: the per-kind experimental label has no carrier

Evidence:
- Plan 3.3 step 2 supplies an unlicensed bootstrap or band "with the label" on a fit that opted
  in. Plan 3.2 step 6 says the opt-in on a supported Wald row "changes nothing", so the estimate
  keeps `influence_curve`.
- `BootstrapSummary` carries only `inferential: bool`. `bootstrap_column` and `bootstrap_line`
  (`influence.py:214-310`) choose names from the status and that flag, so no label can print.

Remediation:
- Give the bootstrap summary and the band a support label (licensed, or experimental with its row
  id). Print the label in `to_dict`, `bootstrap_line` and the band header.
- Add a witness: a supported Wald fit that opts in with an unlicensed bootstrap.

### M10. major: the comparator-backed wording claims numerical parity that no agreement block measures

Evidence:
- Plan 3.5 step 1 says the rows "support the numerical-parity and paired-sampling claims".
- An agreement block reports a paired difference against a margin, an RMSE-ratio bound, a
  coverage difference and a calibration resolution (`document.py:44-56, 183-200`). That is
  statistical equivalence on paired draws, not per-draw parity.
- Several comparisons use a different construction. `RM18-comparator-density` records that
  `shift-policies` uses a different density representation. Other studies declare nuisance
  differences.

Remediation:
- Make the label name what the block measures: "paired comparison with `<reference>` on the same
  samples: estimate equivalence within the declared margin, RMSE ratio, and coverage difference".
- Add a declared comparison kind to `StudyRecord`: matching implementation, different estimator,
  or related target, from the roadmap's Comparisons table. Print it in the label, and test that
  every study with a reference declares one.

### M11. major: the conflicts with in-flight rows are under-specified

Evidence: the plan says only that "the coordinator should tell those threads". A merge after RM42
breaks the following, from the tracker rows:
1. Every new `CapabilityError(` that lacks `reason=` raises a `TypeError`. X14, X16, X19, X21,
   X30, X31 and X33 all add refusals.
2. The both-direction support-row test fails for every newly registered study: X14 H, C and X;
   X16 `canonical-ctmle-sequences`; X19 S1, running now at `201a0d42`, and S2; X30
   `ctmle-derivative`; X32.
3. New engines (X21 adaptive IPTW, X30 C-TMLE0) and new options (X33, X31) need key values and
   rows (B2).
4. New study pages need the label regenerated.
5. A declared runner that meets the gate must change after its declaration.

Remediation:
- Declare the merge order. Either RM42 merges after the queued declared runs land, or it ships in
  stages: (b) codes first, then (c) the gate.
- Add a five-item merge checklist to `TRACKER.md` for each in-flight thread.
- Consider splitting RM42 into RM42a (parts b, d and e) and RM42b (parts a and c).

### Minor

**m1. Pages missing from the docs table.**
- `README.md:126` holds the roadmap bullet "Add an experimental status and a reason code on each
  refusal".
- `docs/user-guide/results-assessment.md:77-81` and `inference.md:97-99` say that
  `supplies_inference` is true for `influence_curve` only.
- `docs/user-guide/capabilities.md:24` describes the error types.
- `docs/api/exceptions.md` needs the new exports.
- `architecture-invariants.md:133-160` states the status precedence through `NON_INFERENTIAL`.

**m2. Q4 fallback.** `IMPLEMENTATION_GAP` requires `roadmap=`, so a real gap that has no roadmap
item cannot be constructed. Get Eric's decision on each such gap before merge. Listing it in the
progress file is not enough.

**m3. Q5 needs a scan.** "A built-in error always means an invalid declaration" needs a test-backed
scan of the `ValueError` and `TypeError` texts, for example an AST scan with a reviewed allowlist.
Two sites to classify: `crossfit.py:1515` raises "splitting a cluster across folds is refused" as
a `ValueError`, and `targets/__init__.py:265`.

**m4. Target justification.** The roadmap's experimental status requires that "the target is
justified". The classifier synthesizes `experimental` for any unmatched fit. Require an exact-law
or theory row in `evidence.md` for each engine and target family, and refuse the fit otherwise.

**m5. Studies outside the key.** `omitted-variable-bound-se` (a bound's standard error) and
`calibration-slope-warning` (a warning rule) do not fit the configuration key. Give "every study
named by a row" an explicit exemption list or extra row kinds.

**m6. Known mechanisms on longitudinal fits.** This qualifier is per factor, not a boolean: the
`#62` cell estimates the censoring factor and declares the treatment factor.

**m7. Developer invariants and `_derived.py:47`.**
- The plan moves the developer invariants at `study.py:2180` and `:2188` to `RuntimeError`. They
  are reached from `_point_identification` (`study.py:2354`). The provenance matcher at
  `study.py:2611` catches `CapabilityError` but not `RuntimeError`, so decide deliberately.
- `_derived.py:47` is an internal invariant, not corrupted saved metadata. `RuntimeError` fits it
  better than `DataError`.

**m8. Stale text at `validate.py:117`.** The message says "Multi-valued treatments", but only the
intermediate reaches this site, through `encode_binary` (`causal_data.py:548`). Rewrite the text
when the site moves to `CapabilityError`.

**m9. Mixed-family fits.** Per-fit classification labels the covered estimands of a mixed-family
fit `experimental`. State this rule on the support page.

**m10. Citation and count drift.**
- `CVTargeting.summary` is at `base.py:484`.
- The `"repeated"` raise is at `crossfit.py:1507`.
- The inventory cites `LICENSED_BOOTSTRAP_DESIGNS` at `:423`; it is at `:425`.
- `probe/cover.py` credits the in-sample binary-outcome MSM to `point-msm`, which studies a bounded
  continuous outcome with the identity link. The 15% and 11% coverage figures are therefore
  approximate.

**m11. Q1 "intervals only" alternative.** An `unstudied_plugin` record has no roadmap anchor, so
`test_the_reason_names_its_roadmap_item_and_the_anchor_exists` fails. That alternative also
releases the point estimate of an algorithm extension, such as the fold-targeted stitched report
(U5), without an opt-in.

## Answers to the open questions

| question | answer |
| --- | --- |
| Q1 | The recommended answer, opt-in required, matches the roadmap's "explicit opt-in". The plan describes "label only" correctly. "Intervals only" is sound only if the classifier separates an algorithm extension (the point estimate needs the opt-in) from an inference extension (only the interval is withheld), and if the anchor test changes (m11). Under every answer, measure M2 first and give Eric the count |
| Q2 | Sound in principle. The withholding status must win at the estimate. The `support` value is the part (c) row, not an inference status, so it does not breach "not a second status field". To meet "each estimate carries the label", have the fit stamp a support label string on each `ParameterEstimate` (a label, not a status). `to_dict`, `repr` and a saved estimate then carry it, and not only the frame |
| Q3 | Replace it with the declared disposition table of B4 |
| Q4 | Yes, require the roadmap id, with the fix in m2. Most of the replay codes are not implementation gaps (M8) |
| Q5 | Yes, with the scan in m3 |
| Q6 | No, as written. Add the estimator-option component of B2. Learners can stay off the key, with the limit stated on the support page |

Check 8 (scope): beyond M11, part (c) now holds the RM18 dispositions (B4). It should be split as
M11 proposes. No other roadmap acceptance item is missing. The plan covers the per-code pre-fit
test, the label round trip with an interval withheld, and the row-against-status test.

## Commands

1. Count the raise sites, run from `cleverly-tmle/src`:

   ```sh
   for p in "raise CapabilityError" "raise DataError" "raise MethodConfigurationError" \
       "raise LongitudinalError" "raise NotFittedError" "raise ValueError" "raise TypeError"
   do grep -rn --include=*.py "$p\b" . | wc -l; done
   ```

   Output, in that order: 228, 434, 13, 5, 1, 451, 34.

2. Count the comparators and property cells:

   ```sh
   .venv/bin/python -c "from tests.studies.evidence.registry import registered; s=registered(); ..."
   ```

   Output: 68 studies, 55 with a reference, 13 with none, 1 without property cells
   (`learned-rule-cvtmle-boundary`).

3. Recount the probe coverage:

   ```sh
   .venv/bin/python -I _rm42/probe/cover.py
   ```

   Output, saved to `_rm42/review/cover.log`:
   - point IC cells: TMLE 408, DRTMLE 78; covered: TMLE 60, DRTMLE 13;
   - point plug-in cells: DRTMLE 13, CTMLE-greedy 40, CTMLE-oat 66;
   - longitudinal IC cells: LTMLE 122, SDR 122, IPSI 160; covered: LTMLE 29, SDR 16.

4. Count the test fits, notebooks and `_EValueRefusal` raises:

   ```sh
   grep -rn --include=*.py -c "\.fit(" tests/unit | awk -F: '{s+=$2; if($2>0)f++} END{print s, f}'
   find docs -name "*.ipynb" | wc -l
   grep -c "raise _EValueRefusal" src/cleverly/sensitivity/evalue.py
   ```

   Output: 974 calls in 176 files; 10 notebooks; 20 raises.
