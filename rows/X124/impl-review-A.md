# X124 PR A implementation review

Commit `64ac75a` on branch `x124-a` (one commit on `d30703e`), against plan rev 2 section 3
"PR A" (A1, A2) and plan-review F1, F3, F8, F13, F14, F16.

## Verdict

**Merge.** Optional follow-ups below; none blocks.

Counts: blocker 0, major 0, minor 4, nit 3.

## What was checked, and held

1. **Refactor of `_refuse_separable` keeps every record.** `CleverlyError.__init__` builds
   `Refusal(code, condition, alternative=, roadmap=)` from the parts, and `from_refusal` stores
   the record, so the two forms are equal when the fields are. Run against both trees (`git
   archive d30703e src` into scratch, the same script on each, pickled `(type, reason, condition,
   alternative, roadmap, str(e))`): engine refusal on SDR and on iterated-mean LTMLE, targeting,
   eliminated, eliminated + `n_bootstrap`, later covariates, later covariates + `n_bootstrap`,
   `n_bootstrap` alone: **identical**. The multinode (H18) branch was compared by text: same
   condition and alternative, still no roadmap (the old raise passed none), and
   `tests/unit/test_hazard_refusals.py:614` pins its sentence. Branch order is unchanged: engine,
   targeting, learned/msm, then the three data branches in the old order, then the settings loop,
   so a data refusal still wins over a setting (the `+ n_bootstrap` cases confirm).
2. **`available_methods`.** The override reads `self.functional.interventions`, which the regimen
   branch of `_identify_longitudinal` sets to `estimand.regimens` for `RegimeMean`,
   `RegimeContrast` and `MSMProjection` on `LongitudinalTreatment`, `TimeToEvent` and `LongPanel`.
   Probed: `RegimeMean` and `RegimeContrast` on the heart-failure `TimeToEvent` (five methods carry
   `SEPARABLE_METHOD_REFUSAL`, `tmle` available, `drtmle`/`collaborative_tmle` keep their own
   records); `LongitudinalTreatment` built from `survival_law(causes=2)` (tmle available) and from
   `survival_law(causes=2, with_l2=True)` (tmle unavailable, `inference_gap`), so the
   later-covariate branch is reachable from a study and works. `grid="continuous"` refuses a
   Separable at identify, before `_continuous_methods`. `study.data` is the design's
   `LongitudinalData` with `eliminate=` already applied (`study.py:1397`, `:1776`, `:2017`), the
   same object the fit reads. Non-separable plans skip the block (`declares_separable` is false),
   and the static-plan control test confirms the five methods stay available. The estimate gate
   (`IdentifiedEffect._method`, `study.py:6871-6905`) reads the same records, so
   `estimate(method="sdr")` on a separable plan now refuses at the gate with
   `"method 'sdr' cannot estimate RegimeMean: a Separable regimen needs ..."` and the method-spec
   alternative instead of reaching the fit; that is the intended agreement.
3. **Identification record.** Only `_identify_longitudinal` selects it, first in the chain, and
   only when `declares_separable`; every other plan keeps its record object. Consumers of
   `identification.assumptions` (`study.py:6554` summary lines, `_summary/_setup.py:627`,
   `longitudinal/_summary.py:1004`, `_point_summary.py:846`) only print; no fingerprint, cache key
   or equality check reads the assumptions. Mixing a Separable with a tilt, MTP or policy is
   refused at fit (H20 and the companion check), so precedence over those records hides no
   reachable reading. The two statements match `longitudinal-tmle.md` "Separable effects"
   (components $A_Y$, $A_D$ set to different levels; dismissible conditions $\Delta 1$, $\Delta 2$
   of Section 5.1); "(Delta 1 and Delta 2)" names both jointly, so their order is not at stake.
   The plain sentence "fails ... when an unrecorded cause affects both events" agrees with
   `docs/user-guide/survival.md:480-483`. The reference string matches `docs/references.md:2845`.
   F3's dropped third statement is not reintroduced as a condition.
4. **Tests and mutations.** `tests/unit/test_separable_effects_law.py` and
   `tests/unit/test_setup_summaries.py`: **171 passed** (`-n 2`, 240 s). Mutation 1, override
   disabled (`if False and declares_separable(...)` in `available_methods`):
   `test_the_method_table_gives_the_separable_refusal_the_fits_raise` and
   `test_an_eliminated_cause_makes_tmle_unavailable_with_the_fit_refusal` **fail**; the static
   control passes, as it should. Mutation 2, separable identification not selected:
   `test_every_statement_reaches_the_condition_it_names[regime_separable]` **fails**. `study.py`
   restored both times, sha256 `f971f57b...6aa6d67` verified, `git status` clean.
5. **Docs tests.** No `tests/unit/test_documentation_*.py` reads the methods table, the condition
   vocabulary or the separable record. The notebook's execution stamp digests stored bytes, not a
   re-execution, so the stale stored output (finding 5) does not fail the fast tier.
6. **Tooling.** `ruff check` and `ruff format --check` on the 8 changed files: clean. `mypy` at
   the project config (`files = ["src/cleverly", "scripts"]`): "Success: no issues found in 265
   source files". The test-file errors a direct `mypy <files>` reports (lines 679 and 826 of the
   law test) are pre-existing lines outside the configured scope.

## Findings

### 1. minor. `MSMProjection` with a `Separable` still lists `tmle` as fitting, and no spec fits

Evidence. `s.identify(MSMProjection(MSM.linear(), regimens={"high": 2, "none": 0, "split": sep},
horizons=(90,)))`: `tmle True None` in the table; `estimate(method=TMLEMethod(hazard, one_step))`
raises `implementation_gap` "a Separable regimen is not combined with a learned regimen or a
marginal structural model. X91 ...". Plan-review F1 named the learned/`msm=` branch beside the
data branches; plan rev 2 lifted only the data branches, and the table and fit disagree here as
they did for the five methods. It is decided by the estimand (`self.functional.msm is not None`),
so the table can know it.

Remediation. Lift the learned/msm branch's record into a constant in `separable.py`, raise it from
`_refuse_separable`, and in the override set `tmle` unavailable with it when
`self.functional.msm is not None`; add one table test. Or record it as a known gap in the PR
description if it is left to X91.

### 2. minor. A panel with one cause (or more than two) lists `tmle` as fitting

Evidence. Heart-failure frame with `event` collapsed to one cause and `causes=None`: table `tmle
True`; the hazard one-step fit raises `DataError` "a Separable regimen needs exactly two causes
... this panel holds 1". Data-determined, from `resolve_separable`, outside the three branches the
plan lifted.

Remediation. Either add the cause count to `separable_data_refusal` (keeping the fit's order:
`resolve_separable` runs where it runs now, so check which raises first before moving it), or
note it in the PR as out of scope. Not required by the plan.

### 3. minor. The table test covers one of three data branches (F16)

Evidence. Only `eliminate=` is tested through `available_methods`. Later covariates are tested
only as function-equals-fit, and multinode is not tested through the new function at all (H18's
sentence is pinned in `test_hazard_refusals.py:614` on the fit). F16 asked for one study plan per
branch making `tmle` unavailable with the fit's code. The later-covariate route works (probe in
check 2), so the test is cheap.

Remediation. Add a `LongitudinalTreatment(**survival_law(causes=2, with_l2=True).fit_columns())`
study case asserting `tmle` unavailable with `inference_gap`, and a multinode competing-risk
design asserting `api_redirection` with the H18 record.

### 4. minor. The separable notebook's stored output misstates until X120 (c) lands

Evidence. `docs/examples/separable-effects.ipynb` cell `identify` stores four conditions, six
fitting methods and note [2] "6 other methods"; after this commit the summary prints six
conditions and one fitting method. `identify-reading` says "The supplement plan adds three",
while the code adds two rows (the third point, no unrecorded common cause, is now inside the
dismissible row's sentence). The plan assigns the re-execution to X120 (c); no other notebook or
reader page holds a separable identify summary (`Separable(` appears only in that notebook,
`survival.md` and `longitudinal-tmle.md`, none with a stored table).

Remediation. Name the dependency in the PR description, and tell X120 (c) that the narration
should count two added rows, or say the dismissible row includes the common-cause failure.

### 5. nit. `scope-and-refusals.md` "Separable effects" describes the fit only

The first row ("a `Separable` on `SDR`, `IPSI`, ...") is still true. The study table now gives
the same record with a method-spec alternative, and `estimate(method="sdr")` refuses at the
gate. Nothing misstates; one sentence under the table saying `available_methods()` lists these
records would help a statistician reading the page. Optional.

### 6. nit. Override replaces any earlier `tmle` reason

When `_sequential_methods` already marks `tmle` unavailable and the data refusal also applies, the
override replaces that reason with the separable one. No reachable case was found where the fit
would raise the other reason first; flagging only so a later reader knows the replacement is
deliberate. A comment line would do.

### 7. nit. Local import inside `available_methods`

`from .longitudinal.separable import SEPARABLE_METHOD_REFUSAL, separable_data_refusal` is a
function-local import. `study.py` already imports `.longitudinal.estimator`, which imports
`.separable` at module level, so a module-level import would not add a cycle (F13). Style only.
