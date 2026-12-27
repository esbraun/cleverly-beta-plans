# X347 independent plan review

# Verdict — Rev 4 needs revision before implementation

**4 blockers · 4 major findings · 1 minor finding**

The basic repair is feasible. I independently reproduced the false interval and its removal. The blockers concern the definition of a bounded estimate, an ordinary estimate changed by its withheld neighbour, outcome-dependent bootstrap selection, and missing positive-weight support.

## Blockers

### B1. A finite, exactly solved score is classified as separated

**Sections 2.1, 2.2 and 3.6 · Confidence high**

I constructed 400 rows with two visits, balanced binary treatment and baseline covariate, and the rule `A = W`. Of the 200 followers, 20 fail at visit 1, 140 are censored before visit 2, and the remaining 40 fail at visit 2. The outcome and mechanism learners predict one half.

| Fit | Estimate | Score | Iterations | Inference |
|---|---:|---:|---:|---|
| Existing hazard | .75 | 0 | 0 | Ordinary |
| Prototype | 1 | 0 | 0 | Withheld |
| Existing hazard, visit 2 bounded to `[0,.8]` | .75 | 0 | 0 | Ordinary |
| Prototype, same bound | .90 | 0 | 0 | `separated_score_plugin` |

The existing interval is [.690034, .801699]. The initial hazards are interior to the declared bounds. No numerical tolerance or failed optimization explains the result.

Section 2.1 acknowledges that finite solutions can exist. Section 2.2 nevertheless treats these cases as interchangeable with separation. The shipped definition of `separated_score_plugin` explicitly says the score has no finite solution (`_inference_status.py:2089`).

The choice of .90 is also consequential. It holds the earlier hazard at .5 and substitutes .8 at the full node. The score already had a solution at .75.

**Smallest fix:** Distinguish an empirical constant-outcome fallback from mathematical separation. Preserve a valid interior solution unless the plan supplies a separate justification for replacing it. Give the fallback a truthful inference reason and add this censored example to T2 and T8.

### B2. A withheld bounded horizon corrupts an ordinary horizon and its interval

**Sections 1.4, 2.2, 3.3, T7, T8, T12 · `estimator.py:4997–5013` · Confidence high**

I used 400 rows, two visits, the same dynamic rule, 80% of followers failing by visit 1 and all remaining followers failing at visit 2. Visit 2 has bounds `[0,.1]`.

| Fit | Visit 1 | Visit 2 |
|---|---:|---:|
| Prototype iterative | .792664 | .502203 |
| Prototype one-step | .792664 | .813397 |
| Prototype iterative, isotonic | .647433 | .647433 |

The iterative fit reports convergence. Its cumulative risk falls by .290461. The isotonic projection subsequently changes the ordinary first horizon by **4.83 of its standard errors**.

| Visit 1 | Estimate | SE | Reported interval |
|---|---:|---:|---|
| Before projection | .792664 | .030098 | [.7275, .8455] |
| After projection | .647433 | .030098 | [.5865, .7040] |

The projection changes `psi_scaled` while retaining the original influence curve. The ordinary estimate still supplies inference. The withheld horizon has therefore changed both the ordinary answer and its displayed confidence interval.

The problem follows directly from using an untargeted earlier hazard when the per-horizon walk has no active target.

**Smallest fix:** Preserve ordinary fitted horizons when constructing excluded values. Define a coherent bounded extension of the earlier fitted cumulative incidence. Prevent a withheld diagnostic from pulling an ordinary estimate through isotonic projection. Test the two algorithms, with and without projection, against the ordinary horizon fitted alone.

### B3. The bootstrap band drops draws on the outcome

**Sections 2.2, 2a, T10 and 5 · `estimator.py:10793–10824,11319–11353`, `inference/bootstrap.py:597–610` · Confidence high**

The claim that a bootstrap draw at the limit enters is true for the point estimate and incomplete for inference.

I called the actual bootstrap-refit method on the empty-follower example.

| Mode | Rule estimate | Returned bootstrap SE |
|---|---:|---:|
| `off` | .0005 | .000026380 |
| `drop` | 0 | 0 |

The bootstrap code deliberately removes the boundary supplement from the returned standard error. The studentized joint band then requires every member of a draw to have strictly positive standard error.

For an original fit with an ordinary rule and control, a resample losing the rule's last event consequently loses the **whole draw**, including the control.

I checked the actual critical-value function with 40 constructed draws. Twenty had a zero rule SE and a control deviation of five SEs. The remaining twenty had zero deviation. Its output was `(0.0, 20)`.

This selection can remove the draws with the largest deviations. A fixed sample rule and a vanishing asymptotic probability do not establish finite-sample validity.

**Smallest fix:** Specify separate rules for percentile draws and studentized joint bands. Withhold a band that cannot accommodate its boundary draws, or justify another construction. T10 must check the number of draws entering the critical value and the result for unaffected members.

### B4. Zero-weight support can produce an impossible bounded estimate

**Sections 1, 2.2, 2.4 and 3.1 · T2, T6, T15 · Confidence high**

The plan has no complete rule for a node with raw followers but no positive-weight followers.

I constructed an empty first horizon, censored every positive-weight follower before visit 2, and retained zero-weight followers at visit 2. Other treatment histories remained observed. I imposed a visit-2 lower hazard bound of .2.

The prototype reported:

| Horizon | Risk | Status |
|---|---:|---|
| 1 | 0 | `out_of_range_plugin` |
| 2 | 0 | `out_of_range_plugin` |

Both were reported converged. With zero first-visit hazard and a visit-2 lower bound of .2, the second risk cannot be zero.

The all-zero-weight case fails differently. With every follower assigned zero weight, my iterative fit beside a control raised `LinAlgError: SVD did not converge in Linear Least Squares`. The one-step rule alone returned .303308 with `truncated_cumulative_plugin`.

The raw support check and the proposed positive-weight limit check disagree. T2 actually relies on that disagreement for survivors of a full node.

**Smallest fix:** Establish positive-weight support before targeting. Refuse an unsupported node unless an earlier absorbing event makes it irrelevant for the requested estimand. Apply the same distinction to bounds, folds, censoring and policy support. Add tests for an unsupported first node and an unsupported later node after both a partial and a full node.

## Major findings

### M1. Code item 6 can publish the result of a failed pass under a successful targeting record

**Section 3.6, T16 · `hazard_backward.py:1122–1185` in the original checkout · Confidence high**

I tried the two-visit post-baseline-covariate route with a lower bound of .01 at visit 1, no follower events there, and an ordinary visit 2.

| Folds | Existing visit 1 | Existing convergence | Masked visit 1 | Masked convergence |
|---|---:|---|---:|---|
| 1 | .010295 | False | .111633 | True |
| 2 | .010295 | False | .109240 | True |

The prototype lacks the proposed second pass. These results show exactly what the second pass would have to reconcile.

Rev 4 proposes taking the excluded estimate and curve from the unmasked pass, suppressing its convergence warning, and retaining the masked pass's record. In this example that would associate .010295 from a failed walk with a converged record.

This also makes the reported value depend on a stopping floor. The declared lower bound is .01.

**Smallest fix:** Record the excluded pass's provenance, convergence, failure and iteration count separately. State whether its returned value is a bounded diagnostic or a targeted estimate. T16 should force failure in the second pass and verify that `validate()` and the saved result disclose it.

### M2. Section 5's no-study argument does not establish the safety of the change

**Sections 2.2, 2a and 5 · `probes/sim.py:32–50`, `probes/off0.py` · Confidence high**

The existing evidence is useful, but the reported 7,122 unchanged estimates have a narrower meaning than the plan gives them.

The simulation records the event count of the dynamic rule on every output row, including controls and differences. The summary selects its unchanged group using that rule's event count. It separately reports 506 controls beside an empty rule, with an average movement of .08 SE and a maximum of .89 SE.

My isotonic example moves an ordinary estimate by 4.83 SE. The bootstrap example shows another change to inference without adding a new interval type.

A count of draws that contain a limit target cannot bound changes in bias, coverage, SE calibration or simultaneous coverage. The registered multinode study explicitly assesses simultaneous coverage and stalled fits.

The gate's second and third branches can also overlap. A study can remain within its failure allowance and still change its coverage verdict.

**Smallest fix:** Keep the proposed pre-count. Add a deterministic comparison against each registered margin, including joint coverage and convergence. Require a rerun whenever a changed draw could reverse a verdict, even within the failure allowance. Add focused evidence for ordinary targets beside newly withheld targets and the bootstrap selection issue before asserting no new study is necessary.

### M3. The route inventory and proposed tests leave material paths uncovered

**Sections 2a, 3, 4 and 6 · Confidence high**

These are the omissions I found, distinguished from routes that already refuse the request.

| Route | Missing check or decision |
|---|---|
| Competing risks | Joint feasibility of the reported cause-specific incidences after independent substitutions, their sum, its variance and `incidence_total` |
| Several horizons | Bounded excluded horizons combined with ordinary horizons and isotonic projection |
| Observation weights | No positive-weight follower at the first or an intermediate node |
| Clusters | Status precedence with few clusters and boundary events confined to one cluster |
| Folds | A sole follower absent from a training complement, and positive-weight support lost in a complement |
| Repeats | Per-draw status and combined nonlinear contrasts, alongside the existing T7 status check |
| Bootstrap | Studentized joint bands, zero-SE draws and the joint effective draw count |
| Replicate weights | Actual linearized and refitted replicate variance, including a replicate that loses its last event. T10 names jackknife but does not exercise replicate weights |
| More than two arms | A categorical treatment with at least three levels, including a rule assigning an unobserved level |
| Regimens | Ratio trimming, combinations of different regimen types, and zero post-trimming support |
| Post-baseline covariates | Failure and provenance of the second pass, competing causes, and the interaction of that pass with repeated or stored fits |
| Ratios | Zero numerator, zero denominator, survival complement, odds ratio and repeated-draw domain checks |
| Restricted means | Numerical value and variance of a sum with a mixture of ordinary and excluded horizons, including unequal time spacing |
| Saved results | Persistence of target membership, bound reason, initial levels and second-pass diagnostics through loading and replay |

Three distinctions matter here.

- `SurvivalCTMLE`, separable effects and drift have separate machinery. The plan names them but supplies no regression check for the static weighted-full-cell defect that motivated its own scope extension.
- `RieszLTMLE` already refuses survival and competing outcomes (`riesz/longitudinal.py:1134`). This needs a route note, not a hazard implementation.
- I found no delayed-entry argument on the longitudinal hazard input route. Delayed entry elsewhere in the library does not establish support here. The plan should say explicitly whether this route is unreachable.

**Smallest fix:** Add a compact route matrix with an executable witness or a pinned refusal for each path. Concentrate new numerical tests on composition of existing features. Several individual features already have satisfactory standalone tests proposed.

### M4. Several test claims have no effective falsification test

**Sections 3.4, 4 and 6 · Confidence high**

The proposed mutations do not cover the following defects.

| Test | Defect that could pass it |
|---|---|
| T3 | Correct individual limit flags with incompatible cause totals or wrong covariance |
| T7 | Correct withheld status while an ordinary projected horizon moves by several SEs |
| T8 | Correct bounded number on the chosen fixtures while a finite root is falsely declared separated |
| T9 | Correct withheld differences but incorrect numerical restricted-mean variance or an ordinary band containing the wrong members |
| T10 | A boundary draw stored successfully and then discarded by studentization |
| T11 | An unchanged static fixture while mixed bounded fits change ordinary intervals |
| T12 | Equal marginal SEs with incorrect off-diagonal covariance, influence curves or convergence diagnostics |
| T14 | Correct masked scores while a failed second pass is concealed |
| T16 | Correct final values with no record of the second pass's failure |

Section 6 also assigns plots, simultaneous bands, sensitivity bounds, E-values and assessment behaviour to tests whose stated assertions do not exercise those operations.

**Smallest fix:** Add explicit assertions for the full active influence-curve matrix, covariance, band membership and critical value, derived-estimate numerical values, projected ordinary horizons, and second-pass records. Give each of the three study-gate branches a synthetic passing and failing example.

## Minor finding

### N1. The promised ratio behaviour is inaccurate at zero

**Sections 1.3 and 6, T9 · `estimator.py:2968–3142` · Confidence high**

For the dynamic rule at zero and the ordinary control at .152610, calling `ratio()` produced:

```text
ValueError: the risk ratio needs both inputs strictly positive
```

The operation does not return an estimate with a withheld interval. The log-scale ratio implementation rejects the inputs before it can propagate their status.

**Smallest fix:** Document the domain refusal separately from inference withholding. Pin both behaviours in T9. Retaining the existing domain restriction is sufficient for this row.

## What I checked and found sound

| Check | Result |
|---|---|
| Basic feasibility | **No finding.** The prototype repaired the example independently of the supplied simulation. |
| Empty and full one-visit rule | **No finding.** Both algorithms returned exactly 0 and 1, respectively, with withheld intervals. |
| Boundary diagnostic | **No finding** on the ordinary one-visit fixture. The empty rule's diagnostic SE was .0099152. |
| Ordinary neighbour on the mirror fixture | **No finding.** Iterative control .6461450405905802 beside the rule and .6461450405905805 alone. One-step agreed exactly. |
| Ordinary multiplier band on the simple fixture | **No finding.** The two ordinary static risks and their difference remained members. The empty rule and its difference were excluded. |
| One follower event | **No finding.** The estimate was .00468254, with an ordinary interval [.00065696, .032571]. |
| One follower | **No finding** with positive weight in sample. The rule returned zero and withheld inference. Two-fold fitting refused the empty training complement. |
| All followers censored | **No finding.** The existing support refusal occurred before targeting. |
| Static arm with no row at visit 2 | **No finding.** The existing support refusal named the arm and visit. |
| Three treatment levels, two causes | **No finding** on my simple fixture. The absent cause was zero and withheld, the other incidence was .310939, and the active scores were below \(9\times10^{-13}\) in absolute value. |
| Post-baseline covariates, ordinary neighbour | **No finding.** The masked second horizon equalled the fit requesting only that horizon, in both value and SE, with one and two folds. |
| Early ordering of the study count | **No finding** on its placement. It is the first implementation step. The decision rule itself needs M2's correction. |

My independent feasibility fixture had 400 rows, equally distributed over the four combinations of binary baseline covariate and treatment. The followers had no events, while 30% of nonfollowers had events.

| Algorithm | Existing risk | Existing interval | Existing convergence | Prototype risk | Prototype convergence |
|---|---:|---|---|---:|---|
| Iterative | .0005 | [.0004509, .0005545] | No | 0 | Yes |
| One-step | .0005 | [.0004509, .0005545] | No | 0 | Yes |

The proposed end of the row is understandable in principle. It is incomplete as an early stopping criterion. A result such as B2 ought to stop the current design even if every registered study has zero affected draws.

## What I could not verify

- The finished implementation does not exist. The prototype lacks the final target record, proposed second pass, support-message repair and complete cell construction.
- I did not run test suites, registered studies or simulations.
- I did not independently reproduce the published study counts or the 7,122-estimate comparison.
- I inspected the jackknife, replicate, replay and bootstrap paths, and directly exercised the bootstrap-refit and studentized-critical-value functions. I did not run full resampling programmes.
- I did not execute every regimen kind, collaborative estimator, serialization round trip, plot, assessment or sensitivity operation. The corresponding gaps above are identified from the plan and source, without claiming observed runtime failures.
- I opened only the permitted plan, scope and probe material in the plan row. I did not read its reviews or progress files.

## Commits reviewed

| Repository | Commit |
|---|---|
| `cleverly-tmle` | `e59fdeb8458d27a852d4f4dd1c1f962501e9c7d9` |
| `cleverly-beta-plans`, X347 rev 4 | `b38488f13cbca4b79ffa2d136ad7c6342f82ed11` |

The original checkout remained separate from `/dev/shm/proto`, where I applied `prototype.patch`.

## Commands and tools

**Full command list:** [X347-commands.txt](sandbox:/dev/shm/X347-commands.txt). The 140-line shell transcript includes the setup, source-inspection commands, complete Python heredocs, subsequent edits, invocation arguments and transcript-generation commands. Repository owner components are redacted.

The independent probe files are also preserved under `/dev/shm`:

| File | Purpose |
|---|---|
| `check.py` | Independent feasibility and mirror |
| `more.py` | One event, one follower, bands and bounded horizons |
| `iso.py` | Isotonic counterexample |
| `edge.py`, `wt.py`, `tail.py` | Weight, censoring and support failures |
| `finite.py`, `bound.py` | Exact finite-score counterexamples |
| `boot.py` | Bootstrap refit, joint studentization and ratio |
| `multi.py` | Multiple arms and competing risks |
| `tv.py` | Post-baseline covariates and cross-fitting |

**Tools used:** One persistent Bash shell, accessed through shell execution and standard-input continuation. Commands used were `bash`, `cd`, `export`, `git clone`, `git fetch`, `git sparse-checkout`, `git checkout`, `git rev-parse`, `git apply`, `printf`, `ls`, `df`, `cp`, `python`, `python -m pip`, `which`, `cat`, `head`, `tail`, `sed`, `rg`, `grep`, `history`, `wc` and `exit`.

The missing dependencies `narwhals` and `cloudpickle` were installed into `/dev/shm/deps`. All working files were confined to `/dev/shm`.

**Apps, connectors and `gh`:** None. Nothing was pushed or posted.