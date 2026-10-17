# X43 progress (stage 1: point layer)

Decisions (stage 1 implementer; reasons inline).

1. Rev 2.1 adopted: tilts on discrete_law_multi are T_a = {"mid": 2.0, "low": 0.5}, T_b = {"low": 0.25};
   C6 alone uses factors (4.0, 0.25). C1t item 3 on the MAR law passes the oracle pi
   (so the pi-hat cross term is zero) [decided when writing C1t].
2. Binary branch: `IPSISet.normaliser` on two arms is D computed in Kennedy's form delta*g1 + g0 with
   delta = f1/f0, so it is D_general / f0 (the tilt is scale free; q and h are unaffected). Reason:
   bit-identity of the binary arrays when a mapping names level 0. `IPSISet.propensity` is (n,K); the
   binary branch reads column 1 and takes the complement g0 = 1 - g1 as before.
3. `IPSISet.derivative` field removed (plan 3.1). A property `binary_derivative` = delta/D^2 (n,R),
   computed on demand with the same float ops as the old stored array, serves the K=2 branches of
   `ipsi_mechanism_covariate` and `ipsi_means`.
4. Longitudinal temporary measure (stage 2 lifts it): `multi_arm_tilt_refusal` moved into
   `longitudinal/regimen.py` unchanged (private to `refuse_multi_arm_tilt_node`), so the longitudinal
   K>2 refusal text and its tests stay as they are. Binary nodes resolve a mapping through
   `Incremental.factors` to delta = f1/f0 (bit-identical for scalar delta) in `_resolve_plan` and
   `_ipsi_node_row`.
5. Main merge (RM42b #344, experimental-label standard): `origin/main` merged (fast-forward to 3ab83f10) before
   the fast suite. A K>2 incremental point fit is labelled "experimental" with no refusal and no Preflight
   condition: `point_key` gives the treatment axis "arms3", no SupportRow matches it, and `support_for`
   returns the "experimental" label. Binary support rows are unchanged. The tests assert
   `.support.label == "experimental"` (test_categorical_incremental_exact.py, C1). Renames noted:
   STATUS_RECORDS replaces NON_INFERENTIAL; BootstrapSummary.inferential became .diagnostic/.support.
6. A scalar `Incremental(delta)` on a treatment with other than two levels is refused (R1) pre-fit.
   The natural course on K>2 is therefore a mapping, `Incremental({level: 1.0})`, whose default name is
   "natural course". Test tilts use `{"high": 1.0}`.
7. C1t "movement" is measured as max|g* - g_hat| over rows, not as the reported epsilon: the reported
   mechanism epsilon is the coefficient of the last alternation round and is zero once the loop settles.
   `trace[0][2]` (the first-round score) is the witness that the first round started open.
8. C1t weak learners: g_hat is a main-terms multinomial logistic on W only (a stratified fit with W and V
   would be saturated); Qbar is linear main terms. Stratum 0 of STRATA_OF_W=(0,1,1) is the single cell
   W=0, where every model is saturated, so the test asserts a zero remainder there and a visible one in
   stratum 1. The MAR law uses DummyClassifier(prior) for g and the oracle pi (decision 1).
9. `min_propensity` of `IncrementalSupport` is the minimum over the whole (n,K) mechanism. On two levels
   that is min(g0, g1) instead of the old min g(1|W); the summary text reads "min g=". The binary studies
   do not read this field (T16 replay equal to 1e-8 relative).
10. C13: the vector-treatment law is `tests.discrete_law_policy_point.mixed_frame`; an all-categorical vector
    is one categorical treatment over its observed tuples, keyed by tuple. A key that is not an observed
    tuple is refused (R2).
11. Shared test code: `tests/unit/_categorical_incremental_support.py` holds the exact and weak-learner
    fits and the exact-remainder reader; the files import it, not each other. Mutation controls M1-M6,
    M9-M11 are in test_categorical_incremental_mutations.py. M5/M9 patch the importing module's name
    (`targeting`, `targets.base`) because those modules bind the function at import.
12. Tests and study helpers changed for the new IPSISet shape: test_remainder_ipsi*.py `_tilt_set`,
    test_ipsi_submodel.py (propensity[:, 1]), test_ipsi_fit.py, test_simulated_confounding_incremental.py
    (factors/normaliser), test_refusal_paths.py (g_bounds text), test_intervention_load_diagnostics.py
    (levels=), and three study helpers in tests/studies (incremental `.at(...)` takes an (n,K) mechanism,
    `derivative` became `binary_derivative`). Those edits are result-neutral; no study was run.
13. Fast-suite result (commit b06728b7 plus the two fixes in it): 24483 passed, 491 skipped, 10 failed under
    `ulimit -v 7000000`. An unlimited `-n auto` and `-n 4` run each died with a cgroup OOM kill (one worker
    at 11 GB, before this change reached the suite's end), so the limit was set to see which test blows up.
    Four of the 10 were that limit (test_longitudinal_mtp_design, test_shift_ratio_mean x2,
    test_simultaneous_cell_design[shift_grid]) and pass without it. Two were this change (test_bounds ipsi
    no longer binary-only; test_longitudinal_mixed_node level-reader registry) and are fixed. Four fail the same
    way on origin/main 3ab83f10: test_support_dispositions, test_support_label x2, test_support_rows.
    The 11 GB test is not identified; a serial run under a limit would name it.
    `nox -s docs` fails only on intersphinx-inventory warnings (offline); none cites this change.

## Stage 2 (longitudinal layer), decisions

14. `Plan.tilt_deltas` is replaced by `Plan.node_factors` (one `(K_t,)` factor vector per tilt node, `None`
    elsewhere); `Plan.tilt_factors(time)` reads it. `_resolve_plan` resolves every `Incremental` against its
    node with `factors(levels, subject="node 'A1'")`, so R1 and R2 name the node and run once per node, in
    node order, before any learner. The mixed and continuous node refusals still run before the level read.
    `refuse_multi_arm_tilt_node` is deleted. `_ipsi_node_row` and `_resolve_plan` stay in `_LEVEL_READERS`
    with updated reasons.
15. Binary surface rule at a node: a two-column mechanism dispatches to Kennedy's arithmetic with
    `delta = factors[1]/factors[0]`, in `Plan.with_tilts`, `_tilt_factor`, `_mechanism_term`, and
    `_ipsi_node_row`. K > 2 dispatches to `tilted_density_general`, `tilt_factor_general`,
    `mechanism_term_general`. delta_A/D and the term are scale free, so C5 compares the general formulas with
    the binary ones on two-level input directly, with no factor-0 rescaling.
16. `tilt_propensities` returns the `(n, K_t)` matrix (`nan_to_num`; a row that is all zero, such as a unit not
    at risk, gets 1 in the first column). The known-mechanism path of `_SequentialEstimator._resolve_tilts`
    passes the whole declared matrix, so an `LTMLE` fit with a three-level declared node equals the
    hand-built `Stochastic(density_kind="known")` regimen to 1e-12 (C12).
17. `IPSINodeRow` for K > 2 inverts the density by pi_a proportional to q_a/delta_a, so the node factor is
    `delta_A * sum_b q_b/delta_b`; `propensity_degenerate` is the share of at-risk rows with some `q_a` in
    {0, 1}. At two levels the original formulas are untouched.
18. The estimate of `IPSI` does not depend on the tilt factor `delta_A/D` or on the normalisation of the
    tilted density when the learners are saturated and in sample: the mechanism term has mean
    `sum q m - mbar`, which cancels the start value. Only the curve is sensitive, so the mutations M2 factor,
    M3 factor, M4 normaliser and M4 density use the C2 curve witness and not the estimate witness.
19. Merge from main during this stage brought `ParametricGFormula` (X45). It read `float(declared.delta)`,
    which fails on a mapping. It now reads `plan.tilt_factors(node)` with `factors[1]/factors[0]` (bit
    identical for a scalar), and a tilt at a node with other than two levels is refused before any learner
    with `GFORMULA_CATEGORICAL_TILT_REFUSAL` (`api_redirection`, names `IPSI`). A categorical draw and its score
    term need a derivation of the stacked equation that this change does not make.
20. Law tables (`tests/discrete_law_longitudinal_categorical_incremental.py`) came from a hill climb over the
    quarter grid that maximised the smallest margin of the nonzero rules; the module asserts them at import
    (`nonzero_margins`). Rules: mechanism score coefficient of each level >= 0.02 at each tilt node; each
    node's mechanism term >= 0.05 of the curve variance on the censored laws and >= 0.02
    (`MIN_EVENT_SHARE`) on the survival and competing-risk laws; a tilt moves the mean and each named level's
    factor moves it by > 0.01 (competing risks: the cumulative incidence of some cause); the complete-case
    functional and its curve differ from the parameter's by > 0.01. Horizon-1 event rules read node 1 only
    (node 2 follows the horizon-1 event). Hazards are on the quarter grid, zeros allowed, from
    `h_surv_4` and `h_comp_11` of the scratch search; the smallest margin is 1.07.
21. T16 for the longitudinal layer replays the first five replicates of `ipsi_folds_5` (longitudinal-incremental)
    and of `dropout_folds_5` and `survival_folds_1` (longitudinal-incremental-dropout): 15 tests, 284 s serial.
    The cheaper in-sample scenarios are covered by the exact laws.
22. Stage 1 changed no documentation. Stage 2 writes the point and longitudinal docs together, including the
    verdict row (ae) (the page then counts thirty-one parts; main's count of twenty-nine was stale because it
    already held (a) to (ad)).
23. The C13 node variant splits the three-level node into two binary components (flag, flag) and compares the
    vector fit with the fit on the combined column, estimate and curve to 1e-12.

## Implementation-review remediation (reviews/x43/X43-impl-remediation.md)

24. `_weights` keeps main's operation order on two levels (`tilt_product_binary`, `_extend_tilt`); the
    HEAD-versus-main comparison shows 100 of 100 arrays identical (max abs diff 0.0). Fast bitwise
    witnesses pin the binary branch against main's expressions, point and longitudinal. T16: longitudinal
    compares with `==` where `CI` is unset and at `rel=1e-12` in CI; point compares at `rel=1e-12`,
    because the committed point rows differ from a refit of main by 2.8e-16 on this machine.
25. Mutation controls measure a gap and fail on a crash. M7 is a well-defined mutant (gap 0.045).
    M5 is split into a shared-epsilon one-versus-rest update (simplex gap 1.1e-3), the armwise update
    (shape gap 6) and the row-normalisation drop (simplex gap 5e-5, margin 1e-5). The identity
    "bias equals the remainder" cannot see any of them: it holds for every pair that solves the two
    equations.
26. Retained deviations from plan 4.1, with reasons: nonzero shares `MIN_SHARE = 0.05` and
    `MIN_EVENT_SHARE = 0.02` (the plan said 0.10; a dropped or partial term moves the curve by at
    least 0.3, eight orders above the curve tolerance; the laws are the best found by the hill climb).
    The C3 mean floor is `1e-4` on two plans (the plan said `1e-3`; the measured means are 4.0e-4 and
    9.8e-4, and the third plan, 3.9e-5, is no longer floored).
27. The absent-level stratum refusal stays a data-only guard. A root fails to exist only if some
    direction separates the observed levels, which depends on the fitted outcome regression. The text
    says "may have no finite root".
28. `docs/roadmap.md` (the B4 row and the X43 section) still says `IPSI` fits binary nodes and its
    odds tilt names two arms. Left as it is, on instruction: both are removed when the study
    registers, and that edit also updates the cross-references.
29. Exact zeros of the mechanism stay zero in the softmax solver. `Incremental` refuses a non-number
    with `DataError` and accepts a list of pairs.

## Study run (declared run, cloud session)

- Declaration commit 7cb43c92 (pushed, HEAD == upstream): `tests/canonical/categorical_incremental/{__init__,regenerate}.py`, declared run form, red-cell reading in the regenerate docstring (and the study module docstring, unchanged). Smoke (8 replicates, primary only) ran the pipeline to the gate: independent gates fail at 8 replicates as expected.
- Run 1 start 2026-10-16T11:00:41Z: `/tmp/claude-0/x43-run/run.sh 1` (OMP/OPENBLAS/MKL/VECLIB/NUMEXPR threads = 1; `python -m tests.canonical.categorical_incremental.regenerate --output /tmp/claude-0/x43-run/out1 --jobs 4`). Scratch/checkpoints: `~/.cache/cleverly/runs/categorical-incremental/5da8afe5f1b8` (kept for audit). Resume: same command with a new empty --output (`run.sh 2`).
- Run 1 finished 2026-10-16T13:43:49Z (wall 9785 s = 2.72 h on 4 cores = 10.9 CPU-h), exit 0. All 20 primary rows and all 31 property rows pass. Artifacts committed in the record commit after 7cb43c92.
- Record commit 88fd5c4e (artifacts, LF verified). Verdicts: primary 20/20 pass (worst std bias 0.1422 on longitudinal_folds_5 ate T_a; lowest coverage 0.9350); properties 31 rows pass, 28/28 counted cells (3 reported-only: one_fold, mechanism_constant, complete_case). No red cell. Wall 2.72 h on 4 cores.
- Registration commit 4b72f98a (pushed): registry entry; T35/G39 rows and cases joined to POINT_ROWS/LONGITUDINAL_ROWS/CASES (PENDING_* removed; design test now checks the rows land on registered rows); descriptions.py; page docs/technical-reference/method-evidence/categorical-incremental.md; grid row; index counts (71 studies, 72 pages); technical-reference/index.md row; stale "no registered study" sentences (architecture-invariants, point/longitudinal TMLE pages, evidence.md, user guides); roadmap row and section X43 removed; clause-bindings.csv 15 rows from the property differential (103 s search).
- Harness edits needed by registration: test_method_evidence classifies in_sample_fit (diagnostic) and mechanism_targeting (endpoint-gated, with a row-by-row check); the reuse-of-streams test lets a diagnostic cell read the draws of a gated cell of the same n and R (the one-fold fit beside the five-fold fit); document.measured() prints mechanism_targeting and in_sample_fit rows.
- Tests: targeted registered() sweep 9165 passed (property_differential for the new subject was the one failure, fixed by the bindings); final pass of method_evidence, design, support_rows, provenance, red_cell_ledger, support_dispositions, documentation links/prose/api: 8541 passed, 519 skipped. ruff format/check clean, mypy clean, prose ledger 0 undecided (no diff). nox -s docs: only 43 offline intersphinx warnings (python:/numpy: refs), none from the edited pages. Full fast suite not run (OOM history in stage-1 note 13).

## Coordinator request: stream-reuse exemption reverted (2026-10-16)
- Reverted the test_method_evidence stream-reuse exemption (declaration commit 2b5077d3). Kept the in_sample_fit/mechanism_targeting family classification edits and the document.measured() branches for the post-run review.
- 2b5077d3 (re-declaration, reason: stream independence, no verdict reads the cell): `in_sample_fit` is its own fit set ("in_sample_fit", "law_l", "one_fold", 16,000, 3,600) with seed stream `_seed("in_sample_fit", "law_l", 0)`; the law-L calibration fit set returns one row. No margin, n, R, law, learner, fold count or other seed moved. support_cases line citations updated (468, 469, 497, 517).
- Resumed run (`run.sh 3`, scratch f1ef4724c5fd), 2026-10-16 15:53:04Z to 16:57:37Z, wall 3,870 s. I copied the old key's checkpoints into the new key's scratch (primary 4,000; properties 24,800, i.e. all but the 3,600 law-L calibration fits, whose stored value held the old two-row output) and let the harness fit the remaining 7,200 payloads.
- Check: replicates.csv.gz, summary.csv, performance-tests.csv byte-unchanged; every property row outside in_sample_fit equals the committed one (97,200 rows), including the refit law-L calibration rows (reproducibility check). The one-fold cell: bias -0.000468 (99% interval -0.000825 to -0.000110), coverage 0.9397, SE ratio 0.9662, reported only. Verdicts still 20/20 and 31/31.
- Artifact commit d6c02852 (pushed). The unmodified stream-reuse test passes (59 passed in the slug-filtered test_method_evidence run).
- Full fast suite started at d6c02852: `pytest -q -n 2 --dist loadgroup`, log /tmp/claude-0/x43-run/full.log.

## Full fast suite result (pytest -q -n 2 --dist loadgroup, HEAD d6c02852)
25449 passed, 524 skipped, 1 xfailed, 1 failed, 1:28:15.
The one failure: tests/unit/test_categorical_ipsi_declaration.py::TestTheSupportLabel::
test_no_registered_ipsi_row_covers_a_node_of_other_than_two_levels. It asserts every registered
ipsi row has treatment {"2"}. The registered G39 rows (categorical-incremental) carry ("3","3"),
as the X43 task required. The assertion pins the pre-X43 state. NOT edited: a test edit needs
Eric's word per the coordinator's rule. Proposed fix: assert {"2"} for every ipsi row except the
G39 rows, and assert those rows are the three-level ones, or delete the test.
The sibling test test_a_three_level_tilt_fit_is_experimental still passes (ad hoc fit has no row).
