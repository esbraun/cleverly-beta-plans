# D · Bootstrap targets and simultaneous band membership

**Two proposed S1 findings, pending independent challenge and reproduction.** The original probes reproduced affirmative support for two arm-specific bootstrap intervals and four expanded bands. They also reproduced the expected withdrawal of support for a risk-ratio bootstrap and a band with too few multiplier draws. The issue in each case is the scope of the evidence. Neither probe measures coverage, bias or the correctness of the reported endpoints.

## Reproduction conditions

Original records through plans `d07929fd5a2`, library [e42b72ba6b8aea7dde178f4c02ab8eb85654a62e](https://github.com/esbraun/cleverly-tmle/tree/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e), cleverly 0.2.11. Both GCP workers reported Debian 12 x86-64, eight vCPUs, 31 GiB RAM, Python 3.13.18, NumPy 2.5.4, SciPy 1.18.1, pandas 3.1.1 and scikit-learn 1.9.1, with one thread per native pool. Both commands exited 0 with empty stderr. Each probe used one fixed sample. Resamples and multiplier draws belong to the estimator's computation. They supply no independent Monte Carlo replicates for this audit.

| Check | Plans revision and environment | Original records | Wall time and peak RSS |
|---|---|---|---|
| [Bootstrap brief](briefs/D-boot-targets.md) | [4a05eb1a238d88904d678d33399aa0692b9cebb8](runs/wave-support-boot-targets.txt) | [Start, four requests, end](runs/evidence/boot-targets.jsonl) | [8.25 s, 267,560 KiB](runs/evidence/boot-targets.time) |
| [Band brief](briefs/D-band-targets.md) | [a78fb92c6fc05fc965dba9922e983a0a37d5dba5](runs/wave-support-band-targets.txt) | [Start, six fits, end](runs/evidence/band-targets.jsonl) | [6.43 s, 344,860 KiB](runs/evidence/band-targets.time) |

Commands below are relative to this audit directory. `$root` denotes the pinned library checkout. The short excerpts assume the checkout root and its `src` directory are on the import path as in the linked scripts. All values in the tables are rounded.

## Findings

### D-034: The point ATE's bootstrap evidence is applied to both arm risks

- **Severity** S1 proposed under audit §§3, 6 and 9
- **Confidence** Confirmed on the original probe, independent review pending
- **Lens** Validity
- **Area** SUPPORT
- **Component** T01.binary, in-sample TMLE, 95% full-refit percentile bootstrap for `ey0` and `ey1`
- **Location** `src/cleverly/_support_rows.py:346–355` sets `kind_families=(("bootstrap", frozenset({"P1"})),)`. In `src/cleverly/_support.py:1903–1907,3015–3032,3463–3477`, P1 includes both arm means and their difference. `src/cleverly/inference/results.py:2001–2037` reads the draws by name but assigns eligibility with `support_for(classification, estimate.inference, estimate.reference_df, kind=kind)`.

**What is wrong.** Each arm's percentile interval and its separate `bootstrap_support` export read `supported`. Both reasons say “Row T01.binary covers this configuration.” They mention the learner-rate condition and have empty limits. The only point-treatment bootstrap measurement for the row is the ATE. This happens with all 200 refits usable, the count the study used.

**Why it is wrong.** The [bootstrap reference](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/inference.md#L1397-L1405) ties the label to a percentile measurement for the configuration. The [declaration](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/studies/canonical_full_refit_bootstrap.py#L81-L91) distinguishes the point cell from the longitudinal cells. The [point branch](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/studies/full_refit_bootstrap_properties.py#L268-L298) explicitly requests `estimands=("ate",)`. Its [committed cell](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/canonical/full_refit_bootstrap/properties.csv#L6) reports coverage 0.93775 in 4,000 samples of n = 1,000. A common additive error in the two arm means would cancel in the ATE. Measuring the difference alone cannot detect that error.

The other two citations do not fill the gap. [Canonical TMLE](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/canonical/tmle3/summary.csv#L5-L6) measures both risks with analytic intervals. `band-t-reference` concerns a multiplier band (`_support_rows.py:3100–3101`). See the [earlier inventory of the three citations](runs/C-derived-review/probe.jsonl#L1-L5). The classifier tests at `tests/unit/test_support_review_fixes.py:252–283` demonstrate exclusion of other families. They omit the two other binary P1 targets.

**Reproduction.** `python -u -B -I probes/D/boot_targets.py "$root"` via `bash briefs/short.sh support-boot-targets "$REV"`. [Full probe](probes/D/boot_targets.py) and [observed requests](runs/evidence/boot-targets.jsonl#L2-L5).

~~~python
import numpy as np
import pandas as pd
from cleverly.estimators import TMLE
from tests.discrete_law import PROBS, SUPPORT
from tests.discrete_law_longitudinal import CellMeans

i = np.random.default_rng(78035).choice(len(SUPPORT), 1000, p=PROBS.ravel())
f = pd.DataFrame(np.asarray(SUPPORT, float)[i], columns=["W", "A", "Y"])
for name in ("ate", "ey0", "ey1", "rr"):
    r = TMLE(outcome_learner=CellMeans(), treatment_learner=CellMeans(),
             cross_fit=False, estimands=(name,), simultaneous=False, alpha_sig=.05,
             n_bootstrap=200, n_jobs=1, random_state=78036).fit(
                 f.copy(), outcome="Y", treatment="A", covariates=["W"]).single()
    e = r[name]
    print(name, e.psi, e.bootstrap.ci, e.bootstrap.support, e.to_dict()["bootstrap_support"])
~~~

| Request | Point | Percentile 95% interval | Expected bootstrap reading | Object and export |
|---|---:|---|---|---|
| ATE | 0.271440 | [0.220584, 0.332434] | Supported anchor | Supported |
| Risk under arm 0 | 0.369995 | [0.335800, 0.404100] | Experimental, withheld, diagnostic or explicitly qualified | Supported |
| Risk under arm 1 | 0.641435 | [0.598733, 0.687186] | Experimental, withheld, diagnostic or explicitly qualified | Supported |
| Risk ratio | 1.733630 | [1.555356, 1.964134] | Experimental, outside P1 | Experimental |

**Controls and warnings.** Each request returned its one named estimate, supported analytic inference on T01.binary, `influence_curve` and alpha .05. Standardizing the observed within-arm cell means over the empirical W frequencies gave point errors of zero in all four cases, within 1e−8. Reversing arm labels in the comparator gave absolute errors 0.542880, 0.271440, 0.271440 and 1.156806, all above 1e−5. Each interval had 200 usable draws, zero failures, finite ordered endpoints and false diagnostic, boundary-node and below-floor flags. Object and exported labels and endpoints agreed. The RR reason named the P1 restriction. Both summaries explicitly marked the RR bootstrap experimental. On all four requests the summaries warned that in-sample evaluation can narrow intervals with flexible learners. Neither summary identified a gap for either arm risk. No Python warning was captured.

**Impact.** An analyst reporting the absolute risks under treatment and control can cite a positive bootstrap label for each when the registered experiment measured only the effect difference.

**Suggested fix.** Check the named target when attaching percentile support. Keep unmeasured arm intervals experimental until their own refit checks exist.

**Related.** [EFA-024](reviews/D-bootstrap.md) varies the refit count for ATE. A draw floor would leave both 200-refit arm claims unchanged. EFA-088 concerns a post-fit function. Here each mean was requested directly.

---

### D-035: The seven-target cross-fitted band grants support to larger joint families

- **Severity** S1 proposed under audit §§3, 6 and 9
- **Confidence** Confirmed on the original probe, independent review pending
- **Lens** Validity
- **Area** SUPPORT
- **Component** T02.binary, ten-fold pooled TMLE, 95% simultaneous multiplier bands
- **Location** `src/cleverly/_support_rows.py:366–374,9344–9348` maps `"T02.binary": (_band("default_bands", "default_fit"),)`. `src/cleverly/estimators/tmle.py:5151–5181` builds the requested band then passes `(estimate.support for estimate in banded.values())` to `band_support`. `src/cleverly/_support.py:1903–1915,4757–4809` checks the fit, member support, options, draws and shape without comparing the joint membership to the registered seven.

**What is wrong.** Adding the natural-course mean (`ey_obs`), population attributable risk (`par`) or population attributable fraction (`paf`), separately or together, preserves the band's own `supported` label. All four band records cite `canonical-cvtmle` and `default-simultaneous-bands`, state that T02.binary covers the configuration and give the learner-rate condition with empty limits. For the ten-member request both summaries say “The bands cover all 10 rows at once with 95% probability”. Neither mentions that the study's joint check included only seven.

**Why it is wrong.** The [user guide](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/inference.md#L264-L272) directs the reader to `result.simultaneous.support` and conditions support on a simulation measuring that band. The default study [names seven members](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/studies/default_bands.py#L57-L59) and [checks the returned names](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/studies/default_bands.py#L345-L365). Its [joint result and pointwise control](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/canonical/default_bands/properties.csv#L14-L15) record coverage of 0.951667 and 0.866250 over 2,400 samples of n = 1,000.

There are two plausible alternative readings. [The separate ten-member band](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/canonical/default_bands/properties.csv#L36-L37) uses the **in-sample** `ordinary_binary` source (`tests/studies/default_bands.py:97–104`, `default_band_properties.py:187–198`, `canonical_tmle.py:239–260`). The [ten cross-fitted targets](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/canonical/tmle3_cvtmle/summary.csv#L2-L11) have individual interval readings with fixed propensity bounds and simultaneous intervals off (`canonical_cvtmle.py:47–48,134–139,177,203–221`). Neither measures the enlarged cross-fitted maximum. Joint coverage depends on the member estimates together, and adding a member can change even the original seven intervals.

**Reproduction.** `python -u -B -I probes/D/band_targets.py "$root"` via `bash briefs/short.sh support-band-targets "$REV"`. [Full probe](probes/D/band_targets.py) and [six observations](runs/evidence/band-targets.jsonl#L2-L7).

~~~python
from sklearn.linear_model import LogisticRegression
from cleverly.estimators import TMLE
from tests.studies import default_bands as s

f, _ = s.draw_from_seed(s.SCENARIO, 1000, 78037)
def learner():
    return LogisticRegression(C=1e6, max_iter=2000, solver="lbfgs")

base = s.fit_cleverly(f.copy()).simultaneous
print(base.critical_value, base.bands, base.support)
for add in [("ey_obs",), ("par",), ("paf",), ("ey_obs", "par", "paf"), ()]:
    opts = dict(estimands=s.ESTIMANDS + add) if add else dict(n_multiplier=9999)
    b = TMLE(outcome_learner=learner(), treatment_learner=learner(),
             random_state=0, **opts).fit(f.copy(), outcome="Y", treatment="A",
             covariates=[c for c in f if c.startswith("W")]).single().simultaneous
    print(add, b.n_replicates, b.critical_value, b.bands, b.support)
~~~

The seven defaults are `ate`, `att`, `atc`, `ey1`, `ey0`, `rr` and `or`. Expected a supported anchor and an experimental, withheld or explicitly qualified joint reading for each expansion. The last row separately tests the [10,000-draw requirement](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/inference.md#L1331-L1335).

| Family | Draws | Critical value | Largest absolute endpoint change among original seven | Joint support |
|---|---:|---:|---:|---|
| Default seven | 10,000 | 2.372622 | Reference | Supported |
| Add ey_obs | 10,000 | 2.455609 | 0.027766 | Supported |
| Add par | 10,000 | 2.381025 | 0.002798 | Supported |
| Add paf | 10,000 | 2.380388 | 0.002586 | Supported |
| Add all three | 10,000 | 2.460021 | 0.029250 | Supported |
| Default seven, draw control | 9,999 | 2.372635 | 0.00000433 | Experimental |

**Controls and warnings.** All six fits had ten folds of 100 with complementary training sets. Assignments matched the anchor row by row and the check detected cyclically shifted labels in all five comparisons. The original seven estimates, SEs and pointwise limits matched exactly, within 1e−10. Every individual record had `influence_curve` status and T02.binary support. Point and band members matched the requested sets. Removing the last requested name from the comparator's band set failed all six membership checks. Every band had a positive finite critical value, finite ordered endpoints, Mammen multipliers, logit band setting, normal reference and alpha .05. The PAF component used the identity scale under the unchanged global setting.

All four expansions exceeded the preassigned 1e−8 endpoint-change threshold. For example, the odds-ratio band moved from [1.445443, 2.633187] to [1.429563, 2.662437] with all three additions. Widening is consistent with taking a larger maximum. The evidence claim is the concern. Only the draw control withdrew support, explicitly citing 9,999 versus 10,000. Both summaries marked that band experimental. There were no stored fit warnings or emitted Python warnings.

**Impact.** A reader deciding which of several risks and effects to report can treat joint protection for an enlarged set as empirically checked, including the new attributable measures and the changed limits on the original seven.

**Suggested fix.** Record the measured joint members for each band configuration and check the actual set before granting band support. Preserve separate pointwise labels.

**Related.** [EFA-088 and EFA-089](C-contrast-results.md) cover a custom function and loss of a band label on export. Here the fitted object's joint label itself is affirmative. [EFA-045 and EFA-046](Band-results.md) use the direct repeated-band helper. EFA-027 concerns the sensitivity of a registered control. The present comparison uses a single split plan and the fitted estimator's default band settings for every membership change.
