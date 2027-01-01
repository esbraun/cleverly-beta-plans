VERDICT: clear — 0 blockers, 0 majors, 0 minors

No findings. Keep the sentence and the patched assertion. No further fix is needed.

1. The warning is true and useful. The continuous means share outcome rows, and the helper cannot check that overlap.
   In src/cleverly/estimators/mediation.py:1252 the first two blocks are (1,1) and (1,0).
   In src/cleverly/estimators/_mediation_targeting.py:299,679-708 both average predictions over all 400 rows.
   The mediator terms use A=1 and A=0 respectively, but both outcome residuals use A=1.
   Capturing _block_record at line 694 on the test fit gave means 0.794197 and 0.485141.
   Both positive-weight masks exactly matched the 190 treated rows. All 190 overlapped and shared() returned True.
   See src/cleverly/inference/_hidden.py:121-135 for the row check.
   src/cleverly/estimators/mediation.py:1451 retains neither record for continuous outcomes.
   src/cleverly/inference/results.py:2518-2534 returns the warning before policy_contrast can check overlap
   and hidden variance at lines 1178-1196. The fitted helper had no _contrast. The binary helper had one.

2. Both mutations were caught at tests/unit/test_support_reason_text.py:396.
   Removing the warning failed continuous-False only. Removing the missing-record guard failed interventional-True only.

3. All 71 tests passed. No other test or docs page held the older full reason for this case.
   The checks at lines 370, 408 and 440 cover other ratios or helpers.
   tests/unit/test_mediation_result.py:258-268 checks the result method's own reason.

Commands and last lines

- `git rev-parse HEAD` → f4b8a40a29f69c95f28249d14ceddbcd89634284
- `python -c "import cleverly; print(cleverly.__file__)"` → src/cleverly/__init__.py
- `python -` (in-memory fit probe and both mutations, direct test calls) → both interventional FAIL 396
- `python -m pytest -n 2 -p no:cacheprovider --basetemp=../tmp/x352read_84c1 -q tests/unit/test_support_reason_text.py` → 71 passed in 20.79s
- `rg --hidden --no-ignore -U -l 'inputs\s+name\s+no\s+registered|study\s+measured\s+this\s+derived|NO_ROW_DERIVED_REASON' tests docs` → tests/unit/test_support_reason_text.py
- `python tools/plans_check.py` in plans → plans-check: 0 error(s), 5 warning(s)

Limits. The lean checkout omitted 15,326 study artifacts under tests/canonical. Their contents were unavailable.
The five plans warnings predated this report. No registered draw was repeated.
