# RM42a implementation review

Branch `claude/project-thread-3qebl2`, reviewed as `git diff origin/main...HEAD` (226 files).
Scope: plan sections 1-6 (RM42a). Section 9 (RM42b) is out of scope. I edited, committed and pushed
nothing. I ran targeted pytest files and scratch constructor probes only. I did not run the whole suite.

Verdict: the machinery is sound. That covers the record, the five codes, the error plumbing,
pickling, wrapper propagation, the AST construction rule, the comparison kinds and the grid lead
line. It is not mergeable yet. The RM43 merge left about 25 stale F21 and F5 citations (M1 and M2).
Two code-definition conflicts reach users (M3 and M4). The Q4 gate from plan rev 2.1 is unbuilt (M7).

Line numbers are on the branch head at review time.

---

## Major

### M1. Stale F21 citations after the RM43 merge (tmle.py, about 19 sites)

- **Where:** `src/cleverly/estimators/tmle.py`. The `roadmap="F21"` sites are at lines 2138, 2145,
  2152, 2160, 2178, 2193, 2216, 2224, 2231, 2324, 2331, 2338, 2345, 2352, 2359, 2366, 2382, 2389
  and 2403. They sit in `_resolve_arm_indexed_missing_contract` and `_resolve_natural_course_contract`.
- **What is wrong:** after the merge, `docs/roadmap.md` F21 (line 2004) says "This item keeps the
  cross-fitted `DRTMLE` compositions". X53 (line 1420) holds every `TMLE` missing-outcome CV-TMLE
  variant. Main had no id at these sites, and RM42a added F21 to all of them. Each message now
  points users at an item that does not track their gap.
- **Fix, site by site:**

| site | request | correct id |
| --- | --- | --- |
| 2160, 2345 (and 2338) | `cv_evaluation` / fold-evaluated construction | X53 |
| 2178, 2352 | supplied `split_plan` | X53 |
| 2224 | baseline strata | X53 |
| 2324 | natural-course `repeats` > 1 | X53 |
| 2331 | `targeting_scheme="fold"` | X53 |
| 2403 | bounded-continuous stacked natural-course mean | X53 |
| 2138, 2145, 2152, 2193, 2216, 2231, 2359, 2366, 2382, 2389 | linear fluctuation, one-step, `target_weights`, att/atc, weights, cluster | no item holds these. Set `roadmap=None` and add them to Eric's Q4 list, or open parts under X53 |

  Also update the tests and docs that pin F21:
  - `tests/unit/test_refusal_paths.py`, the strata case, pins `roadmap == "F21"` for "No audited
    result covers baseline strata". Change it to X53.
  - `docs/technical-reference/scope-and-refusals.md:143` already says X53 part (e) for strata, so
    the doc and the code disagree today.
  - `scope-and-refusals.md:194` says the message "names F21 or F5". Make it name X53, X50 or X51.
  - Add a test that each cited id's heading text matches the request family. One option: a small
    allowlist that maps each id to its owning module. The literal-heading test only proves that
    the id exists.

### M2. Stale F5 citations after the RM43 merge

- **What is wrong:** F5 (`docs/roadmap.md:2067`) now keeps only C-TMLE ATT/ATC, incremental/MTP and
  CDE, and DR-TMLE ATT/ATC/MTP/incremental and CDE. X50 took the DR-TMLE regimes, MSMs, the natural
  course with missing outcomes, `evaluation=` on the composite, the omitted-variable bound and
  estimated weights. X51 took the matching C-TMLE point estimates. These sites still cite F5 for
  requests that moved:

| site | request | correct id |
| --- | --- | --- |
| `sensitivity/omitted_variable.py:201` (`_DRTMLE_BOUND_REFUSAL`) | DR-TMLE omitted-variable bound | X50 |
| `sensitivity/omitted_variable.py:215` (`_CTMLE_BOUND_REFUSAL`) | C-TMLE omitted-variable bound | X51 |
| `estimators/composite.py:91` (`COMPOSITE_NESTED_REFUSAL`, propagated at `drtmle.py:1247`) | `evaluation=` / nested on the composite | X50 for `evaluation=`. The nested route is F21's second kept claim |
| `estimators/_nuisance.py:1597` | evaluation companion with `delta=` or `intermediate=` | X50 (the delta part is F21) |
| `sensitivity/_simulated_confounding_fixed.py:60` | regimes and MSMs under DR-TMLE / C-TMLE | X50 / X51. `validation-methods.md` already cites X50/X51 for these |
| `sensitivity/_simulated_confounding_request.py:589` | PAR/PAF under non-ordinary TMLE | no F5 kept claim covers PAR/PAF. Cite X50/X51 if they hold it, else `None` plus the Q4 list |
| `study.py:3596`, `study.py:3618` | generic DR-TMLE / C-TMLE blockers | split by target. F5 is correct only for the kept claims |

  These sites remain correct for F5, so leave them: `drtmle.py:1180`, `:1193` and `:1279`;
  `ctmle.py:508`, `:1877`, `:1931`, `:1945` and `:1965`; `study.py:3554` (CDE);
  `_simulated_confounding_incremental.py:44`; `_simulated_confounding_request.py:580` (ATT/ATC).

### M3. ATE on a continuous dose gets two different codes, and neither code fits

- **Where:** `src/cleverly/study.py:2834` (`_continuous_dose_refusal`, axis "arm") codes it
  `inference_gap`. `src/cleverly/estimators/tmle.py:3043` raises `DataError` with
  `api_redirection`. I reproduced both at runtime with the same data.
- **What is wrong:** one request gets two codes, which breaks plan section 3 (one family, one code).
  Neither code fits. No estimate exists, so `inference_gap` does not apply. The alternatives are a
  `Shift` policy mean and an MSM. Each answers a different question, so `api_redirection` ("the
  same estimand elsewhere") does not apply either. The MSM alternative also fails as written:
  `MSMProjection(MSM.linear())` raises `invalid_declaration` with "needs a declared integration
  grid; pass doses=".
- **Fix:** use one code at both sites. `different_estimand` is the best fit, because the ATE
  contrast is not identified as a pathwise target for a continuous dose. Say in the alternative
  that the alternative changes the question, and write it as `MSM.linear(doses=...)`. Add a test
  that pins the code from both entry points.

### M4. `inference_gap` used where the whole fit is refused

- **What is wrong:** the `RefusalReason.INFERENCE_GAP` docstring, `scope-and-refusals.md` and
  `capabilities.md` all define `inference_gap` as "the estimate exists, its interval does not".
  These sites refuse before any estimate exists:
  - non-pathwise continuous-dose targets: `study.py:2834` and `:2855`, `interventions/policy.py:1235`
    and `:1311`, `longitudinal/regimen.py:1142`. No estimator of the point exists either.
  - estimated declarations: `interventions/base.py:597` (`_ESTIMATED_DENSITY`), `:658`
    (`_ESTIMATED_RULE`) and `:706`; `interventions/policy.py:178`; `msm.py:324` and `:366`.
  - stacked `repeats > 1`: `estimators/tmle.py:2201` and `:2324`. These refuse the whole fit, and
    X53(b) frames the gap as a missing point argument.
- **Fix:** recode these sites to `implementation_gap`, or `different_estimand` for the non-pathwise
  targets. The other route is to amend the definition so that `inference_gap` also covers "a point
  exists only with a plug-in, which we refuse because it has no inference". Both are valid. The
  code table and the published definition must agree, and today they do not.

### M5. Roadmap ids on codes that the roadmap says are not gaps

- **What is wrong:** the RM42a roadmap preamble says only `implementation_gap` and `inference_gap`
  rows belong on the roadmap. These sites carry ids on other codes:
  - `different_estimand` with an id: `estimators/ctmle.py:501` (`_POLICIES_REFUSAL`, F5), `ctmle.py`
    near line 1868 (incremental, F5), `interventions/learned.py:119` (X11), `study.py:3637` (P1).
  - `api_redirection` with an id: `estimators/tmle.py:2993` (X57), `interventions/base.py:580` (X57).
- **Fix:**
  - F5 lists C-TMLE with incremental and MTP as a kept regularity claim. That makes the
    `ctmle.py:501` and `:1868` sites `implementation_gap`. The estimand (the policy mean) does not
    change with the candidate g. What fails is collaborative consistency, so this is not a
    different question.
  - For the X11, P1 and X57 sites, decide per site: drop the id, or change the code to a gap code.
  - Then add an assertion to `test_refusal_codes.py`: `roadmap is None` unless the code is
    `implementation_gap` or `inference_gap`.

### M6. The docs still say `TypeError` after the class change

- **Where:**
  - `docs/technical-reference/scope-and-refusals.md:98`: "`LTMLE` raises `TypeError` for
    `incremental=`".
  - `scope-and-refusals.md:101` (IPSI) and `:105` (SDR): "raises `TypeError` at construction".
  - `docs/technical-reference/longitudinal-tmle.md:1052` and `:1233`.
- **What is wrong:** RM42a changed these constructor refusals to `MethodConfigurationError` or
  `CapabilityError`. I confirmed this at runtime with `SDR({'a': (1, 1)}, alpha=...)` and the
  matching IPSI and LTMLE calls. The docs now name the wrong class.
- **Fix:** name the new class and the code on each line. Run `python -m tests.prose` and refresh
  the ledger.

### M7. The Q4 gate is not settled, and its test does not exist (merge-gating)

- **Where:** RM42-plan rev 2.1, Major 3, and TRACKER row 17 ("Merge waits on Eric's
  roadmap-item decision").
- **What is wrong:**
  - The plan requires a test that each `IMPLEMENTATION_GAP` message contains its roadmap id or the
    fixed no-item sentence. That test does not exist, and the fixed sentence is not in the code.
  - Today 64 of 126 `implementation_gap` sites have `roadmap=None`, so their messages say nothing
    about tracking.
  - The `RefusalReason.IMPLEMENTATION_GAP` docstring in `src/cleverly/_refusal.py` says "The
    message names the roadmap item", which is false for those 64 sites.
- **Fix:**
  - Get Eric's Q4 decision. Then add the fixed sentence in `Refusal.message()` for a gap with no
    id, or assign ids.
  - Add the test.
  - Correct the docstring.
  - M1 and M2 add sites to the no-id list, so settle those first.

### M8. The `second_moment` band raise is still a built-in `ValueError`

- **Where:** `src/cleverly/inference/multiplier.py:477`.
- **What is wrong:** the code table says `inference_gap` as a `CapabilityError`, but the raise is
  still a plain `ValueError`. A user reaches it from a stacked natural-course result, so this is
  not a malformed-argument raise. The built-in-raise AST scan misses it because `REFUSAL_VOCABULARY`
  lacks the plan's m-c additions: "are not combined", "does not support", "not pathwise", "has
  no" and "only".
- **Fix:** raise `CapabilityError(reason=INFERENCE_GAP, ...)`. Add the m-c terms to
  `REFUSAL_VOCABULARY` and triage what the wider scan finds. `BUILTIN_ALLOWED` already lists
  `_SECOND_MOMENT_CLUSTER_REFUSAL`. Check that the allowlist entry does not hide this site.

### M9. No progress file, so deviations from the code table go unrecorded

- **Where:** plan section 3.1, step 3, requires `RM42-progress.md` with deviation records. The file
  does not exist.
- **Example of an unrecorded deviation:** the censoring-return and recurrent-event refusals at
  `src/cleverly/longitudinal/data.py:2432` and `:2485` keep the default `invalid_declaration`. The
  code table assigns `different_estimand`.
- **Fix:** add the file with one row per deviation, or recode the sites to match the table.

---

## Minor

- **`src/cleverly/_refusal.py`, `Refusal.message()`.**
  - `self.roadmap not in self.condition` is a substring test. A condition that names F21 hides an
    F2 id, and X5 matches inside X53. Use `re.search(rf"\b{re.escape(id)}\b", condition)`.
  - The class docstring says a condition opens with a capital letter or an identifier. In fact 229
    of 366 coded literal conditions open lowercase, because they are spliced into longer messages.
    Correct the docstring or the conditions.
- **`sensitivity/omitted_variable.py`, `_MISSING_TREATMENT_BOUND_REFUSAL`:** the text names X9, but
  `roadmap=None`. Set `roadmap="X9"` so that the record and the text agree.
- **`data/known_mechanism.py:79`, `KNOWN_CTMLE_REFUSAL`:** coded `different_estimand`. The question
  (the ATE) is unchanged, and only the method changes. Recode it `api_redirection`.
- **`sensitivity/evalue.py`, `_reject_unusable_baseline`:** recodes to `invalid_declaration` and
  drops the inner refusal's alternative ("fit rr as an estimand"). Propagate the inner record with
  `from_refusal`.
- **`methods.py:714`, "unsupported tmle option(s)":** coded `api_redirection`. An unknown option
  name is a malformed declaration, so recode it `invalid_declaration`.
- **IPSI against SDR, the no-fluctuation refusals:** IPSI uses `invalid_declaration` and SDR uses
  `api_redirection` for the same request family (`alpha=`, `max_iter=`, `tol=` on an estimator with
  no fluctuation). See `scope-and-refusals.md:101` and `:105`. Pick one code.
- **`tests/unit/test_refusal_codes.py`, the pickle tests:** they cover `CapabilityError`,
  `DataError`, `NotFittedError` and `_EValueRefusal` only. Parametrize the test over every
  `CleverlyError` subclass, including `MethodConfigurationError`, `LongitudinalError` and the base
  class, so that a new subclass with an extra `__init__` argument fails it.
- **`tests/unit/test_refusal_paths.py`, the wrapper tests:** they pin the prefix
  "The context record.: ", which enshrines the ".:" join. Strip the trailing full stop in the
  wrapper join, and pin "The context record: ".
- **`tests/unit/test_method_evidence.py`, the synthetic no-property-cell test:** it calls the
  checker only. Render the grid row through `document.py` in the same test, so that a renderer
  regression in the "comparator-backed:" cell fails it.
- **Grid cells:** they show "comparator-backed:" but not the comparison kind. This is optional.
  The agreement table carries the kind already.
- **`scope-and-refusals.md`, the simulated common-cause row:** it says "six compositions". The code
  refuses seven, because missing treatment is separate. Correct the count.
- **`scope-and-refusals.md`, the stacked `n_bootstrap` row:** it cites F2, but the natural-course
  code cites X55. Make them agree.

---

## Checks that passed

- **Comparison kinds:**
  - All 55 registry kinds match `RM42-comparison-kinds.md`. I spot-checked 10 against the study
    sources.
  - `canonical_longitudinal_incremental` is "matching implementation", and that is correct. The
    comparison uses the same one-step estimator, the same folds, and pairs exactly below 1e-10.
  - It is not in `registered()` yet, because no artifacts exist.
  - Override keys are validated against `equivalence.csv`.
- **Alternatives that I ran:**
  - The IPSI two-node alternative for incremental plus intermediate runs
    (`tests/unit/test_ipsi_e2e.py:190`).
  - The `ModifiedTreatmentPolicy` alternative fits.
- **Wrapper propagation:** `reduced.py`, `learners/crossfit.py`, longitudinal, and simulated
  confounding keep the inner record's code, alternative and roadmap.
- **Joblib:** an error re-raised across a joblib worker keeps its record.
- **Persistence:** the assessment-cache round trip persists records. Capability rows are recomputed
  after load and agree.
- **Codes and ids:**
  - The `_refuse_replay` codes match the table.
  - The X47-X57 ids on the merged simulated-confounding and missingness sites are correct.
- **Messages:** none of the about 70 messages I sampled doubles a roadmap mention.
- **RM42b leakage:** none found. The diff ships no section 9 material.
