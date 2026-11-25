# Docs review: scope, verdicts and hard stops

Slice: `docs/technical-reference/scope-and-refusals.md`, `natural-extension-verdicts.md` and
`hard-stop-review.md` in esbraun/cleverly-tmle at origin/main `d30703e`. Line numbers refer to
that commit.

## Method and caveats

- Static review only. I read the three pages in full and checked each refusal, count, default and
  roadmap id against `src/`, `tests/unit/test_refusal_codes.py`, `docs/roadmap.md` and
  `docs/roadmap-delivered.md`. I did not import the package (dependencies are not installed here),
  so nothing was probed at runtime, and I did not run any tests.
- The clone is shallow (history from 2026-11-13). Commit pins older than that (`bb7a0ce`,
  `6a55f038`, `4ce96cda`) are unverifiable from here. They are not reported as wrong.
- S3's count of `implementation_gap` rules was derived by reading the rule table, not by running
  it. Treat the exact number as a guess to confirm; the page text is wrong either way.
- Findings marked (guess) rest on inference from code rather than a test that pins them.
- Pure style is skipped.

## Counts

| kind | count |
| --- | --- |
| STALE | 7 |
| MISSING-USE | 7 |
| MISSING-PAGE | 4 |
| **total** | **18** |

Sizes: S = a line or paragraph edit, M = a new table or section, L = a new page or a page rewrite
plus a test that ties it to code.

Suggested natural groups for roadmap rows:

1. **Refresh the scope page's counts and defaults**: S2, S3, S4, S7, S5, S6.
2. **Tuned-cap compositions**: S1, M1, M2 (DoseResponse label), P1.
3. **Refusal indexes for shipped estimators**: M3, M4, M5, M6, M7, P2, P3.
4. **Verdict page after the audit**: P4.

---

## STALE

### S1. "Cap fitted from data" contradicts the shipped data-tuned caps
- **kind**: STALE. **size**: M.
- **page**: `scope-and-refusals.md:838`; the same claim appears at
  `point-treatment-tmle.md:2630`.
- **evidence**: `src/cleverly/interventions/tuning.py` (`DoseQuantile`, `SupportBoundary`),
  `src/cleverly/estimators/_tuned_policies.py` (`refuse_tuned_compositions`),
  `src/cleverly/interventions/policy.py`. Roadmap X40e and X75 describe the shipped
  data-tuned cap and its composition refusals.
- **problem**: the row says a cap fitted from the data is refused. A tuned cap is now a shipped
  option, with its own estimand wording, and it refuses only specific compositions.
- **fix**: rewrite the row to say which tuned caps run, link the tuned-cap section (see P1), and
  keep only the compositions `refuse_tuned_compositions` still refuses.

### S2. Cluster interval floors are 10 and 20 on the page, but the code has per-status floors
- **kind**: STALE. **size**: S.
- **page**: `scope-and-refusals.md:141`.
- **evidence**: `src/cleverly/_inference_status.py` (~170): `CLUSTER_INTERVAL_FLOORS` holds 6/8/6/4
  for the four estimator families. `DEFAULT_POINT_INTERVAL_CLUSTERS=10` and
  `DEFAULT_LONGITUDINAL_INTERVAL_CLUSTERS=20` are the defaults, not the floors.
  `MINIMUM_T_REFERENCE_CLUSTERS=3` and `FEW_CLUSTER_THRESHOLD=40` also apply.
- **problem**: the page presents the defaults as the floors, and it does not mention the
  `few_cluster_estimand_plugin` status.
- **fix**: state the floors per family from `CLUSTER_INTERVAL_FLOORS`, name the defaults
  separately, and add the missing status (see M2).

### S3. "Fourteen stops" and "four implementation_gap" do not match the rule table
- **kind**: STALE. **size**: S.
- **page**: `scope-and-refusals.md:878-881`.
- **evidence**: `src/cleverly/sensitivity/_simulated_confounding_request.py`: `_FIT_WIDE_RULES`
  has 18 rules. At least six carry `implementation_gap` (count read statically, guess to
  confirm).
- **fix**: replace the hard-coded counts with the current ones, or drop the counts and link the
  rule table. A test that compares the page's number to `len(_FIT_WIDE_RULES)` would stop it
  drifting again.

### S4. "Censored and survival fits report unavailable" is out of date
- **kind**: STALE. **size**: S.
- **page**: `scope-and-refusals.md:920`.
- **evidence**: `src/cleverly/validation/_sampled_refute.py`, `_planned_refits.py` and
  `_refute_checkpoint.py` replay survival and continuous-time fits (delivered under X106 part H,
  cleverly-tmle #743).
- **fix**: say which survival and continuous-time fits replay and which still report
  unavailable. Check against `refute.py` (`_PLAN_REFUSING_TESTS`).

### S5. Verdict page count "forty-two" but there are 47 rows
- **kind**: STALE. **size**: S.
- **page**: `natural-extension-verdicts.md:3`.
- **evidence**: the table runs (a) to (au), which is 47 rows.
- **fix**: correct the count, or remove it.

### S6. Hard-stop F3(b) says it "moves X91 (d)"
- **kind**: STALE. **size**: S.
- **page**: `hard-stop-review.md:139`, and again at `:177`.
- **evidence**: X91 is delivered (`docs/roadmap-delivered.md`), and the (d) part shipped. The
  stop it describes should be re-read against the shipped behavior.
- **fix**: reword both lines to describe the current behavior. If the refusal still exists, name
  its roadmap id.

### S7. (nit) default `nu2_estimator` on the page
- **kind**: STALE. **size**: S.
- **page**: `scope-and-refusals.md:165`.
- **evidence**: the default in `src/` is `"auto"`.
- **fix**: change the stated default to `"auto"` and say what it picks.

---

## MISSING-USE

### M1. X64 and X75 ids and RM25/27/28 links are missing from the tuned-cap rows
- **kind**: MISSING-USE. **size**: S.
- **page**: `scope-and-refusals.md:827-835`, and `:830`.
- **evidence**: the refusal constants in `estimators/_tuned_policies.py` carry roadmap ids
  (R-e3, X75). `tests/unit/test_refusal_codes.py` ties ids to roadmap headings.
- **fix**: add the ids and links so a reader who hits the message can find the row.

### M2. Inference statuses without a row on the scope page
- **kind**: MISSING-USE. **size**: M.
- **page**: `scope-and-refusals.md` (status section around `:141`).
- **evidence**: `_inference_status.py` defines 17 statuses in `InferenceStatus`. The page does not
  list `few_cluster_estimand_plugin` or the `DoseResponse` `low_dose_support_plugin` label (the
  other status gaps should be read off the Literal; I did not enumerate them all).
- **fix**: add a table of all 17 statuses with one line each, or link `inference.md` if it already
  lists them. A test that compares the table to the Literal would keep it complete.

### M3. Known-score ATT and ATC refusals are not indexed
- **kind**: MISSING-USE. **size**: S.
- **page**: `scope-and-refusals.md` (no row).
- **evidence**: `src/cleverly/data/known_mechanism.py` refuses ATT and ATC with
  `conditional_form="known_score"` (X35).
- **fix**: add one row that states the refusal and the alternative.

### M4. The multi-arm table omits estimators that take only two arms
- **kind**: MISSING-USE. **size**: S.
- **page**: `scope-and-refusals.md` (multi-arm table).
- **evidence**: `src/cleverly/interventions/base.py` and the estimators' arm checks. (Guess:
  the exact list needs a pass over each estimator's declaration check.)
- **fix**: add a row for each estimator that refuses more than two arms, with the alternative.

### M5. Separable simulated_confounding and generated-outcome refusals are not indexed
- **kind**: MISSING-USE. **size**: M.
- **page**: `scope-and-refusals.md:878-881`; `hard-stop-review.md` F13.
- **evidence**: `src/cleverly/sensitivity/_simulated_confounding_longitudinal.py` (refusal
  constants), `_simulated_confounding_continuous.py`.
- **problem**: F13 omits the separable, node-law and clustered refusals.
- **fix**: add them to F13 and to the scope page's rule table.

### M6. Sampled-refute, checkpoint and planned_refits refusals are not indexed
- **kind**: MISSING-USE. **size**: M.
- **page**: `scope-and-refusals.md:920` (neighbourhood).
- **evidence**: `validation/_sampled_refute.py`, `_planned_refits.py`, `_refute_checkpoint.py`,
  `refute.py` (`_PLAN_REFUSING_TESTS`).
- **fix**: add a table of what each of these refuses and what to call instead.

### M7. F2 omits the ContinuousSurvivalTMLE bootstrap
- **kind**: MISSING-USE. **size**: S.
- **page**: `hard-stop-review.md` F2.
- **evidence**: `src/cleverly/longitudinal/` continuous-survival estimator and its bootstrap
  interval code (see P3).
- **fix**: add the estimator and its bootstrap refusal to F2.

---

## MISSING-PAGE

### P1. No table of tuned-cap refusals
- **kind**: MISSING-PAGE. **size**: M. Combine with S1 and M1.
- **evidence**: `estimators/_tuned_policies.py` (`refuse_tuned_compositions`), `tuning.py`.
- **fix**: add a section to the scope page (or `point-treatment-tmle.md`) that lists each tuned
  cap, the compositions it refuses, the reason code, and the roadmap id.

### P2. No SurvivalDRTMLE refusal table
- **kind**: MISSING-PAGE. **size**: M.
- **evidence**: `src/cleverly/longitudinal/drift.py:1172-1324` raises the refusals;
  `longitudinal/collaborative.py` is the neighbouring estimator.
- **fix**: add a table (condition, reason code, alternative, roadmap id) to the scope page or
  `dr-tmle/`. Link it from the scope index.

### P3. No ContinuousSurvivalTMLE refusal or status page
- **kind**: MISSING-PAGE. **size**: M.
- **evidence**: `continuous-time-survival.md` covers the estimand. Its refusal list is not tied
  to the code. The status labels it returns are not in the scope page.
- **related note for the reviewer of that page**: `continuous-time-survival.md:593-620` still
  lists the infinite-jump refusal, although #732 bounds the combined hazard jump with a warning
  (Eric, 11-20).
- **fix**: add a refusal and status table, and have a test compare it with the code.

### P4. The verdict page has not been closed or extended
- **kind**: MISSING-PAGE. **size**: L.
- **page**: `natural-extension-verdicts.md`.
- **evidence**: it records an audit as of its date; many of the compositions it judges have
  shipped since (see the delivered roadmap), and compositions added since 2026-10-25 have no
  verdict.
- **fix**: decide whether the page is a dated audit or a living index. If dated, say so at the
  top and link the live refusal index. If living, add a row for each composition shipped since
  and tie the rows to `Refusal` records.

---

## Not checked

- Row-by-row verdicts (a)-(au) against the code were checked by sampling the ones that name a
  refusal, not by exhausting every row.
- Examples, user-guide and getting-started pages that link into these three pages were not
  read.
