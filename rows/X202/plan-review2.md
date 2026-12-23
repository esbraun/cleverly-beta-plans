Amend then implement

X202 rev 2 at 1ad77225f1c9, plans main 65aafe805356, library 6a08da3dad9. Repeat limited to the remediation and changes since 41b84237e5ad. No blockers, one major, no minors or nits.

| Claim | Verdict |
| --- | --- |
| Protected vectors | No finding. The check now follows effective keys and fit_transform consumers before any step fits, matching sklearn/pipeline.py 441–458, 504–513 and 644. The reversal control isolates metadata from X. |
| Worker mode | No finding. Wrapping before handover covers utils/parallel.py 167–198 and 256–290, including calls from _nuisance.py 1608 and super_learner.py 587. Direct tasks and restoration checks exercise behavior beyond parent validation. |
| Pre-draw treatment validation | No finding. tmle.py 3077–3083, 3943, 4916, 5859 and 7914 support the proposed boundary with explicit flags and fit-only warnings. The split spy and constant slices distinguish the full-design decision from a per-fold check. Preserve the separate tilt branch at _nuisance.py 3313–3339. |
| Recursive ensemble checks | No finding on forwarding, one-vs-rest or sibling ordering. _training_share.py 324–336 and super_learner.py 364–381, 404–416, 439–450 and 566–583 support the checks and dedicated exception. Generated classification needs the correction below. |
| Scope | The changes configure existing scaler, lasso and logistic CV steps and preserve explicit user candidates. No new learner, theory, study or support claim. |

1. **Major — generated classification still has an unset internal score request.** Section 3 item 7 specifies scaler and model fit requests. With those requests the string scorer in learners/library.py 78–94 still fails inside LogisticRegressionCV.fit. _sklearn_logistic.py 61–81 forwards scoring unchanged. Installed sklearn/linear_model/_logistic.py 2231–2243 routes to the scorer when enabled and supplies score weights directly when disabled. Configure the generated scorer too, using a fresh negative log-loss scorer with an explicit positive score request inside the same context. Keep user scorers untouched. Compare internal CV scores against the weighted routing-off reference with unequal validation weights so identical selected penalties cannot hide unweighted scoring. Retain the planned member survival check.

Probe from the plans checkout, with no model fit, using `../cleverly-tmle/.venv/Scripts/python.exe -` and this stdin

```python
from sklearn import config_context
from sklearn.metrics import get_scorer
from sklearn.linear_model import LogisticRegressionCV
from sklearn.utils.metadata_routing import process_routing
with config_context(enable_metadata_routing=True):
 for s in ("neg_log_loss", get_scorer("neg_log_loss").set_score_request(sample_weight=True)):
  m=LogisticRegressionCV(scoring=s).set_fit_request(sample_weight=True)
  try: print(process_routing(m,"fit",sample_weight=[1,2]).scorer.score)
  except Exception as e: print(type(e).__name__)
```

Output

```text
UnsetMetadataPassedError
{'sample_weight': [1, 2]}
```

## Remediation

| Finding | Decision | Plan sections |
| --- | --- | --- |
| 1 | Adopted | 0, 3 item 7, 4 and 7 specify a fresh generated scorer requesting validation weights, compare the full CV score grid and isolate unweighted scoring while preserving weighted training. |
