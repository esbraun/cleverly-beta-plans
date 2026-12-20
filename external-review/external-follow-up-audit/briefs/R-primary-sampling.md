# R primary sampling replay declaration

Library e42b72ba6b8aea7dde178f4c02ab8eb85654a62e. Pin the plans SHA containing
[primary_sampling.py](../probes/R/primary_sampling.py) before execution.
New independent repeated samples only. No study entry point, canonical artifact or test import.
This is a proposed protocol pending design review and pilot. No existing output may be replaced.

## Population and targets

Read the December 6 X151 reports and plans rows/X151 under studies/S1-cluster-mass/s1.py,
fixes/F1/d1/d1.py (point_draw and learners), fixes/F5/d3/d3laws.py, d6 and d7 cells and results,
and fixes/F18/diagnosis.md. Preserve those laws with new seeds. Six independent standard normal
covariates W0 through W5, binary Y with logit −0.4 + 0.7A + 0.8W0 − 0.5W1 + 0.4 A W3
plus the CT offset below. Row-level treatment is Bernoulli given its propensity except CT.
Default cross-fitted point TMLE, default bounds, sklearn logistic regression C=1 for g,
all main effects and pair interactions then the same logistic for Q, max_iter=2000. Use the
observed mixture or CT indicator/covariate in both models. On the tail laws the logistic
slope is nonlinear in W0 and on CT the marginal outcome regression need not be logistic.
Report them as historical stress laws. Do not claim both nuisances are correct.

Compute E[Y(a)] independently by Gaussian quadrature over W0 and an independent normal
residual with variance .25 + .16a plus .25+.64 for CT. Use their difference for ATE.
Where ATT is requested the difference also gives ATT unless the propensity is a function
of W0 (tail). There average the conditional difference weighted by g(W0)/E[g(W0)].
Require 96- and 128-node results to agree within 1e−9. Use 128 nodes.

## Cases

All n = 2000 except scale, scaleno and known. Treatment varies within group unless CT.
Mixtures uniformly choose k high groups of J=100 groups of 20, with g=.9 high and
g=.02 elsewhere unless specified. T means request ATE, EY1 and EY0. A means T plus ATT.
Primary endpoint is coverage at the current supported label on issued intervals unless noted.
Report all other labels and issued intervals, also pooled, by estimand. Record coverage conditional
on issuance, coverage conditional on issuance and support, unconditional number covering divided
by total attempted (a yield), and counts of errors, withholds, warnings and support statuses.
Never infer calibration from withholding or from a change in the label.

| earlier id | original and R | variant or control and R | endpoint |
| --- | --- | --- | --- |
| X151-F1 | giant90 600. 90% in one cluster, all others singletons, S1 clipped [.08,.92] expit(.6W0−.5W2+.3W4) | giant70 600 changes mass. equal 1000 equal clusters of size 20 | ATE through study API on giant cells. T on equal |
| X151-F4 | mix6att 1200. k=6 clustered A | att6 10000 drops ID | ATT all issued, support separately |
| X151-F5 | mix6 1500. k=6 clustered T | mix6no 1500 drops ID. mix30 1500 k=30 clustered T | T |
| X151-F6 | ct40 2000. J=40 clusters of 50, group V and B independent standard normal, group A probability expit(.8V), offset .5V+.8B, V observed | ct100 1500 J=100 | EY0 from T. ARM and ATE SE ratios descriptive |
| X151-F15 | att6 above | att15 1800 changes k to 15 | ATT count [24,32) and supported overall |
| X151-F16 | tail10 2400. unclustered A g=expit(logit(1−.01)−3Φ(W0)) | tail15 1800 replaces .01 by .015 | ATT, support overall. [24,48), [48,96) descriptive |
| X151-F17 | rare 35000 k=30 clustered T low g=.01 | rare20 1500 low g=.02 | ATE and EY1 |
| X151-F18 | scale and scaleno 1500 each. J=400 k=120 n=8000 low g=.0065 clustered and no ID, T | known 1000 as scaleno but supply g | ATE and EY1. known all issued |

rare20 and mix30 give independent reads of the same law. At the historical 82/4000
supported share rare expects 718 supported fits. The [24,32) slice of att6 expects 736
at 265/3600. Refuse to classify any denominator under 500, even after a pilot or a low
label yield. Do not top up after seeing the results.

## Decisions fixed before the pilot

Use pointwise two-sided 99% Clopper–Pearson upper endpoint < .95 as the coverage alarm,
MCSE sqrt(p(1−p)/m) on the actual denominator m. At .95 the SE is .00975 at 500, .00563
at 1500, .00487 at 2000. Approximate 500-fit power against .89 is about .97 and
1500-fit power against .92 about .98. A non-alarm does not establish equivalence.
Treat a primary upper endpoint within .002 of .95 as near the line, provided observed
coverage < .95 and m >= 500. Run its cell once in confirm with independent seeds and
4R attempts. Show both runs separately. Require a clear alarm there for confirmation.
Report these as per-law rechecks of earlier claims with no familywise guarantee.
Report mean error and its SE (sample SD/sqrt(m)), RMS SE / sample SD as descriptive.
Require shortening both endpoint distances from psi by 75% to lower coverage by
at least .05 on the same observations for a non-alarm to count as informative.
If control fails, label inconclusive. Review setup errors and missing intervals explicitly.

## Execution and checkpoints

Use the pinned source environment on a dedicated GCP VM with 8 vCPU and 32 GiB,
seven workers, OMP, OpenBLAS, MKL, BLIS and NumExpr each one thread, Python 3.13 -B.
Record machine and versions, hashes, pilot timings and errors. From the audit directory,
after review of design and script, with the pinned environment active,

```bash
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 BLIS_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
P=probes/R/primary_sampling.py
O=runs/R-primary-sampling
python -B "$P" pilot "$O" --jobs 7
python -B "$P" pilot "$O" --summary
```

Pilot three draws per case, 54 total, for execution, timing, valid label/count capture and
control inspection only. Exclude these draws. Pre-pilot estimate 67,900 main fits, ~4–7
CPU hours based on D5's 0.22 s per ordinary fit and heavier scale cells. After pilot,
size concurrent batches to <60 minutes and secure design clearance for main.
Use `python -B "$P" main "$O" --jobs 7 --cells <names>` and the same with
`--summary` for each batch. Recommended groups are giant90 giant70 equal mix6att mix6 mix6no
mix30 ct40 ct100, then att6 att15 tail10 tail15, then rare rare20, then scale scaleno known.
If pilot projects over 60 minutes per group, split further before launch. The operator
must wait for reviewer instruction naming near-line cells before replacing main with confirm.
Each seed is NumPy SeedSequence([20261219,151,stage,zero-based index in CELLS,zero-based rep])
with stages 0,1,2 and separate children for data and fold seed. Every 100 attempts write a
compressed CSV atomically under the stage. Preserve and push partial checkpoints and
summaries to the audit branch during execution, polling in foreground every few minutes.
Keep the session active until completion. On restart restore verified chunks, run the same
command to skip completed files, and log any interruption. Never rerun to change a result.
The runner changes no law, threshold or code. Escalate any failed pilot or projected
oversize case to the coordinator before proceeding.
