Amend then implement

Plans main edf4bc5e31b2, X202 rev 1 at 41b84237e5ad, library 6a08da3dad9. Two blockers, two majors, no minors or nits.

| Claim | Verdict |
| --- | --- |
| Audit and source locations | EFA-019 and reviews/C/screen.py agree. Checked the cited ranges in _fitting, screeners, _training_share, _nuisance, tmle, known_mechanism, learned, validate, causal_data and test_learners. One-level lookup, clone dispatch, masks, constant bypass and keyword predicates match. Timing needs correction below. |
| Theory and weights | No finding. Ordinary full-sample mean-one weights sliced by training index and the sample-law observed-arm inverse declaration followed by training-mean normalization and declared-product reconstruction match the code and point-treatment-tmle.md 1758–1770. The design-law ATE identification, weighted residual and contrast curve, cluster aggregation and product remainder stand. No reduced regression on an estimated index or new inference claim under the linear-remainder audit. |
| Routing and scope | Pipeline.fit params and the linked sklearn 1.8 metadata routing guide support prefixes versus requests, aliases, refusals and unset errors. Internal mask plus clone-only handling for protocol learners preserves bare support in principle. Findings below cover missing compositions. |
| Controls | Fit records detect missing ones and rescaling even when probabilities coincide. Distinct rows, held-out arm predictions per repeat, unequal clusters, unweighted, permuted and omitted-denominator controls discriminate the intended errors. Add the missing adversarial cases below. |
| Studies | No finding. Roadmap eligibility and done sections, contributing checks, testing strategy and benchmarking 673 onward support deterministic checks and the planned invalidation audit. No red verdict, simulation, size or power gate applies. |
| Plots and assessment | No finding. No result, method, option, engine, target, estimand or support-key addition. Existing operations consume unchanged objects and refit via shared dispatch. No matrix or sweep entry. |
| Documentation and questions | No finding. Checked nuisance-learners 12–30, methods-learners learner choices and point-treatment-tmle. The planned pages cover the contract. rg -l 'X202\|EFA-019' docs tests with Markdown and Python globs returned no matching row references. No open question. |
| Nuisance standard | No finding. LogisticRegression and recording, unsupported and variadic doubles are test controls. StandardScaler and ScreenMask preprocess. Pipeline, ScreenedLearner, training-share and SuperLearner inspection enforces delivery only. Existing ensemble defaults serve existing slots. No new learner, support tracking or certification. Preserve user choice and validation links per architecture-invariants 53–61 and guide/science.md. |

1. **Blocker — metadata may be transformed after successful routing.** sklearn/pipeline.py 441–458, 504–513 and 644 apply transform_input even to requested terminal metadata. The probe below leaves X alone and reverses weights. Name and request checks pass. Before fitting, reject any effective transformation of forwarded sample_weight, groups or units at any pipeline depth, name the key and step, and test outer and inner transformations with zero fits. Leave unrelated metadata alone.
2. **Blocker — parallel fits can ignore the caller's routing mode.** estimators/_nuisance.py 1608 and learners/super_learner.py 587 use utils/parallel.py 167–198, 279 with plain joblib. The probe below shows workers defaulting to off. Prefix dispatch can override a terminal decline or skip a requesting scaler. Carry the caller's routing setting into each worker in a scoped context, including nested and recording paths, restoring it afterwards. Test serial versus parallel with unequal weights, a weighted scaler whose predictions differ from unweighted scaling, and a refusal. Cover thread and process execution.
3. **Major — ordinary validation runs too late.** tmle.py 4916–4931 and 5859 draw splits before _nuisance.py 3196 and 3383, which also run per repeat. Put the full-design check and single warning at a common pre-draw boundary with the actual fitted-slot predicate, preserving bypasses and the known-screen refusal. Test that rejection precedes split creation, repeat warnings occur once and a nonconstant full design with constant training slices still refuses.
4. **Major — member signatures cannot establish routing.** super_learner.py 566–583 converts routing errors into failed candidates and 404–416 can continue with survivors. library.py 78–113 also creates default scaled pipelines without explicit requests. Validate actual routes recursively before ensemble fitting, including explicit members inside training-share or pipelines. Set library-owned defaults to pass weights to their model and decline scaling weights where appropriate. Preserve user requests. Test a valid sibling plus a nested declining member with zero calls, and a generated default retaining its scaled member under routing. Keep ordinary numerical candidate failure handling intact.

Reproduction from the library worktree using ../cleverly-tmle/.venv/Scripts/python.exe - with this stdin (isolated sklearn and joblib, no study or library fit):

```python
from joblib import Parallel, delayed
from sklearn import config_context,get_config
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import FunctionTransformer
from sklearn.base import BaseEstimator
import numpy as np
class Leaf(BaseEstimator):
 def fit(self,X,y,sample_weight=None):
  print(sample_weight)
  return self
with config_context(enable_metadata_routing=True):
 print(get_config()['enable_metadata_routing'],Parallel(n_jobs=2,prefer="threads")(delayed(lambda:get_config()['enable_metadata_routing'])() for i in range(2)))
 Pipeline([("flip",FunctionTransformer(lambda x:x[::-1] if x.ndim==1 else x)),("leaf",Leaf().set_fit_request(sample_weight=True))],transform_input=["sample_weight"]).fit(np.ones((3,1)), [0,1,0], sample_weight=np.arange(1,4))
```

Output

```text
True [False, False]
[3 2 1]
```

## Remediation

| Finding | Decision | Plan sections |
| --- | --- | --- |
| 1 | Adopted | 1, 3.5, 4 and 7 protect routed vectors against transformations at each depth. |
| 2 | Adopted | 1, 3.8, 4 and 7 carry the caller's mode through worker and recording paths and check restoration. |
| 3 | Adopted | 1, 3.4 and 4 move validation ahead of draws and separate fit warnings from previews. |
| 4 | Adopted | 1, 3.6–7, 4 and 7 validate resolved members before candidate fitting and configure generated steps at construction. |
