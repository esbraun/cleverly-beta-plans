Needs another review

0 blockers, 1 major, 1 minor, 0 nits. X202 revision 3, library 6a08da3dad9...146af5fe255 on codex/x202-routing, locked Windows environment.

## Verified, no finding

- The direct fit oracle reconstructs global normalization, unadjusted cluster row weights, training-only scaling and the separate sample-law inverse declaration and fold normalization. It checks distinct repeat assignments, held-out probabilities, training vectors, the inert mask and perturbations of the weights. No targeting, sign, estimand, fold or evidence change.
- The ordinary full-design check precedes seeds and folds. The flags preserve unused and declared slots, skip density routes and allow forced shared draws. C-TMLE forwards the new keywords and skips the ordinary treatment fit. The screen, training-share and ensemble recursion follow the forwarded arguments. Unit-weight warnings are separated from preview, candidate validation and repeats.
- Both routing modes trace the final path. The routing checks protect groups and units as well as weights, including intermediate aliases. In memory I replaced validate_fit_route with a no-op. test_transform_input_would_reverse_metadata("sample_weight", True) and test_scaler_request_does_not_suffice(False) both failed with DID NOT RAISE. No files changed for the mutations.
- The generated lasso uses a fresh requesting scorer, unweighted scaling and weighted fitting. Tests cover the full score arrays, retained candidates, an opt-out control and construction versus fit mode. The worker wrapper precedes both dispatch branches, restores the setting through config_context and preserves thread budgets. The worker tests distinguish weighted from unweighted scaling and exercise process, thread, retention and nested paths.
- No shared test edit, exemption, reduced floor, new learner, support classification, study gate or plot change. Learner reads serve dispatch or test oracles. The three pages retain user choice, validation responsibility and tools. No new dependency or version pin. Float comparisons use tolerances for predictions and the score grid. No study caller enabling metadata routing found under tests/studies.
- git diff --check and .venv/Scripts/python -m tests.docs_impact --worktree --body-file ../efa-orch-1703/rows/X202/pr-body.md passed. The collaborative TMLE waiver matches unchanged selection and screen restrictions. The runtime waiver matches unchanged worker and fit counts. No map edits. Broader execution including plot matrix and sweep coverage belongs to separate verification, with no local pass claimed.

## Findings

### 1. Major — explicit sklearn routing errors can still remove a candidate

src/cleverly/learners/super_learner.py:1016–1031,589–595. The generated scorer marker guards the only validation of a final consumer's own subroutes. A user classifier can request weights and still have an unset scorer. Its native UnsetMetadataPassedError reaches the generic dropout catch. The ensemble returns a different library with a warning, after fitting siblings. This is a configuration error under plan sections 3.3 and 3.6. The generated scorer requirement is separate from preserving explicit scorer choices.

Reproduced under sklearn 1.9.1 with .venv/Scripts/python from x202-routing.

```python
import numpy as np
from sklearn import config_context
from sklearn.linear_model import LogisticRegression, LogisticRegressionCV
from sklearn.pipeline import Pipeline
from cleverly.learners.super_learner import SuperLearner, validate_weighted_fit

x = np.arange(60).reshape(-1, 1)
y = np.arange(60) % 2
w = np.linspace(0.4, 1.6, 60)
with config_context(enable_metadata_routing=True):
    model = LogisticRegressionCV(cv=2, Cs=[1.0], scoring="neg_log_loss")
    model.set_fit_request(sample_weight=True)
    for candidate in (model, Pipeline([("m", model)])):
        sl = SuperLearner(
            library=[("valid", LogisticRegression()), ("bad", candidate)],
            task="classification", n_folds=2, random_state=7139,
        )
        print(validate_weighted_fit(sl, task="classification", groups=False, required="ordinary"))
        print(sl.fit(x, y, w).learner_names_)
```

Both forms passed validation and kept only valid. The original probe left random_state unset. The example fixes it for replay. The warning identified unset sample_weight on log_loss.score. The same catch handles nested ensembles and one-vs-rest fits. No other candidate dropout catch was found under learners.

Preflight native sklearn routers with their actual forwarded fit keys to catch unset subrequests. Preserve explicit scorer opt-outs, require positive delivery only for the generated scorer, and let native UnsetMetadataPassedError escape or wrap it as FitRoutingError in the candidate catch. Add a zero-fit sibling test for both forms and retain numerical dropout coverage.

### 2. Minor — candidate failure documentation overstates dropout

docs/technical-reference/nuisance-learners.md:157–158 and src/cleverly/learners/super_learner.py:564–566. A candidate raising FitRoutingError on a fold aborts the fit, contrary to the unqualified dropout rule. test_candidate_catch_propagates_routing_errors is already a witness. Limit dropout to ordinary candidate failures and identify routing configuration errors as fatal in both places.

## Remediation, 2026-12-23

| Finding | Resolution | Reason |
| --- | --- | --- |
| 1, major | Fixed in `5e81771c724` | Preflight the final learner's native router with the actual fit keys before any sibling fits. Only generated validation scoring requires a positive weight request. Explicit opt-outs remain valid. Wrap a late native unset request as a routing error with its original cause so even nested ensembles abort. |
| 2, minor | Fixed in `5e81771c724` | The nuisance learner reference and candidate loop docstring distinguish ordinary fold failures from fatal routing, retention and memory errors. |

Before the fix, `.venv/Scripts/python.exe -m pytest -q tests/unit/test_treatment_route_validation.py --tb=short -k "explicit_cv or native_routing or numerical_failure or candidate_catch"` failed three new checks. Both bare and nested explicit CV reached the sibling spy. The nested ensemble dropped the late native failure. Both existing controls passed.

After the fix the same selection passed all five. Adding `or validate_before_siblings or explicit_lasso` passed all 14, including the explicit scoring opt-outs. `.venv/Scripts/ruff.exe format` and `.venv/Scripts/ruff.exe check --fix` on `src/cleverly/learners/super_learner.py` and `tests/unit/test_treatment_route_validation.py` completed cleanly, and `git diff --check` passed. Broader checks and repeat review remain separate. No theory, claim or study changed.
