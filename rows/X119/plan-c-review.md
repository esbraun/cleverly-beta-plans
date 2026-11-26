# X119 (c) plan review, 2026-11-26

Opus medium review of `plan-c.md`. Verdict: implement after changes.

1. Major: g-computation takes `Targeting(q_bounds=...)` (methods.py:3087); linear point-only foil on revenue fits in 0.1 s (-0.2118 / +0.3028 against LTMLE -0.3536 / 0.0998, truth -0.3122 / 0.1254); interval withheld. Add it.
2. Major: SDR fit (14.5 s) matches LTMLE to 4 dp and teaches nothing ("do not add an estimator only as a reference value", example-notebooks.md:164); non-refit cells already 63.8 s against the 60 s rule (example-notebooks.md:250). Drop the SDR fit or give F14 a non-cost reason.
3. Major: the pricing SDR cells use the exact ratio and GLM node regressions; five-node SDR cut reads 0.923 (cleverly) and 0.919 (lmtp). Scoped `UNPRINTED_DECIMALS` entries needed.
4. Major: row 388 goes stale if SDR is fitted (moot if dropped).
5. Minor: protocol check by `dataclasses.replace(result, identified_effect=<protocol-free identify>)`, zero refit.
6. Minor: no "cap" outside `plan` (phrase rule); the trim curve re-runs the correction step, it does not refit models.
7. Minor: `_MARKDOWN_IDS` set equality; move the skipped-checks asserts.
8. Minor: F11 link `#when-few-customers-carry-the-interval`; the option is never narrower, experimental at three months, reported beside the default.
9. Minor: drift guard with `pytest.approx(abs=1e-4)`.
10. Minor: amend "other than the two below"; adjacent-row conflicts possible with (a), (e).
11. Minor: F18, F19 recorded as declined.

## Remediation (all accepted)

- Step 5 now: no SDR fit; SDR described with the exact-ratio qualifier and 0.923/0.919 at five months; one point-only g-computation cell on revenue with the page's linear outcome model, read as the uncorrected outcome model. Row 388 untouched and stays true.
- F14 stays declined: the page is over its 60 s non-refit budget (example-notebooks.md:250), and the levels are printed from the truth; the decision quantity is the contrast. Recorded as a page-rule constraint, not a cheaper-result choice.
- Steps 1, 2, 4, 6, 7, 10 follow findings 5 to 10. F18, F19 declined (data-generator change; no item opened).
