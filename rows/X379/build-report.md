# X379 build report

## Open questions and limits

**Google follow-up** is in `runner-brief-routes.md`. Of 3688 selected cases, 1042 passed before the cutoff at `test_cost_warning.py::test_a_bootstrap_in_workers_warns_once`. The brief lists 29 modules for the remaining checks.

No label or numerical rule needs a decision. The plan's registered three-draw screen was excluded by the no-registered-key instruction. No study ran. The six historical replicate files were absent. Independent review and full CI remain before release.

An extra deletion check with default simultaneous bands crashed in `inference/multiplier.py:919` on forced Haswell, exit 139 on both BASE and the build. The single-ATE assessment and deletion passed. To reproduce the crash, remove `estimands=("ate",),simultaneous=False,` from the final TMLE call in `evidence/build/parents.py` and run its sample, group and deletion section on each tree.

## Anchors and departures

- BASE 30b943026fc284e62460c41dbef16d36a088a5e0, plans e55b6b5c94988ab6ee8b3bb02520085e4090bb00, revision 2 and repeat review. No branch name was supplied. I used detached worktrees.
- Since 810f4aeb, no merged row changed the edited functions. X392 passed an argument through CTMLE. X356, X361 and the shared-row contrast work touched related prose. X334 and X338 touched the registry, now 253 entries versus 251. The same three studies remain. At BASE the raw call was at 277, stack evaluation 341, coefficient record 640, packing 893, population readers 291 and 395.
- The learner and stack use the reviewed rules. No shared assertion, seed, law, label, floor or gate changed. The extra clipped control initially lost precision differencing logit(expit(x)). Its independent equations use linear predictors directly, keeping step 1e-6 and tolerance 1e-7.
- The three digests were already pinned. I extended the rows. Docs impact also routed the learner guide. The locked docs extra supplied missing myst-nb. The Sphinx build disabled external inventories and used source imports to avoid installing the project.

## Changes and witnesses

Source paths below start at `src/cleverly`. Tests start at `tests/unit`. Scripts and concise outputs are under `evidence/build`.

- `learners/parametric.py:103,259,299,314,355,394,440` adds the immutable retry, exact positive-mass separation and rank checks, one weighted centered solve, correction and rounding checks, raw score and stable prediction. Outcome, subclasses and shared Newton stay on their old route.
- `estimators/_oat_stack.py:157,257,384,705,771,936` validates saved arm/fold coordinates, packs centered coefficients and differentiates at fixed training center and scale. `tests/studies/oat_parametric_quadrature.py:223,306` and `oat_multi_arm_quadrature.py:386` bind each fitted basis.
- T1 to T3, `test_parametric_learners.py:203–354`. Planted cubic, zero and rescaled weights, held-out rows, clone, pickle, failed and raw refits, degrees 1–4, ties, cut, fractional tail and adjacent inputs passed. At equality the spread fails and the sensitivity passes. Injected tiny step, failed solve, nonfinite expansion and lost positive mass all refused. The injected first failure exposed the second design.
- T4, `test_oat_crossfit_stack.py:545,624,653`. Ordinary and clipped forced retries matched curves, covariance and limits to 1e-8. The independent system passed. Removing 1/s, ignoring the clip, losing the training mask, rotating the fold and changing the generated-design sign each failed. Restoring passed. The fold-scale exchange moved probabilities by 0.490 on both kernels. Both eight-node readers passed with raw coefficients poisoned and a second prediction.
- T5, `test_oat_repeated_stack.py:427` and `options.py`. Mixed saved draws replayed exactly. Invalid records refused. Weighted three-arm repeats, observation factors, empty and constant regions, strata with missing outcomes and ten bootstrap draws passed. Used an explicit missingness learner for the multicolumn nuisance. Clustered OAT refused. A moved bound or absent record failed both arms. A failed arm withheld its contrasts and warned, preserving its sibling. Unconverged targeting failed both arms.
- T6, `parents.py` and `more.py`. Dropping versus recovering the first candidate and one draw changed risks or intervals as expected. Matched retained draws agreed by ID. Full-fit errors propagated. Group splits stayed intact. The clone spy saw 400, 400 and 396 rows. On Haswell seed 2 the first prediction moved from .4875 to .50741021. The local BASE bootstrap refused that parent. Seed 3 retained all six original draws and recovered four.
- Docs in `docs/technical-reference/nuisance-learners.md:249`, `collaborative-tmle.md:1079`, the three parametric evidence notes, `docs/user-guide/methods-learners.md:109`, `docs/development/releases.md:9` and `tests/canonical/recorded-before.md:140,141,220`.

## Byte comparisons and evidence

On Haswell and Sandybridge respectively, 1832 and 1771 raw successes matched coefficients, diagnostics and probabilities exactly. All 568 and 629 refusals recovered. Local BASE counts matched each of the 12 cells per kernel. Raw stalls vary across machines. The largest panel error against the independent QR score root was 1.11e-15. Six stable curve controls per kernel gave maximum error 2.20e-9 and targeted gap below 4e-18.

Paired BASE runs matched the ordinary two- and three-arm weighted and unweighted stacks, in sample and with five folds and one or three repeats. Comparisons included theta, targeted predictions, curves, estimates, limits, support rows, statuses, warnings and saved replay. EP offset and final stage, outcome, clone, subclass, pipeline and quadratures matched. Binary 1 and 5 matched. Seed 7 failed on both BASE kernels here. All ten now fit, including 0. Seed 2 gave ATE .0004287471, RR 1.02515847 and OR 1.02560582.

No registered cell is expected to move. The 21 primary cells reached 27600 replications and all 146 property rows reported zero failures. Direct fits have no hidden candidate or draw losses. The unregistered learner smoke took .0031 CPU seconds. No new declaration or runner was required.

## Checks and remaining work

- `evidence/build/replay.sh` gives the numerical commands. `compare.py Haswell Sandybridge` ended at 1771 raw, 629 recovered and 1.11e-15 worst error. `mutations.py` ended with “restored and passed”.
- `python -m pytest -q ... -k polynomial` on the original sources gave 14 failed. The expanded controls gave 24 passed. No existing test was weakened.
- `CLEVERLY_TEST_TIER=static python -m pytest -q tests/unit --tb=short` gave 2 failed, 12387 passed, 1 skipped. Both red-cell ledger failures reproduced on BASE. They need the omitted continuous-time longitudinal rows. The skip measures full checkout size.
- `python -m pytest -q --tb=short --durations=10` on the selected routes stopped at 1042 passed and 90 warnings. This covered the OAT stacks and support, EP controls, point memory and search guards. Two internal joblib workers briefly took concurrent work above three processes. I paused the other jobs and stopped this batch near 19 CPU minutes including workers.
- `select.sh` found 633 broad matches and selected 47 files with the focused search and guards. `selection.txt` names the rest. The static tier ran separately. Tests that draw registered keys were excluded. The Google brief covers the remaining batch from the cost-warning module onward.
- `impact.py --worktree --base BASE` passed. Prose reports were reviewed. The full offline Sphinx build wrote HTML but failed the warning gate on 341 glossary and 285 label references. The four warnings in the edited module reproduced on BASE. Run the normal docs job with inventories available.
- `ruff check` passed and `ruff format --check` reported 3459 files already formatted on the scoped tree. Mypy initially inferred a wider dtype for padded coefficients. After making float64 explicit, `mypy` passed 416 files and Ruff passed all seven changed Python files. The final three-module run gave 95 passed in 48.72s. The full numerical panels preceded that dtype clarification.
- The final library patch applies cleanly to BASE. Its SHA-256 is `8a498213af0253ea2d48e07ea26dcd02fb84c2a93dc84c76f0622da5b4640027` over 70824 bytes. The complete delivery exceeds 100 KB. The patch is split into four parts.
