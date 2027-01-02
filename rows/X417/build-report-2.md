# X417 S2 — two cutoffs and one outcome scale per coefficient and cell

**Open verification on Google.** No gate change identified. The committed tables do not settle every interval in projection-thin-cells, replicate-thin-projections and working-model-few-events. See runner-brief-rounding.md and evidence/build-2/unresolved.txt. No registered key was drawn.

**Decision for the project (choice A).** Take the rounding scale once over the finite scored rows a coefficient reads in a cell and use it in every part. This supersedes the instruction in rule.md to leave the estimator unchanged. The prototype gets the graph split right but recomputes scale in each smaller part. That reopened the 1e-15 example. The shared scale keeps it withheld.

## Why a withheld level stays withheld

The tolerance is eight times double-precision epsilon times the largest absolute outcome in original units on the coefficient's scored rows in that regimen, cause and horizon, so it cannot fall below an old part's tolerance. At each categorical visit every old nonempty level survives in at least one finer part with a subset of its rows and no larger range, including for a yes/no event where the range is zero or one. The pooled check, loading masks, failures and status precedence stay the same, so a previous hit cannot disappear.

The score excludes nonpositive weights, censored or otherwise unscored rows and nonfinite outcomes. Weights do not multiply costs here. The count and first observed value describe a hit and do not set its tolerance. No minimum count applies. An empty part cannot create a hit. The warning cap only shortens the message. See longitudinal/sequential.py:5293–5369 and inference/influence.py:1926–1928 under src/cleverly.

## Changes and departures

BASE 3433b5da7c470b6b4ce4ec959a94ca4052edcc85, plans c640fd8f82b3efd64bb193604964ac927af7cf3d. No plan.md exists in this row. The order is rule.md with the later scale instruction. Only X385 overlapped since ce2f794c. The four original anchors had no net change. I used the existing detached worktrees. No label, gate, floor, seed, law or study definition changed.

- src/cleverly/_model_scope.py:180–234 derives level parts from untrimmed coordinates above max(1e-6, τ) relative to the row maximum. The solve blocks, inverse and loadings keep τ = max(1e-9, 100 εκ). Signature and return shapes are unchanged.
- src/cleverly/longitudinal/estimator.py:7962,8632–8636 passes the pooled scale. src/cleverly/longitudinal/sequential.py:5307–5369 retains the fit eligibility and whole-node check. Other callers keep their original scale.
- tests/unit/test_constant_level.py:189–350 moves the shared bridge test because groups now describe the level partition. It retains both orders of magnitude for column units and the ill-conditioned extension. New checks cover the distinct loading cutoff and fitted decisions.
- docs/technical-reference/msm-projections.md:270–291 explains both cutoffs and interaction storage. docs/technical-reference/longitudinal-tmle.md:1772 and docs/user-guide/longitudinal-estimators.md:98 explain the shared scale and storage advice. docs/development/releases.md:9 records the change.
- Existing modules already have docs and tier entries. New cases stay in the constant-level module's every-interpreter tier, within the 1,500-second unit budget. No added study, study smoke, label or new threshold for a caution.

## Tests and mutations

| Check | Result |
|---|---|
| Bridge 0.99 and 1.01 at the part cutoff, two scales and both conditioning cases | Eight pass. The four 0.99 cases fail on BASE. |
| Small loading just above 1e-9 | Read across separate parts. Fails on BASE because the parts are joined. |
| Single-precision standardized group lines | BASE shows a, ag, ax and agx. Build withholds all four. A single 1e-9 cutoff fails. |
| Prevalence 1 in 2 million, 0, 1, 2 claims | Withheld, shown, shown. A single 1e-6 cutoff fails the zero-claim case. |
| Thirteen orders and unit/weight settings, spreads 0, 1e-15, 1e-12 | Withheld, withheld, shown in each. Part-local scale fails at 1e-15. |
| One cent spread with a two-million cost elsewhere | Shown on both trees. |

Each mutation ran in memory and the same check passed after restoration. The BASE red checks used the edited test functions via runpy because the checkout guard rejects pytest importing another tree. The new order put implementation before these checks.

## Paired evidence

- pairs.py and check.py compare 44 fitted pairs. All 192 coefficient estimates and variances match byte for byte. 188 match also on statuses, availability, interval bytes and support. Only the four single-precision decisions change. Warning digests match for 43 pairs and differ on that fit.
- orders.py and ordercheck.py evaluate all 24 permutations of 64 four-row designs with two visits, signed column scales, changing units, unequal and zero weights, censoring and binary or cost outcomes. Of 4,608 coefficient checks, 72 add a withholding decision and none loses one. These are level decisions, not 4,608 fitted intervals.
- options.py and optioncheck.py compare 30 paired configurations of the scale, rare-cost and single-precision examples. Plain, weighted with a zero, clustered and missing-outcome fits ran with and without ten bootstrap draws. Repeats and stratified JKn ran separately. All serialized round trips and fitted-bound re-targeting checks passed, including the retained split fits. The first probe compared an intermediate draw to the final sparse-history label. The library's exact replay checker compares the correct objects. All point and variance bytes match. Only the four single-precision terms in each of ten settings newly withhold. No baseline strata or separate point-estimator retarget API exists on this route.
- screen.py preserves the earlier 21 predictor designs and permutation stream. Its original screen had no outcomes, so I added one always-treated plan, alternating treatment, costs cycling 1 to 8 in the first group and cost 5 elsewhere. This diagnostic stresses a flat subgroup. Across 504 designs with permutations, units and weights, the masks and refusal digests agree. For the initial comparison I fitted the first permutation under each weight scheme. Ten of 42 fits refused collinear terms on both trees. Of 150 returned estimates, 40 showed intervals on BASE, 19 now withhold, none reopen. See screencheck.txt for zero-based original columns.
- For group sizes 320/160, center adds 3 and 2 withholdings under unit and geometric weights respectively, log2 adds 2 and 2, log4 adds 2 and 2. For 474/6, center adds 2 and 2, log2 adds 1 and 1. All other combinations add zero.
- allorders.py extends those fits to every sampled permutation and unit setting. Of 504 pairs, both trees refused the same 120. Across 384 completed pairs and 1,800 coefficients, **231 of 490 shown intervals became withheld and none reopened**. These count repeated tests of the same data, not independent samples. For 320/160, center adds 60, log2 adds 50, log4 adds 48. For 474/6, center adds 49 and log2 adds 24. The rest add zero. allcheck.txt lists each (order, original column), both zero-based, with geometric weights from order 12.
- refusals.py matches support, unresolved terms and inactive positions over 384 cases, including 248 full and 14 partial refusals.

## Registered cells

records.py counted 18,243,163 primary and property rows in 14 study folders, including controls and non-MSM rows. cells-1.csv and cells-2.csv list all 1,200 combinations. Finite standard errors are not evidence of a shown interval. The count below concerns the difference from BASE, not historical status changes in X385.

- No change for a design constant inside each cell. There is only one part there. This covers longitudinal-msm, cross-fitted-longitudinal-msm, longitudinal-repeated-crossfit M, long-horizon-ltmle duration, default-simultaneous-bands longitudinal MSM, and the corresponding longitudinal-sdr, longitudinal-incremental-dropout, stochastic-categorical-ltmle and longitudinal-mtp projections. Point models and noncategorical-only routes never use this check.
- No change for the binary-modifier event designs of hazard-msm and hazard-multinode. The indicator and integer dose by time rows have no rounding-size link and the event range is 0 or 1. The same reasoning covers the discrete event designs in the thin studies. The additive binary group and regimen cost model has one connected block. geometry.py checks the distinct row types in cyclic orders on both trees. It does not refit registered records.
- **Undecided.** The stored continuous outcomes are summarized without the scored ranges by level and part. Check V and duration by V in projection-thin-cells rows_ltmle, packed_ltmle, dense50_ltmle, dense100_ltmle and rows_sdr, plus V and d by V in replicate-thin-projections ltmle_jkn. One-group terms cannot change from the scale alone. Include the corresponding controls in the audit.
- **Undecided.** The continuous modifier coordinates are absent for working-model-few-events ltmle_dose, ltmle_large_dose, sdr_dose, ipsi_dose, survival_dose, survival_late, hazard_dose and dose_spread. Check V for kept and today. No changed registered interval ID is established. No study rerun or support revision is inferred from this uncertainty.

## Commands, last lines and limits

Use one numerical thread and the locked 3.13 environment. Run each evidence script from the checkout named by its output prefix using PYTHONPATH=src:. Run check scripts after both sides. The test commands are in evidence/build-2/tests.sh. The original checkout guard and registered-key exclusions remain in force.

| Command or script | Last line or result |
|---|---|
| git clone --filter=blob:none --no-checkout for both repositories, sparse checkouts, git rev-parse HEAD | Both worktree heads and plans match the pins above |
| uv sync --project tmle --python 3.13 --locked --extra dev --no-install-project | + wcwidth==0.9.4 |
| python -c 'import cleverly; print(cleverly.__file__)' on each side | Each resolves to its own src/cleverly/__init__.py |
| red.py on BASE, mutate.py on build | small_loading () red, part_scale passed after restoration |
| pairs.py, check.py | 188 identical records, 4 newly withheld |
| bits.py, cmp | Identical on 42 further fits with 229 estimates, curves, available intervals, support, statuses, warnings and masked and unmasked level details. Includes SDR, IPSI, LTMLE, survival and competing events. |
| options.py, optioncheck.py | 30 pairs, no reopening, 40 new withholdings |
| orders.py, ordercheck.py | 4,608 decisions, 0 lost, 72 added |
| screen.py, screencheck.py | 150 terms, 40 shown BASE, 19 newly held, 10 refusals |
| allorders.py, allcheck.py | 1,800 terms, 490 shown BASE, 231 newly held, 120 refusals |
| refusals.py, geometry.py, cmp | Both comparisons equal |
| git sparse-checkout add by study, records.py, unresolved.py | longitudinal_mtp property-replicates 77000 rows, 60 audit entries across studies |
| python -m pytest -q tests/unit/test_constant_level.py -k 'not whole_family and not level_pair_reader' | 234 passed, 2 deselected |
| Longitudinal memory guards and mixed-node sites | 251 passed, 1 skipped. Includes the 100,000-row working-model memory bound and both reviewed-reader lists. Optional Torch absent. |
| test_estimand_floors.py::TestTheSharedModelChecks | 19 passed |
| CLEVERLY_TEST_TIER=static python -m pytest -q tests/unit | 2 failed, 12427 passed, 1 skipped |
| Same two test_red_cell_ledger.py cases on BASE | 2 failed. Both trees lack continuous_time_longitudinal/longitudinal-rows.csv.gz. Lean size test skipped. |
| ruff check on src, tests/unit, tests/studies, scripts and noxfile.py | All checks passed |
| ruff format --check on those paths plus docs, then changed docs | 3222 files already formatted, 4 files already formatted |
| mypy | Success, no issues found in 418 source files |
| impact.py --body-file with body.md, tests.prose on four pages | PASS with three documented waivers. Prose advice reviewed. |
| offline_docs.py | Sphinx could not import myst_nb. The locked dev environment lacks the documentation extra. No additional installation or inventory download. |
| python -m pytest -q on the 18 other selected files | 812 passed, 274 warnings in 503.76s |
| git diff --check on src, tests/unit and docs | Clean |

The search found 378 candidate files, beyond the 150-file cutoff. selected.txt lists 25 checked paths including the additional joint memory module. not-selected.txt names the 353 remaining candidates outside the focused run. Some are helpers or static checks. The tests.sh and reproduce.sh scripts give the commands. Tests used a single worker per command and one numerical thread, with up to three checks running concurrently. No full suite, package installation, historical label rewrite, registered refit or network documentation build.
