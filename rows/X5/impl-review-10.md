# X5 implementation review 10: PR 2 (IPSI) registration, docs, roadmap, capability map

Scope: `git diff 8f84a9ed..48ec88ac` on `claude/project-thread-6opwy9` in cleverly-tmle
(01bbf42b registration and support labels, e5eda3d4 docs and the X5 rewrite, 48ec88ac capability
map), against plan sections 3.4, 5.4, 5.6, 7 and 8 (PR 2, steps 4-6), and the draft PR body
`x5-pr2-body.md`. Read-only review.

Targeted runs (cleverly-tmle `.venv`):

- `test_mediation_incremental_design.py` (truth binding and its mutation control),
  `test_mediation_refusals.py`, `test_mediation_registry.py`,
  `test_documentation_capability_map.py`: 41 passed.
- `test_method_evidence.py -k mediation_incremental`: 117 passed, 25 skipped.
- `test_study_provenance.py`, `test_red_cell_ledger.py`: 280 passed.
- By script: every `study_module_sha256` in both manifests matches the files at 8f84a9ed, and at
  48ec88ac exactly three files differ: `tests/studies/mediation_incremental.py`,
  `tests/studies/mediation_incremental_slow_g.py` and `src/cleverly/estimators/mediation.py`.
- By script: the robustness limits copied into `tests/studies/evidence/descriptions.py` equal
  `mediation_incremental.LIMITS` cell for cell, and the six controls match `MUST_FAIL`.

Verdict: **merge after fixes** (one major, which is a small text fix, and the minors).

## What checks out

- **Support labels (1).** `MEDIATION_MEASURED[("incremental", "binary")]` and the
  difference-only scale give `supported` only for a cross-fitted, two-arm, binary-outcome
  incremental fit on the difference scale. A continuous outcome and an in-sample fit read
  `experimental`. The ratio scale and more than two levels are refused before the label is
  read. The unit test covers all four cases. Both laws S (with $Z$) and S0 (without) are
  measured, so a label that ignores $Z$ is honest. Nothing is labelled beyond what the plan
  (3.4: the dose-response pattern, no learner and no $\delta$ key) allows. The $\delta$ and $n$
  scope is a documentation gap, not a code over-claim (minor 3).
- **Results match the artifacts (2).** Every number checked against `properties.csv`,
  `summary.csv` and `performance-tests.csv` is right:
  - 22/22 truth rows; 259/259 gated cells (66 calibration, 167 robustness, 16 targeting
    necessity, 2 `g` tilt, 4 type I, 4 power); 138 readings (11 + 24 + 103).
  - 1,200 primary draws; worst standardized bias 0.0674; lowest coverage 0.9383.
  - S `de`/`ie` SE ratios 0.964 to 0.986; the other rows 0.989 to 1.021; the n = 8,000
    readings 0.987 to 1.022, with coverage 0.944 to 0.954.
  - The untilted `g` controls sit 0.73 and 0.77 own SD from zero; smallest power 0.88 (S
    `ie[2]`).
  - Slow-g: 18/18 rungs pass; the n = 500 rows cover 0.924 to 0.952 with SE ratio down to
    0.894; 8 and 1 lost draws; 400 primary draws; worst bias 0.184; lowest coverage 0.9125.
  - The b-tilt figures (0.90 to 0.915 against 0.94 to 0.95) match the recorded check run.
  - The label "Python property evidence, with comparator runs pending" appears on the
    evidence page, the validation grid and the technical index.
  - No page states the slow-g sentence. The slow-g page quotes it only to say it was declared
    unclaimed and stays unclaimed. No `X5-ipsi-finite-se` or `X5-slow-g` owner was added,
    which is correct because the route never fired and no rung is red.
- **Shared-test edits (3).** Each edit is needed and none weakens a gate.
  - `ENDPOINT_GATED_PROPERTIES` exempts `g_targeting_necessity` and `slow_g_coverage` from the
    generic endpoint check only because new row-by-row checks replace it: the signed control
    side through `control_side(cell, family)`, and `passed == (coverage_ci_lower >= FLOOR)` for
    the positive rungs.
  - `DIAGNOSTIC_PROPERTIES`, `SAME_DRAW_FAMILIES` and `_BIAS_GATED` match how the study draws
    and reads its rows.
  - `TRUTH_BOUND_ELSEWHERE` hands both slugs to a binding test that follows the
    `mediation-static` pattern. It checks every `(property, cell)` against quadrature through
    `incremental.truths`, and the paired displacement against 0. Its mutation control is real:
    one row moved by 1e-9 relative, and then a whole cell moved, each produce the exact finding
    string expected.
- **Provenance entry (4).** It is honest. The two study modules change only `document=`. The
  `mediation.py` change touches the label maps and the branch in `mediation_support`. No study
  column records support: `replicates.parquet` and `property-replicates.parquet` have no
  support or label column. So no fit, draw or verdict reads the edited lines. See nit 1 on
  wording.
- **Roadmap (5).** The X5 rewrite follows plan 8 step 6. It covers the incremental delivery,
  both comparators as pending and non-blocking, and parts (a) truncation curve, (b) unmeasured
  configurations, (c) design features, (d) method settings and (e) multi-level incremental,
  with acceptance criteria. F43, X82 part L and X66 part (n) are present. Part (n), not the
  plan's (m), is right, because (m) was already taken. The readiness row is updated.
- **PR body (6).** It follows the template (What this changes / Evidence / Docs / Checks), has
  a "Shared-test edits" list, gives the judgement calls and the attribution footer.

## Major

**M1. The `supported` reason on every incremental estimate cites the wrong theorem.**
`src/cleverly/estimators/mediation.py:255-259` (and the docstring at 203-208).

- For an incremental fit the label's text reads "The interval holds under the rate conditions
  of Theorem 3 of Díaz et al. (2021)".
- That theorem is the static TMLE of [1]. The incremental interval rests on [2]: Hejazi et al.
  (2023), Theorem 4.1 (C1 to C4, including the non-product condition C4) and Theorem 4.2. The
  technical page (`mediation.md`, "Robustness and rate conditions") and the evidence page both
  say so.
- This text is what a user reads to learn what the `supported` claim depends on. It points them
  at the wrong conditions and leaves out C4.
- The in-sample reason (line 248) and the in-sample note (line 1206) say "Theorem 3 of Díaz et
  al. (2021) needs cross-fitting" for incremental fits too.
- Fix: branch the text on `functional`. Name [2] Theorem 4.1 for `incremental` and keep [1]
  Theorem 3 for the static functionals. Add one assertion on the incremental reason text to
  `test_a_cross_fitted_binary_incremental_fit_reads_supported`.
- This is a text change, so it moves no artifact. The provenance entry's row for
  `mediation.py` already covers it, but extend the description to say the reason text changed.

## Minor

**m1. Three pages still say the incremental effects are not built.** Plan 7 lists two of them
by name.

- `docs/technical-reference/natural-extension-verdicts.md:84`, verdict (ax): "qualifies; not
  built". It should read delivered by `MediationTMLE`, with a link to the incremental study.
- `docs/technical-reference/hard-stop-review.md:144`, F6: "with no incremental estimand". It
  should say the incremental effects ship.
- `docs/development/method-benchmarking.md:391`, `medshift` row: "once X5 ships it". It should
  say `medshift` is the declared comparator of `mediation-incremental`, runs pending.

**m2. The evidence page says three-level treatments read experimental. For incremental effects
they are refused.** `docs/technical-reference/method-evidence/incremental-mediation-effects.md:660`
(Limits) says "in-sample fits, three-level treatments and a continuous outcome read
experimental". The incremental refusal raises `DataError` for more than two levels:
`scope-and-refusals.md:366`, the claim table in `mediation.md`, and roadmap X5 (e). Fix: "in-sample
fits and a continuous outcome read experimental; a treatment with more than two levels and the
ratio scale are refused".

**m3. The Limits table omits the $\delta$ and sample-size scope of the `supported` label.**
`incremental-mediation-effects.md:652-661`.

- The label reads `supported` at any $\delta$ and any $n$.
- The study measured $\delta \in \{0.5, 2\}$ at n = 2,000, with readings at 8,000.
- The slow-g module's declared reading says the pilot's truth cell, with correct $g$, read SE
  ratios of 0.90 to 0.94 on `de` and `ie` at n = 500. That is below the 0.93 band edge.
- The plan does not ask for a $\delta$ key, so the code is acceptable. But the contract must
  state the scope.
- Fix: add a Limits row, "two odds multipliers, 0.5 and 2, at n = 2,000: the label reads
  `supported` at any $\delta$ and $n$; a $\delta$ far from 1 and a smaller $n$ are not measured,
  and at n = 500 the direct and indirect SE was about 6 to 10% short in the pilot". Add one
  matching clause to the user guide's incremental paragraph (`docs/user-guide/mediation.md`,
  after "at odds multipliers of 0.5 and 2").

**m4. The user guide's learner paragraph names only the static theorem.**
`docs/user-guide/mediation.md:26-28` says "the rate conditions of Theorem 3 of Díaz et al.
(2021)". That now also covers incremental fits, whose conditions are [2]'s Theorem 4.1. Fix:
"... of Díaz et al. (2021), or for the incremental effects of Hejazi et al. (2023), ...", with
links to both `#rate-conditions` and `#robustness-and-rate-conditions`. Roadmap X5 (b)
(`docs/roadmap.md:792`) has the same single citation for the in-sample request. Add [2] there
too.

**m5. The PR body does not name the static study for the engine path.** The PR changes
`_mediation_targeting.py`, which the static path also uses (the body's waiver says the Newton
solver only counts steps and "every fit is unchanged"). `pull-requests.md` ("Write the pull
request body") asks an implementation PR to name every registered study that evaluates the
changed path, with its regeneration command, or say why none applies. Fix: name
`mediation-static` and give the reason no rerun is needed, citing the test that shows the
static fits are byte-identical, and give the regeneration commands of the two incremental
studies.

## Nit

1. `tests/canonical/provenance-revisions.md:1217-1218`: "three Python modules that both
   manifests record". The `mediation-incremental` manifest does not record
   `mediation_incremental_slow_g.py`; only the slow-g manifest records all three. Suggest
   "three Python modules that the manifests record (the incremental manifest two of them)".
2. `docs/technical-reference/mediation.md:347`: "`pseudo_learner`, which fits $u$ and $v$". Add
   "and, for the incremental effects, $\bar u$, $\Delta v$, $\Delta s$ and $q_2$". At 363,
   "the rate conditions above" now spans two sections; name both.
3. `incremental-mediation-effects-slow-g.md:21` and `:88`: "gated" in a `reporting` study.
   Prefer "carries a verdict on its coverage" and "All 18 rows with a verdict pass", as the
   validation grid's "reporting, not gated" does.
4. `incremental-mediation-effects-slow-g.md:89-91`: "not a learner-rate effect" is the reading
   declared before the run, based on the pilot's truth cell. Say "as declared before the run,
   from the pilot's truth cell on the same draws".
5. No test fits an incremental model cross-fitted on a binary outcome and asserts that its
   estimates carry `supported`. `test_mediation_incremental.py:338` checks only the in-sample
   `experimental` path, so the wiring in `_result` / `_incremental_estimates` is untested for
   the new label. A one-line assertion on any cached cross-fitted fit would close it.
6. PR body "Shared-test edits" list: also name `tests/docs_map.py` (the two pages under `see`),
   `tests/unit/test_documentation_capability_map.py`, and the constant names that changed
   (`ENDPOINT_GATED_PROPERTIES`, `DIAGNOSTIC_PROPERTIES`, `_BIAS_GATED`), so a reviewer can find
   each without reading the diff.
