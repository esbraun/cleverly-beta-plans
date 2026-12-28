# X351: check of the independent review of the finished change

Checked: cleverly-tmle `52d55c52100a` against its merge base `56342e9b77fa`. The review is [independent-review.md](independent-review.md) at `8a6bb3a017dd`. "Repaired" is the change with
[repair.patch](evidence-review/repair.patch) on top.

**Recommendation: take the patch, then merge. No blocker is left.** Every number that was rerun came out the same. One finding is a major (1) and five are minors. The patch closes 1, 2 and 3.
The hold stays until the patch is on the branch.

| finding | their rating | verdict | checked severity | new or older | must close before the merge |
| --- | --- | --- | --- | --- | --- |
| 1 a shift hides an unsolved hazard equation | blocker | confirmed | **major** | older: the merge base gives the same two fits | **yes**, by the patch |
| 2 Newton moves beyond the plan's criterion | blocker | confirmed | minor | older. New: the claimed range | closed by the patch |
| 3 solved under default Newton, not met under a rule | major | confirmed, only when the whole design is scaled down | minor | new | closed by the patch |
| 4 the bound omits the solved exception | minor | confirmed | minor | new | yes, text |
| 5 docstrings of the old rules | minor | confirmed | minor | new | yes, text |
| 6 a last-iterate ranking passes the tests | minor | confirmed | minor | new | yes, one test |

## 1. A shift hides an unsolved hazard equation

Confirmed with [finished_hazard.py](evidence-review/finished_hazard.py): 120 subjects, eight of them with the feature, no event and weight 0.001, `scaled_var`.

| | feature 0/1 | feature 1/2 |
| --- | --- | --- |
| merge base | 0.2170, 20,000 steps, not converged | **0.0058**, 0 steps, **converged** |
| the change | 0.2170, 20,000 steps, not converged | **0.0058**, 0 steps, **converged** |
| repaired | not run to its end; not converged when stopped after 2 steps | 0.2152, 13 steps, not converged |

The SE is 0.90, so the estimate moves by 0.23 standard errors and nothing warns.

- *Why a major.* It is a false verdict, and the change claims that a coding cannot cause one.
- *Why no blocker.* It needs a declared rule, an event-free group, a weight 1,000 times below the others and `alpha` at 0.9999995, a thousand times closer to 1 than the default. With either the usual weights or the usual `alpha` both codings read unconverged. A larger shift does not help it: at 100
  the rank check refuses the model. The merge base has the same fault.
- *The second example* (three clusters, `tol=4e-11`) is real and harmless: 64 and 63 steps, estimates equal to 8 decimals. Repaired, both take 67.

**Repair, tried.** When the joint ratio is above one and the relative score is at most the fixed tolerance, the rule reads the bound of the point fit, `L √(sᵀG⁺s)`, with `G` and `L` from the covariate at the current hazards. Only then does it count as solved.
The relative score never exceeds that bound (largest quotient 0.35 over 534 steps), so it is a cheap screen, and the matrix is built only on the few steps that pass it. The initial `G` still serves `sample_size` and the metric.
A reported `rule_ratio` above one is now the joint ratio alone, which no coding moves.

## 2. Newton's inner exits

Confirmed ([finished_repro.py](evidence-review/finished_repro.py) `newton`), largest move of any coefficient over 6 seeds, in standard errors, the same under both rules:

| whole design times | one column: change | one column: repaired | four columns: change | four columns: repaired |
| --- | --- | --- | --- | --- |
| 1e-2, 1e-3 | 4e-13 | 4e-13 | 1e-12 | 1e-12 |
| 1e-4 | 4e-13 | 4e-13 | 1.7e-6 | 6e-13 |
| 1e-5 | 1.5e-5 | 1e-13 | 3.5e-6 | 5e-13 |
| 1e-6 | 1.8e-5 | 1e-13 | 3.5e-6 | 3e-13 |

No reader can see 2e-5 of a standard error, and the interval's level does not feel it. So this is a minor. It does cross the 1e-6 of section 2a.4 inside the range of section 1, where the check of the plan had judged that text was enough. That judgement was wrong for the range as written.

**Repair, tried.** For a free basis, the ruled solver runs the inner Newton solve on the whitened columns and maps the step back. The tolerance is `min(tol, 1e-12) / L`. The default solver is another function and keeps its bits.

## 3. Solved under default Newton, not met under a rule

Confirmed (`finished_repro.py solved`, 40 seeds a cell). It needs the whole design, intercept included, times 0.01 or less: 3 or 4 of 40 fits then read unmet although default Newton is solved. At the usual size, and with one column alone times 0.01 or 1e-4, it was 0 of 40 in every cell: two laws, rows or 2 and 3 clusters, both rules.
The harm is a false warning on a solved fit, so it is a minor.

**Repair.** The one of finding 2, because the tolerance is divided by `L`: 0 fits unmet in all 80 cells, the smallest scale included, where default Newton itself solves 12 or 29 of 40.

## 4 to 6

- **4.** Confirmed. `point-treatment-tmle.md:1019` and `:1333`, and the `C` row of `longitudinal-tmle.md:1558`, state the bound without the exception. Write "when the joint inequality itself holds; a fit accepted as solved has a residual at solver tolerance instead".
- **5.** Confirmed at `methods.py:860` and `:890`, and `iterative.py` on `thresholds`. Take the review's wording: thresholds are per-column diagnostics, `rule_ratio` decides, the best iterate of a projection is ranked by the whitened norm.
- **6.** Confirmed ([finished_last.py](evidence-review/finished_last.py)): with a ranking that always takes the last iterate the coding test still passes. The shipped ranking is right: the independent minimum of `√(sᵀA⁻¹s)` is at step 5, the reported one. Add that as a test, with `-iterations` as the mutation.

## What the review missed

The default test of the hazard walk (`relative`) has the same hole on the input of finding 1: 0.2170 unconverged against 0.0058 converged. The plan keeps that path bit for bit, and the merge base does the same, so this change need not repair it. Say so in the range of the claim in plan section 1 and
in `longitudinal-tmle.md`. A repair would change only the verdict and the stop of such fits. It can be a small row of its own.

## Tests of the patch

It touches `_basis.py`, `iterative.py` and `hazard.py`, one row of `longitudinal-tmle.md`, and the two test modules of the row.

- Four new tests: each repair and a mutation of it. All four fail when `src/` is put back to `52d55c52100a`.
- The two modules of the row pass (126). So do 655 tests of the stopping rules, the step bound and the best iterate, and 308 of the hazard and working-model routes. These two sets ran before the last edit, which changed one docstring line break and one docs row.
- The static tier gives the same list of failures with and without the patch. They come from the lean checkout, which lacks the study files, so CI has to give that verdict.
- [finished_same.py](evidence-review/finished_same.py): 68 fits are equal byte for byte with and without the patch. They are the four scales under three schemes with the default, one-step and bounded solvers, arm means, and longitudinal fits with ordinary hazard rules.
- What it moves: projections under Newton with a declared rule or `iterate="best"`, by about 1e-12 standard errors at usual codings, and hazard fits that end by the solved test, by a few steps.
- Ruff and mypy pass on the files it touches. The study replay was not run. No registered study uses these routes by the plan's section 5.

## Repeat

If the patch is taken unchanged, no repeat of the independent review is due. The row's own implementation review reads the patch as part of the change, because its author wrote and tested it alone. If it is changed in `src/`, a short repeat reads that difference. Findings 4 to 6 close with text and a test.
