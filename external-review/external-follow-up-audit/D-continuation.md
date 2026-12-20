# D continuation · Support labels and measured cells

Audit of e42b72ba6b8aea7dde178f4c02ab8eb85654a62e, 2026-12-19. The initial fit below is from the environment in D.md. D-2 is a separate read-only check on GCP. The independent review reproduced the label on the licensing law.

## Findings

### D-002: Three refits suffice for a supported percentile 95% interval

- **Severity:** S1
- **Confidence:** confirmed for the label
- **Lens:** validity
- **Area:** SUPPORT
- **Component:** Point TMLE, binary ATE, full-refit percentile bootstrap
- **Location:** `src/cleverly/estimators/tmle.py:2260–2261` (`n_bootstrap must be 0 or at least 2`), `src/cleverly/inference/bootstrap.py:336–377` (`np.quantile(finite, [alpha / 2.0, 1.0 - alpha / 2.0])`), `src/cleverly/inference/results.py:1992–2037` (`support_for(classification, estimate.inference, estimate.reference_df, kind=kind)`), `src/cleverly/_support_rows.py:339–354` (`kind_families=(("bootstrap", frozenset({"P1"})),)`).

**What is wrong.** Three usable refits can yield a percentile 95% CI that reads `supported` with empty limits. The summary prints the number used but gives no indication that the study used 200 or that three draws cannot resolve 2.5% tails. The ATE's own influence-curve interval is a separate result.

**Why it is wrong.** The [technical reference](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/inference.md#L1397-L1405) says that a registered cell measured the percentile interval “for that configuration.” The [study's settings](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/method-evidence/full-refit-bootstrap-and-derived-contrasts.md#what-was-tested) and `tests/studies/canonical_full_refit_bootstrap.py:48–50,91` specify 200 refits per sample. The positive `boot_ate_point_tmle__correctly_specified` row at n=1,000 reports coverage 0.93775 across 4,000 samples using that choice (`tests/canonical/full_refit_bootstrap/properties.csv:6`). The [user guide](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/inference.md#change-the-level-or-add-a-bootstrap) recommends a few hundred and says 20 keeps its example fast. That guidance does not reach this interval's status, printed notes or warnings. Failed refits do trigger a warning (`bootstrap.py:897–909`). All three succeeded here.

The issue is visible in the arithmetic. For sorted draws a, b, c, the implemented linear quantiles are 0.95a + 0.05b and 0.05b + 0.95c, strictly inside the range when the draws are distinct. As a benchmark, take an ideal symmetric location experiment with independent identically distributed continuous errors E0 through EB. Observe an estimate θ + E0 and ideal refits θ + E0 + Ei for i = 1 through B. Covering θ requires −E0 to lie between the smallest and largest Ei. By symmetry and independence, all B + 1 positions of −E0 in the sorted list have the same probability. Only B − 1 are interior. Thus even using the full range gives at most 2/4 at B=3 and 19/21 at B=20. This is an elementary bound in that specified experiment. The fitted TMLE's finite-sample coverage is unknown from this probe. The label discrepancy alone meets §9.

**Reproduction.** Run `python -B probes/D/scope_variants.py` from the audit directory in the pinned environment. Short form of the observed fit follows.

~~~python
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression
from cleverly import CausalStudy, PointTreatment, ATE
rng = np.random.default_rng(712)
x = rng.normal(size=(1000,2))
a = rng.binomial(1,1/(1+np.exp(-.3*x[:,0])))
y = rng.binomial(1,1/(1+np.exp(-.4*x[:,1]-.3*a)))
d = pd.DataFrame(x,columns=["x0","x1"]).assign(A=a,Y=y)
q = CausalStudy(d,design=PointTreatment(outcome="Y",treatment="A",
    adjustment=("x0","x1"))).identify(ATE(reference=0))
for b in (3,20):
    r = q.estimate(outcome_learner=LogisticRegression(C=np.inf),
        treatment_learner=LogisticRegression(C=np.inf),n_jobs=1,
        g_bounds=(.01,.99),cross_fit=False,random_state=712,n_bootstrap=b)
    e = r["ate"]
    print(e.ci,e.bootstrap.ci,e.bootstrap.support,r.summary())
~~~

Expected a diagnostic label, warning about insufficient refits or refusal. Observed `T01.binary` supported on the bootstrap itself for both counts, no scope warning. At B=3 it gave [0.108, 0.145] around an ATE estimate of 0.105 and at B=20 [0.065, 0.147]. The separate Wald interval stayed [0.044, 0.165]. See `runs/D/scope_variants.txt`. Exclusion of the point estimate alone is no test of validity.

**Independent check.** [The reviewer’s probe](reviews/D-bootstrap.py) drew one fresh sample of 1,000 observations with seed 18633 and used the study's cell-mean learners with fit seed 18634. On this sample, three usable refits gave [0.269295, 0.336320] and 200 gave [0.260555, 0.374235]. Both results exported `bootstrap_support='supported'` and had no limits, failures or diagnostic flag. The summary's warning about reusing training rows was identical in both runs. It did not address refit counts. The analytical interval for the three-refit call was [0.251, 0.371]. An independent family control in [the fixed options probe](runs/evidence/options.jsonl) correctly labelled the three-refit risk ratio experimental. These are single-sample scope checks. The two intervals' different widths are not a coverage test.

**Impact.** A user economizing on refits can cite the registered coverage for a confidence interval whose tails depend on just two extrema.

**Suggested fix.** Check the usable count for each percentile interval against its measured setting and flag or withhold inadequate intervals without changing the Wald label.

**Related.** X164-F1 and X164-F3 concern longitudinal bootstrap shortcuts that ignored `ratio_trim` and `step_bound`, respectively. X181-F3 concerns a different level argument. Here three successful ordinary refits use the default 95% level.

## Support-label scope table

The D.md register gives all 459 row keys. `probes/D/resolve_cells.py` supplements that register with the row cases from `tests/studies/support_cases.py`, direct interval maps, and the actual declarations read through `tests/studies/evidence/registry.py`. No case builder or study runner executes. The command and output locations are in `briefs/D-2.md`. [The cloud reconciliation](runs/evidence/resolve.jsonl) found 9,254 records for 157 studies and 459 row IDs. Of the rows, 295 have an exact positive candidate and 164 need further matching. There are 285 declaration exceptions, including extra control records. Neither count is a count of defects. See [the inventory](runs/D-2/cases.md) and [exceptions](runs/D-2/declaration_checks.jsonl).

Read `cases.md` by row ID. `links.jsonl` preserves each case or map as [source, study, token, source hint, match type, all hits, candidates]. Each citation has a separate list of exact and boundary stem matches by study, including the names of controls and failures. `measurements.jsonl` maps folder/file and CSV line numbers to scenario/estimand or property/cell, role, n, replication count, coverage where present, individual and family pass columns where present, and study configuration fields. `declaration_checks.jsonl` lists mismatches.

A candidate is a primary observation consistent with the declaration, a point-only scenario or an individually passing positive property. Point-only rows cannot establish interval performance. Report-only scenarios, controls, failed cells, declaration mismatches and obvious arm-family mismatches do not count as positive matches. The script does not recompute verdicts. A case is one configuration witness. Boundary matches include possible aliases and shared stems. The extra-citation count is a review queue, never an extension to the verified grid. In particular, a band or bootstrap witness does not validate a Wald interval and the minimum n over unrelated properties does not establish a floor.

