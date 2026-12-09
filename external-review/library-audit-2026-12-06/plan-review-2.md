# Plan review 2

Repeat review of rev 2 (plans `e328791` against rev 1 `9b8dfa1`), 2026-12-06, by a fresh
subagent on the review model. **Verdict: amend then implement.** Two majors, six minors, two
nits. Mechanical checks passed: the symbol map regenerates byte-identically (980 symbols, 336
modules, none unassigned), the roster's 39 rows appear once each in the waves, the feeder table
matches the roster, and plans-check is clean.

| id | severity | finding | remediation (rev 3) |
| --- | --- | --- | --- |
| N1 | major | The TMLE against one-step ladder check named no learner; with L0 both nuisances are misspecified, the difference tends to a nonzero limit and the ratio to SE grows, so every row would file a false finding. | Adopted (README C2): run only with converging nuisances (oracle plus an n^-1/3 perturbation, or oracle propensity with L0 outcome); with L0 or L1 on both, reported, not judged. |
| N2 | major | `<ID>-F<n>` fix entries had no home once the audit row closed (rows/ only for open rows; no ID in `guide/process.md`). | Adopted option (a): the row stays open with status "fixing" until its entries and minors PR merge or are handed on; fix work in `rows/<ID>/fixes/F<n>/`; `<ID>-F<n>` added to the ID list in `guide/process.md`. |
| N3 | minor | `estimators/serialize.py` mapped to X150 though the hot-file table gives it to X148. | Adopted: module rule added, map regenerated. |
| N4 | minor | Some symbols routed against the roster's owners (`LongitudinalResult` survival methods, `learned_regimen`, `longitudinal.Repeated`, `DriftRecord`, `TMLEResult.ctmle_selection`, `validation/simulation.py` split from `CoverageStudy`). | Adopted: rules added; `simulation.py` and `StudyResult` methods go to X178 with `CoverageStudy`; map regenerated. |
| N5 | minor | The wrapped against unwrapped assertion cannot hold for L0, since the library classifies by exact class. | Adopted (README 4): comparator for L1 is bare CatBoost, for L0 and the oracle an un-instrumented class with the same declared reading; the instrumentation forwards a declared family. |
| N6 | minor | Out-of-memory defaults were a blocker in section 1 but "unusable" in the usability class; class `refusal` misfit. | Adopted: usability is wall time only, class `time`; out of memory at R0 or R1 stays a blocker. |
| N7 | minor | A hot-file owner in a later wave delays earlier rows' fixes. | Adopted (README 6): the finding's own fix thread makes the change when the owner has no active fix thread. |
| N8 | minor | Scaling rows sit below the fix table too. | Adopted (README 7). |
| nits | nit | Two lines past the wrap; X170 listed a bootstrap band it does not have. | Fixed. |

## Review 3 (narrow, rev 3 `23f0018`)

Verdict: amend then implement. F1 (major): N1's second setup (oracle propensity with L0 outcome)
keeps an O(1) ratio, and the n^-1/3 setup is weak and its ladder unnamed. Adopted in rev 4: one
setup, both oracle nuisances perturbed by n^-0.4, its own ladder (1k to 64k, 50 replicates),
judged by the slope of log median difference (fail above -1/2); misspecified setups reported only.
F2 (minor): `guide/process.md` step 8 and handoff location now say an audit row closes only after
its fix entries, and fix threads hand off in `rows/<ID>/fixes/F<n>/progress.md`. F3 (nit): the
threshold table's blocker reads "at R0 or R1". N3 to N8 confirmed fixed.

## Review 4 (narrow, rev 4 `0a1e6e3`)

Verdict: amend then implement. The rate argument holds (difference n^-0.8 plus O_p(n^-0.9)).
F1 (major): a fail line at -1/2 could not catch a botched fluctuation, whose slope is about -0.4.
Adopted in rev 5: fail above -0.6, more than 3 Monte Carlo SE from both -0.8 and -0.4, with the
bug slope stated. F2, F3 (nits): "at most about n^-0.8" and "does not shrink" adopted; same
bounded propensity stated. F4 (minor): the Handoffs section of `guide/process.md` names the fix
thread's handoff location.

## Review 5 (narrow, rev 5 `5fc2009`)

Verdict: amend then implement. Expected-side margin about 3.8 SE confirmed; the Handoffs line and
plans-check pass. F1 (major): the bug-side margin depended on an unfixed perturbation amplitude
(a noise-dominated skipped fluctuation fits near -0.5, about 1.9 SE from the line). Adopted in rev
6: amplitude set so the plug-in bias at 64k is at least 3 one-step SE; two deliberate-mutation
controls (fluctuation skipped, clever-covariate sign flipped) must fail; slope SE bootstrapped over
replicates. F2 (nit): wording reduced to "-0.8 or steeper".

## Review 6 (narrow, rev 6 `ee8baa7`)

Verdict: amend then implement. Review 5's F1 resolved (bug side about 8 MC SE above the line).
Major: flipping the whole clever covariate only reparametrises the submodel, so that control
cannot fail. Adopted in rev 7: the control flips the control-arm term only, with a nonzero bias
in each arm. Minors adopted: amplitude "about 3" one-step SE at 64k; the run is inconclusive when
-0.6 lies within 3 bootstrap SE of any fitted slope.

## Review 7 (narrow, rev 7 `385ce85`)

Verdict: amend then implement. M1 (major): with arm-symmetric perturbations the sign-flip
control's first-order difference can cancel even when both arm biases are nonzero; fix: perturb
the arms in opposite directions. M2 (major): at 50 replicates the 3-SE inconclusive band makes
correct code inconclusive about one run in five; fix: 200 replicates. Minors: a passing control
invalidates the harness; a clear real failure stays a failure.

Remediation (rev 8): reviews 2 to 7 each refined this one probe design. Rev 8 keeps the
requirements in C2 (converging nuisances, controls that change the solved score and must fail,
stated margins of at least 3 MC SE on both sides, the decision rule including both minors) and
moves the exact design to X145, which builds the check once for every row and has it
statistically reviewed before use. Reviews 2 to 7's design (opposite-direction arm perturbation,
200 replicates, fail line -0.6) is recorded in C2 as X145's starting design.

## Review 8 (narrow, rev 8 `95a36e7`)

Verdict: implement. M1, M2 and review 7's minors resolved; the opposite-direction perturbation
also removes a first-order cancellation of the plug-in ATE bias. Two minors folded in: a control
slope inside the band is inconclusive; X145 asserts the perturbation's weighted mean is nonzero.
The review loop ends here.
