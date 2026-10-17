# X26 plan review, rev 3 delta (section 8)

Reviewer: plan reviewer, 2026-10-15. Inputs: `X26-plan.md` section 8 (sections 1 to 7 only
where main contradicts them), `X26-plan-review.md`, `AGENT-BRIEF.md`, cleverly-tmle `CLAUDE.md`.
Code read at main `74781afd` (`git show 74781afd:<path>`). Note: commit `4dda1d98` ("Stack the
logistic mechanism score...") landed on `claude/project-thread-c3ei6p` at 21:42 UTC, while this
review ran. That is before step 1 of 8.7. This review does not cover that commit, except where
noted.

Verdict: **approve with required changes.** No blocker. The known-mechanism curve in 8.1 is
correct for every estimand, ATT and ATC included, and the predicate is complete once the
fit-wide rules have run. The linear-remainder check finds no exposed interval. Three MAJOR items
need a plan edit before the study declaration commit:

- R1: 8.3 misdescribes the RM39b2 study contract.
- R2: the roadmap and docs edit list misses nine X26 citations.
- R3: 8.5 leaves a silent wrong-design path open.

---

## Findings

### R1. 8.3 does not match the RM39b2 contract that the template study uses (MAJOR)

Evidence.

- `tests/studies/omitted_variable_bound_properties.py` declares `FAILURE_BOUND = 0.01` (line
  126) and `PROPERTY_WITNESS = property_verdicts.SAMPLE_WITNESS` (line 129). It declares **no**
  `PROPERTY_RULES`. Its verdicts come from the shared rule:
  - `apply_shared_verdicts(rows, STUDY, rate_labels=())`;
  - `calibration_verdicts(summary, margins=STUDY.margins, efficiency_band=None)`;
  - `finish(summary, rates)` (lines 155-159).
- `PROPERTY_RULES` is only for a module that adds a conjunct or computes a family itself
  (`tests/studies/evidence/property_failures.py:565-571`, `rule_for` at 620-649). The shared
  `calibration_rule(efficiency_band=None)` is in `FAMILY_RULES`
  (`property_verdicts.py:2989-2999`).
- Nobody writes `clause-bindings.csv` by hand. `python -m tests.canonical.property_differential
  --bindings DIR --subjects SLUG`, then `--write DIR`, generates it (`property_differential.py`
  docstring, lines 26-45). A study becomes a subject only when its
  `property-replicates.csv.gz` is committed (`SUBJECTS`, lines 110-117).
  `tests/unit/test_method_evidence.py:3271-3283` checks that the differential lists exactly
  the committed studies plus `SYNTHETIC_MODULES`.
- The `property-differential` CI job runs on every PR that touches `src/` or `tests/studies/`.
  It takes about 30 minutes.
- "Every `passed` column is read by the property module" is not a contract term on main. I
  found no check with that meaning.

Required change. Rewrite 8.3 with these names.

| piece | on main |
| --- | --- |
| primary | `draw_and_fit(*, replicates, n, n_jobs) -> replication.PhaseResult`. It calls `replication.fit_primary(keys, _replicate, draw=_draw, rows_at=None, n_jobs=, implementation=STUDY.implementation, seed_of=lambda key: replicate_seed(STUDY, key[0], key[1]))`, then `replication.result(outcomes, frame.loc[:, list(REPLICATE_COLUMNS)])` (`omitted_variable_bound.py:292-304`) |
| draws | `draw_from_seed(scenario, n, seed)` and `draw_scenario` through `seeds.draw_replicate` |
| property rows | `fit_properties(keys, splat_drawn(_replicate), draw=splat_draw(_draw), cells_of=, cell_of=, replicate_of=, n_jobs=)`. Seed with `stream_seed(STUDY, "property_sample", "interval_calibration", scenario, replicate)`. Use a key `(scenario, replicate)`. `cells_of` returns that scenario's cells only. `cell_of` returns `interval_calibration/<scenario>` |
| verdicts | the shared calibration rule, as in the template. Declare no `PROPERTY_RULES` unless the module computes a verdict itself |
| failure accounting | `FAILURE_BOUND = 0.01`, `PROPERTY_WITNESS = property_verdicts.SAMPLE_WITNESS`, and `StudyRecord(failure_bound={implementation: 0.01})` |
| cell names | `<scenario>_<estimand>_<row>__correctly_specified` and `__inflated_se_control` (`SE_CONTROL_SIDES`, `property_verdicts.py:998-1001`) |
| provenance | `StudyRecord.modules` lists every `tests/` module that the runner imports, transitively (`tests/unit/test_study_provenance.py:261`). If the rebuild imports `tests/discrete_law_logistic.py`, list that module too |
| bindings | after the run commits the property rows, run `--bindings` for `omitted-variable-bound-plugin-se`, then `--write`. Commit the rows of `clause-bindings.csv` (or `clause-binding-reasons.csv`) with the artifacts. Allow for the 30-minute CI job |

### R2. The roadmap and docs edit list (steps 10 and 11) is stale (MAJOR)

Evidence. Row "1.18" no longer exists. X26 is the `BP` milestone row at `docs/roadmap.md:133`.
X26 is cited or linked at these places on main:

- `docs/roadmap.md`: line 133 (the BP row), line 245 (F26 investigation row), line 1328 (X52
  "as in X26"), line 1378 (X55 (a) "as in X26"), line 1876 (F26 kept claim), and lines
  1882-1884 (F26 text);
- `docs/technical-reference/hard-stop-review.md:70` (F26 (b) owning row) and line 174 (X26
  conditions row);
- `docs/technical-reference/natural-extension-verdicts.md:39`, row (h). It says "unpenalized"
  only;
- `docs/technical-reference/validation-methods.md:919`;
- `src/cleverly/sensitivity/omitted_variable.py:252`, and
  `tests/unit/test_documentation_links.py:365` (`assert cited == ["F26", "X26"]`).

`nox -s docs` runs with `-W`, so a link to the deleted `#x26-...` anchor fails the build.
`test_every_roadmap_item_cited_in_source_exists` fails on a source citation of a removed item.

Required change. Replace step 11 with the full list:

1. Delete the BP row and the X26 section.
2. In X52 and X55 (a), point "as in X26" at the validation-methods anchor of the learner rule.
3. In F26 (lines 245, 1876, 1882-1884), name the admitted set: a declared known mechanism, and
   LogisticRegression with no penalty or a fixed L2 penalty, bare or after StandardScaler.
4. In `hard-stop-review.md`, mark row (b) shipped, link the validation-methods anchor, and
   move or delete the X26 conditions row.
5. In row (h), add the known mechanism and the D1/D2 scope.

Add each file to the step 10 docs list.

### R3. 8.5: guard the treatment design now; do not rely on the X22 thread (MAJOR)

Evidence. `NuisanceEstimates.treatment_covariates` already exists on main (`_nuisance.py:519`).
`fit_nuisances` sets it to the retained covariates (line 1597). These are
`data.covariate_names` unless `screen_treatment=True`, and the learner rule refuses that
setting first. The stack builds its design from `result.data.covariates`. If X22 merges after
X26, a fit whose treatment model reads a restricted set gives a wrong $H_k$ and a wrong
$\psi^\gamma$ silently. The repair then depends on another thread remembering one sentence.
CLAUDE.md says: "Refuse ... explicitly ... Do not silently return a convenient approximation."

Required change. Add check 0 now, a fit-level check that runs before check 1. When
`nuisance.treatment_covariates != data.covariate_names`, refuse with the clause key
`treatment_design`. The clause says that the treatment model read a covariate set different
from the design the stack rebuilds. Use INFERENCE_GAP with no roadmap (see R6). Add one test
with a hand-built `NuisanceEstimates`. X22 then lifts the refusal by pointing the design at
`treatment_covariates`. The 8.5 text that names the summary wording stays as written.

### R4. 8.1 curve and predicate: correct; four precision gaps (MINOR)

Evidence for correctness.

- Mean and ATE. Under a known mechanism, $\hat\alpha = \alpha(g_0)$ has no estimated input, so
  $\hat\nu^2-\nu^2=(P_n-P)[w\alpha_0^2]$ exactly, and $\psi^\gamma=0$.
- ATT and ATC. The representer is $(1\{A=a\}-1\{A=r\}g_{0a}/g_{0r})/p_a$, with $p_a$ the
  observed weighted share (`data.arm_fractions`, `omitted_variable.py:795-799`, not $g$). So
  $\hat\nu^2=F_n/p_n^2$, and the delta method gives
  $w(\alpha^2-\nu^2)-2\nu^2w(1\{A=c\}-p)/p$. That is the shipped
  `_conditioning_share_influence`. The ATC is the same with the roles of $a$ and $r$ swapped.
- Predicate. No other estimated mechanism reaches $\alpha$ after `_FIT_WIDE_BOUND_RULES`
  (`omitted_variable.py:548-558`). Those rules refuse a response mechanism, a missing
  treatment, an intermediate, non-arm axes, DR-TMLE, C-TMLE and repeats. A known mechanism with
  a missing treatment is refused at the fit (`known_mechanism.py:107-110`). Estimated weights
  are refused by `refuse_inference`, which runs first. The fit refuses moved known values for
  each resolved group (`tmle.py:1791-1832`, with resolved bounds in `config.g_bounds*`), so
  `known_truncated` is unreachable through the public API, as the plan says.

Required change.

- (a) State the order: the fit-wide rules, then `treatment_mechanism == "known"`, then the
  learner rule. A known fit has no `treatment_fits`. Without the order it would refuse as
  `other_learner`. Extend the 2.2 sentence "`treatment_fits` is `None` on ..." to cover a
  known mechanism.
- (b) Write the W9 functional so that no factor is divided by $p$ twice:
  $P\mapsto E_P[w\,a_0^2]/p_c(P)^2$ with $a_0=1\{A=a\}-1\{A=r\}g_{0a}/g_{0r}$ for ATT (ATC
  symmetric), and $E_P[w\,\alpha_0^2]$ for `ey`/`ate`.
- (c) Add a weighted W9 variant (the W1w tilt).
- (d) Extend M6 (drop the share term) to W9 `att`/`atc`. Define M12 concretely: a test-side
  `LogisticRegression` capture is injected on the known fit, and the known branch is skipped.
  `summary()` names "the declared known mechanism" on this branch, not the stacked logistic.
  `known_truncated` mirrors `moved_known_values_refusal` (INVALID_DECLARATION, no roadmap).

### R5. `binary_known`: sensible; positives-only is adequate with one design assertion (MINOR)

Evidence.

- `make_linear_ate` returns no propensity (`datasets/synthetic.py:535-601`). The law's $g_0$ is
  `linear_dgp().propensity(W)` = `expit(0.3 W1 - 0.2 W2 + 0.1 W3)` (lines 516-520). Its index
  SD is 0.374, so the minimum $g$ over 1,000 rows is about 0.23. The X15 moved-value refusal
  needs $g<0.025$ (index below -3.66, about 9.8 SD), which no replicate reaches.
- The truths equal the `binary` truths. The known curve omits $\psi^\gamma$. By the 3.4 table,
  a wrong addition of the logistic $\psi^\gamma$ (M12) moves the ATT/ATC bound SE ratio to
  about 1/1.172 = 0.85 at strength (0.5, 0.5). That is far below 0.93, so the 18 ATT/ATC
  positives detect M12 on their own.
- The ATE positives repeat the `binary` variance (3.4 reflection). They add a check of the
  known branch only.

Required change.

- Name the $g_0$ source in the module: `cleverly.datasets.synthetic.linear_dgp().propensity`.
  Pass it as `treatment_probabilities=` in `.fit(...)`, as in
  `canonical_known_mechanism.py:303-310`.
- Design test (g): the predicted ATT/ATC SE ratio with the logistic $\psi^\gamma$ added is
  below 0.93, with power of 0.9 or more. This records that the positives have teeth.
- Optional: 6 `__shrunken_se_control` cells (`SE_CONTROL_SIDES` supports them) built from a
  study-side logistic $\psi^\gamma$. They cost no extra fits.

### R6. 8.2 reason codes: consistent with RM42a; three corrections (MINOR)

Evidence.

- RM42a allows `roadmap=` only beside a gap code (`tests/unit/test_refusal_codes.py:193`,
  528-560). It requires a roadmap only for IMPLEMENTATION_GAP (lines 242-267, 565-579).
- `Refusal.message()` appends the alternative after the condition. It adds "F26 in
  docs/roadmap.md tracks this." unless the condition already names F26 (`_refusal.py:104-118`).
- `_limit_refusal` builds the error at raise time from the stored reason
  (`omitted_variable.py:1156-1183`).

Required change.

- (a) F26's kept claim is "a learned mechanism other than the declared model" (roadmap line
  1876). It does not cover a declared LR that failed a numerical check. Apply the mapping below.
  The 2.6 stem's sentence "docs/roadmap.md F26 tracks this stop" then appears with the learner
  keys only.

  | keys | reason | roadmap |
  | --- | --- | --- |
  | learner keys 1 to 7 | INFERENCE_GAP | `"F26"` |
  | fold keys 8 to 12, `treatment_design` | INFERENCE_GAP | `None` |
  | `known_truncated` | INVALID_DECLARATION | `None` |

- (b) Several 2.6 clauses already hold their remedy: `cv_penalty`, `pipeline`, `l1_penalty`,
  `liblinear`, `class_weight`, `score_not_zero` and `penalty_bias`. 8.2 then adds an
  `alternative`, so the message says the remedy twice. Move each remedy sentence into
  `alternative`. Keep the doubly robust alternative for the keys that have no remedy of their
  own.
- (c) "`SensitivityBounds` stores `limit_refusal: str | None`" cannot give `_limit_refusal`
  the alternative and the roadmap of each key. Store a frozen record (key, text, alternative,
  roadmap), and let `to_dict()` emit the text. Commit `4dda1d98` already stores a
  `MechanismRefusal(key, text, alternative)` record. It needs a `roadmap` field.
- (d) Rewrite `test_documentation_links.py:357-366` to read the stem with a learner clause.

### R7. 8.3 (f): name the function, and expect it to bind (MINOR)

Evidence.

- The precedent is `tests/unit/test_sequential_baselines_design.py:719-783`. It uses
  `tests.studies.canonical_full_refit_bootstrap.calibration_pass_probability`. It asserts that
  R is the smallest multiple of 400 that reaches 0.95, and that R - 400 does not.
- Its "arm-pooled predictive" rule needs pilot ratios. Under "perfect calibration" there are
  none, so the plan's phrase mixes two rules.
- Arithmetic: at the (d) ceiling (99 % half-width 0.035), a cell passes the SE-ratio band only
  when $|\hat r-1|\le0.035$, which is about 2.58 SD. The per-cell pass chance is then 0.99, and
  45 cells give far less than 0.95. A ceiling of about 0.031 is needed, which is about 1.3 R. So
  (f) can bind.

Required change.

- Gate (f) at a true ratio of 1 and coverage of 0.95, with each cell's SE noise from (d), by
  `calibration_pass_probability`. Report it at ratios of 0.98 and 1.02 without a gate.
- Say whether R also has to be minimal, as in the precedent, or only sufficient.
- Recompute the budget line (5.5 CPU-h at R = 10,000) for the R that (f) selects. Do it before
  the declaration commit.

### R8. 8.6: the scikit-learn floor is 1.8, not 1.3 (MINOR)

Evidence.

- `pyproject.toml:34` reads `scikit-learn>=1.8` (commit `644bb0a6`).
- In 1.9.1, `LogisticRegression` has no `multi_class` parameter, and `l1_ratio` defaults to
  `0.0`.
- `penalty="none"` raises `InvalidParameterError`. `penalty=None` and `penalty="l2"` warn that
  `penalty` is removed in 1.10.

Required change.

- Drop check 7 (`one_vs_rest`) and the old-shape `MechanismFit` tests for `penalty="none"` and
  `multi_class="ovr"`. They target versions below the floor.
- Read `penalty` with `getattr`, so that the capture survives 1.10 (CI installs the latest
  release).
- Keep the 2.1 resolution rows for `C == inf`, `penalty=None`, `"l2"`, and `"deprecated"` with
  `l1_ratio` 0.

### R9. Rev-2 details that main has moved (MINOR)

| rev-2 statement | main | change |
| --- | --- | --- |
| `retilted` replaces the mechanism, so it clears `treatment_fits` (2.2, step 3) | `retilted` replaces `incremental` only and keeps `propensity` (`_nuisance.py:593-604`) | keep the field (dataclass `replace` does that); drop the "clears" test. The bound refuses incremental fits through `parameter_axis` anyway |
| the capture is a callable; "do not use a closure" | `cross_fit_companion` has `models=` for the single fold only (lines 862, 891-892). `run_fold` is a closure that joblib cloudpickles (`utils/parallel.py:46`) | add a per-fold record path beside `models=`. Only the describe function must be module-level |
| DR zero-bias `nu2_estimator` key at lines 1174-1177 and 1873-1879 | lines 1252-1256 and 1975-1980 | update the references |
| `_robustness_item` reads `limit_refusal` first | `assessment.py:3338` imports `limit_refusal_reason` | remove the import with the function |
| one plug-in `benchmark()` test | `benchmark_refusal` refuses every known-mechanism fit (`omitted_variable.py:1766-1778`) | use an estimated LR fit for the test |

### R10. Process (MINOR)

Commit `4dda1d98` implements 2.2 to 2.4 and the known branch before this review, against step 1
of 8.7. Its design already agrees with R6 (c) in part. Before the next implementation step, the
implementer applies R3, R6 and R8 to that commit. The implementer records the
linear-remainder result below in the progress file, as the 2026-10-08 orchestrator note
requires.

---

## Linear-remainder check (AGENT-BRIEF, 2026-10-08)

Result: **not exposed.** Each X26 interval has the following remainder.

| interval | remainder of $\hat\nu^2$ | estimated index or reduced regression |
| --- | --- | --- |
| known mechanism, `ey`/`ate` | zero: $\hat\nu^2-\nu^2=(P_n-P)[w\alpha_0^2]$ | none |
| known mechanism, `att`/`atc` | $O_p(n^{-1})$, quadratic in $p_n-p$ from $F/p^2$ | none |
| logistic stack | $O(\lVert\hat\gamma-\gamma^*\rVert^2)$. The linear term $D(\hat\gamma-\gamma^*)$ is in $\psi^\gamma$ | none: $\gamma$ is a finite-dimensional M-estimator, and nothing is regressed on $\hat g$ |

The $\sigma^2$ and the estimate's curve are the shipped paths, which X26 does not change. A
misspecified logistic model covers $\nu^2(\gamma^*)$, as inherited condition (1) states. That
is a target condition, not a linear remainder. The brief's rule for a non-H1 study cell does not
apply, because no index is estimated.

## Questions answered

1. The 8.1 curve is correct for every estimand, ATT and ATC with known $g_a/g_r$ included. The
   predicate is complete after the fit-wide rules (R4). `binary_known` is sensible, and
   positives-only is adequate with design assertion (g) (R5).
2. The 8.2 codes are legal under RM42a. Use F26 for the learner keys only, move the remedies
   into `alternative`, and store a record rather than a string (R6).
3. 8.3 needs the R1 table. The template module has no `PROPERTY_RULES`, and the clause
   bindings are generated by `property_differential`.
4. Nothing on main breaks the rev-2 design. The R9 details have moved. The sklearn floor is
   1.8 (R8). `treatment_covariates` already exists (R3).
5. The linear-remainder check finds no exposed interval (section above).
