# X42b plan: the sequential pricing tutorial (rev 2)

Owner: cloud:eimhlw. Roadmap: `docs/roadmap.md` "X42. Applied tutorials for offers and pricing" (B3).
Base: cleverly-tmle main c1b2ce12 (X40 #359, RM42b #344, Method evidence #339 merged). No new
theory, estimator, interval or registered study. Governing standard: `_x42/TUTORIAL-STANDARD.md`
with its addenda; repo rules: `docs/development/example-notebooks.md`. Model: the merged
`sequential-offers.ipynb`, its callback and `reviews/notebook-review/probes/sequential-offers/`.
Prototypes: `_x42b/`; the review's complete-data probes: `_x42b/review_probes/`. Rev 2 answers
`X42b-plan-review.md` (section 9). D1 is DROP: complete data, every fit `supported`.

## 1. The one lesson and the question

**Lesson.** When a price changes later engagement and the engine's later prices, and engagement
steers those prices, the effect of a pricing policy is a sequential question. It needs a policy
that modifies the prices the firm would have set and stays inside the price band the data support.
One regression cannot answer it, and the further a policy moves prices, the fewer customers carry
the answer.

**Reader's question** (the pricing lead of the retailer program): "If we had raised each
subscriber's monthly renewal price by 12% for three months, wherever the raised price stays inside
that month's price band, and otherwise kept the engine's price, what share would renew in month 3,
and what would month-3 revenue be, compared with the prices the pricing engine actually set?" The
second policy cuts each price by 15% wherever the cut price stays inside the band, and otherwise
keeps the engine's price.

Why not stop at the ceiling (one sentence in `plan`): min(1.12 a, u_t) puts a point mass on u_t,
so the map is not invertible there (Díaz et al. 2023, Assumption 4).

What moves from `longitudinal-tmle.ipynb` and what does not:

| lesson of the old page | new home |
| --- | --- |
| a confounder affected by an earlier decision; why one regression fails both ways | this page, `failure-mode`, on the price feedback and the engine's persistence |
| censoring declared as a design role, under an untestable assumption | not on this page; `sequential-offers` (consent) and `longitudinal-survival` (disenrollment) teach it |
| cumulative support | this page, `support` and `assessment`, where the price band is a real limit |
| the truncation curve | dropped; one sentence in the `support` reading (section 4.3). Owner decision D2 |
| a dynamic rule against a plan, paired contrast | already taught by `sequential-offers.ipynb`; not repeated |
| covariate-drop benchmark | `sequential-offers.ipynb`; not possible here (section 4.4) |
| cluster-robust longitudinal variance | dropped. No other example shows it for a longitudinal fit; recorded in X68 (section 8) |

## 2. The law: law P of X40

`tests/studies/mtp_pricing_common.py` holds law P (`mtp-pricing`). The tutorial uses it at
tau = 3 unchanged, so every column equals `mtp_pricing_common.sample(n, seed, 3)` row for row, and
the registered study measures this page's law.

| variable (program name) | law (X40 notation) |
| --- | --- |
| `usage` (W1) | N(0, 1) truncated to [-2.5, 2.5] |
| `engaged_t` (L_t) | Bern(expit(0.3 + 0.6 W1 - 0.35 (A_{t-1} - c_{t-1}) + 0.8 L_{t-1})), c_t = 6 + 2 L_t, A_0 = c_0 = 6, L_0 = 0 |
| `price_t` (A_t) | N(c_t + 0.3 (A_{t-1} - c_{t-1}) + 0.3 W1, 1.5^2) truncated to the declared band [4 + 2 L_t, 8 + 2 L_t]; not rounded |
| `renewed` (Y) | Bern(expit(0.5 - 0.45 (A_3 - c_3) + 0.9 L_3 + 0.3 W1 - 0.1 sum_{s<3} (A_s - c_s))) |
| `revenue` (R) | Y A_3, declared support [0, 10] |

**Policies** (X40's plans, `MAPS`/`node_policy`, re-declared in the package):

| plan | map at node t | registered? |
| --- | --- | --- |
| `natural_prices` (reference) | the engine's price | yes |
| `price_up` | 1.12 a where a < u_t / 1.12; the engine's price a elsewhere (held share 19.4%, 20.2%, 20.2%) | yes, `mtp-pricing` |
| `price_down` | the engine's price a where a < l_t / 0.85; 0.85 a elsewhere (held share 17.6% to 18.9%) | yes |
| `up_6`, `up_25` (`support` only) | the `price_up` map with factor 1.06 or 1.25 (held share 8.6% and 45.0% at node 3) | no cell; the support key ignores the factor |

Each threshold reads `engaged_t`, so every plan is a rule tied to observed demand. The `plan` cell
says in one sentence each, and runs neither: a pure 12% scale is refused before the fit
(`DataError`, 405 rows outside the support at node 1); a fixed $8 path is not pathwise
differentiable and is refused (`CapabilityError`, `regimen.py`).

**Exact truths.** Gauss-Legendre quadrature over `usage` and the three prices, split at every
plan break, summed over the 8 engagement paths, with the assigned earlier prices in each later
price mean (`_x42b/quad3.py`: order 8/24 agrees with 20/48 to 1e-14, 0.12 s per plan). The
review's independent QMC (`qmc_truth.py`, 2^20 points, 8 scrambles) agrees within 2 QMC SE.

| key | renewal | revenue |
| --- | ---: | ---: |
| `natural_prices` | 0.730130 | 5.37654 |
| `price_up` | 0.629827 | 5.06429 |
| `price_down` | 0.845040 | 5.50191 |
| `ate_regimen[price_up vs natural_prices]` | -0.100302 | -0.31225 |
| `ate_regimen[price_down vs natural_prices]` | 0.114910 | 0.12537 |
| `up_6` / `up_25` against natural | -0.058653 / -0.128338 | -0.17009 / -0.41303 |

**Decomposition** (B2). `pricing_truth` also returns three held contrasts per plan, by the same
quadrature. "Engagement held" uses the natural gap in the engagement logit; "engine held" uses it
in the next natural price mean; "both held" is the adjust regression's estimand (exact limit, O1).
`decomp.py` (QMC, 2^18 points) agrees with the truths to 1e-5. The omit limit has no closed form;
it is an approximation from one draw (n = 400,000, seed pinned in `summary.log`).

**Inequality gates** (fast test on the exact values, so a retune cannot erase the lesson). Values
are `price_up` / `price_down`.

| gate | values |
| --- | --- |
| the up contrast is material: `ate[price_up] <= -0.05` | -0.1003 |
| "both held" misses the truth by at least 0.015 | -0.0804 / 0.0973; gaps 0.0199 / 0.0176 |
| engagement path: truth minus "engagement held" at least 0.005 in size | held -0.0906 / 0.1050; paths 0.0097 / 0.0099 |
| engine path: truth minus "engine held" at least 0.005 in size | held -0.0900 / 0.1081; paths 0.0103 / 0.0068 |
| the omit limit misses by at least 0.05 (approximation) | -0.0205 / 0.0273; gaps 0.0798 / 0.0876 |
| saturation: `ate[up_25] / ate[up_6]` at most 3, against 25/6 = 4.17 for a linear response (O2) | 2.19 |
| each held share >= 0.15 for `price_up` and `price_down` (X40's assertion) | 0.176 to 0.202 |

## 3. The DAG and its arrow table (title cell, `text` fence)

```text
 W (usage) --> L_t, A_t, Y                       for t = 1, 2, 3
 L_{t-1} --> L_t --> A_t --> L_{t+1}             (price feedback: a price above the centre lowers engagement)
    |                 |  \--> A_{t+1}            (the engine carries 0.3 of the last price gap)
    +-----------------|-----> A_t                (the last gap is read from the last centre)
                      +-----> Y                  (A_3 directly; A_1, A_2 as a reference price)
 L_1, L_2, L_3 --> Y      Y --> R = Y A_3
 U - - -> A_t and Y   (assumed absent: the engine logs every input it reads)
```

Coefficients are on the raw variables, as `pricing._LAW` implies them; `_check_graph` asserts each.

| arrow or absent arrow | coefficient in the law | role |
| --- | --- | --- |
| W to L_t, A_t, Y | +0.6 (logit), +0.3 (price mean), +0.3 (logit) | baseline confounder |
| L_t to A_t | +2 on the centre and on both band limits | confounder of the price; it also sets the support |
| A_{t-1}, L_{t-1} to A_t | +0.3 and -0.6 (0.3 x -2, the last centre) on the price mean | engine persistence; the policy must carry it |
| A_{t-1}, L_{t-1} to L_t | -0.35 and +1.5 (0.8 direct, +0.7 through the gap centre) on the logit | the treatment changes a later confounder |
| A_3; A_1, A_2 to Y | -0.45; -0.1 each, on the logit | current price; reference-price effect |
| L_3; L_1, L_2 to Y | +1.8 (0.9 direct, +0.9 through the gap centre); +0.2 each (lag centres) | path from the confounder to the outcome |
| no U into A_t and Y | strong sequential randomization (Díaz et al. 2023, Assumption 3) | encoded; design argument from the engine log, judgment |
| no arrow between customers | no reference-price spillover | no interference, protocol field |

Reading: `engaged_2` lies on A_1 -> L_2 -> Y and causes A_2, and A_1 also moves A_2 through the
engine. A regression that holds engagement and the later prices at their observed values blocks
both paths. One that omits engagement leaves every price confounded. `failure-mode` shows both.

## 4. The instructive comparisons

Seed-1000 numbers: `drop_probe.py` (`drop_1000.log`). Sweep: `sweep_drop200.csv`, seeds 1000 to
1199, n = 10,000, the plan's learners on complete data.

### 4.1 Failure mode: one regression against LTMLE (cell `failure-mode`)

Before the code the cell names both blocked paths: A_t -> L_{t+1} -> Y and A_t -> A_{t+1} -> Y.

| analysis | estimand it targets | mechanism | seed 1000 | 200-draw mean (SD) |
| --- | --- | --- | ---: | --- |
| LTMLE, `price_up` | the MTP effect | each node conditions on its own history and averages it under the plan | -0.1026 (SE 0.0065) | -0.1005 (0.0066), coverage 186/200 |
| one logistic regression of `renewed` on usage, engagement 1 to 3, prices 1 to 3; prices replaced by the plan | mean renewal under the plan's prices with engagement and the engine's next natural prices held at the values they took under the engine's prices: a natural-direct-effect type of quantity, a different estimand | blocks both paths; each supplies about half of the 0.020 gap (section 2). The model is correctly specified for E[Y given the full history], so the gap is structural, not a fitting error | -0.0796 | -0.0807 (0.0049) |
| the same regression without engagement | an association, confounded by engagement | L_t raises both the price and renewal, so a high price looks harmless | -0.0202 | -0.0207 (0.0036) |

`price_down`, seed 1000: LTMLE 0.1050 (0.0896, 0.1205), adjust 0.0938, omit 0.0268. Narration
(sweep, up / down; 90% rule): adjust further from the truth than LTMLE 193 / 184 of 200, general.
Adjust outside the LTMLE interval 193 / 127: say it for `price_up` only, "on this draw";
`price_down` lies inside at seed 1000. Omit outside 200 / 200 and adjust between LTMLE and omit
200 / 199: general. The naive fit is sklearn code, so it runs inside `with thread_limit():`.

### 4.2 Support: a larger move rests on fewer customers (cell `support`)

One LTMLE fit of `up_6`, `price_up` (12%) and `up_25` against `natural_prices` (3.0 s). Mechanism,
stated before the code: a larger factor pushes more natural prices past u_t / f, so the plan leaves
more prices at the engine's value. The moved prices concentrate the density ratio on fewer
customers, and the effect saturates.

| plan (seed 1000) | held share, node 3 | estimate (truth) | 95% CI width | max weight, node 3 | effective n of 10,000 |
| --- | ---: | --- | ---: | ---: | ---: |
| `up_6` | 8.6% | -0.0599 (-0.0587) | 0.0130 | 5.7 | 6577 |
| `price_up` | 19.2% | -0.1026 (-0.1003) | 0.0253 | 13.7 | 3517 |
| `up_25` | 45.0% | -0.1223 (-0.1283) | 0.0390 | 19.7 | 1996 |

Printed columns: `regimen, time, n_followed, max_weight, effective_n, share_truncated`; not
`share_assigned_1`, which prints about 1.0 at a continuous node (O4). The reading names the model
(the cumulative ratio of the poly-2 classifier) and its blind spot (an error in that ratio). No
exact-ratio column: it needs a new public helper. The reading says that the threshold piece keeps
the engine's price wherever the moved price would leave the band, and that R-a1 refuses a price
outside the declared `Support` (stated, never executed).

### 4.3 Truncation (one sentence in the `support` reading, no cell)

The reading quotes `share_truncated` = 0 and says why: `g_bounds` bounds only censoring and
categorical treatment factors, so on complete data it bounds nothing for a continuous-node price
ratio. Ratio trimming is X33(d), "ratio trim" (O5). `curve.py`: 0 of 60,000 cells at every bound.

### 4.4 Comparisons considered and dropped

| candidate | why not |
| --- | --- |
| SDR beside LTMLE | identical to 4 decimals on seed 1000 (censored prototype p2; re-check on complete data). The plan cell's method table says when SDR is preferred and links "The interval under heavy cumulative density ratios" |
| g-computation under the MTP | runs (experimental); -0.0982 vs truth -0.1003 on one censored draw. The wrong-outcome lesson is the offers page's; a table row only |
| IPW | refused for a modified treatment policy by design (`IPWMethod`); one table row with the reason |
| covariate-drop benchmark | `usage` is the only baseline and `engaged_t` defines the band and the policy pieces, so nothing can be dropped. State that no omitted-variable bound exists (X9) |
| synthetic deployment pilot | repeats the offers page's Step 10; the roadmap condition is "where data access permits", and none exists (Q4) |

## 5. Cell-by-cell outline (`docs/examples/sequential-pricing.ipynb`)

Seed rule, fixed before any fit and not re-chosen after the complete-data results: data seed 1000,
the first seed of the swept range 1000 to 1199; learners `random_state=42`;
`Runtime(random_state=1000, n_jobs=1)`. n = 10,000. Runtime (`drop_probe.py`, one core): renewal
2.6 s, revenue 1.9 s, factor ladder 3.0 s, assessment 1.7 s, script 9.3 s; the limit is 60 s.

| order | cell id | content | output read |
| --- | --- | --- | --- |
| 1 | `title` | situation table (data, time order, treatment, outcome, observed, counterfactual), the DAG and arrow table of section 3, learning table | none |
| 2 | `plan` | question (B1 wording); population; the policy as an MTP (definition, the two interpretations the identify summary prints); why the policy keeps the engine's price at the band edge; why not a fixed price or a pure scale; why not an elasticity regression (pointer to `failure-mode`); assumptions table (strong sequential randomization: judgment from the engine log; positivity: declared band plus `support`; consistency; no interference); "why this method" table tying LTMLE, the continuous node, `ratio="classifier"` (the route `mtp-pricing` registers), in-sample fitting (G39 rows) and `q_bounds` to features of the problem; a when-to-use table for LTMLE, SDR, g-computation, IPW; terms table (natural price, modified treatment policy, band/support, held share, density ratio, effective n) | none |
| 3 | `setup` | imports, version | version |
| 4 | `data` | `frame, truth = make_sequential_pricing(10_000, seed=1000)`; shape (10000, 9), `list(frame.columns)`, head, the truth | no missing values |
| 5 | `association` | three arrows in the data: share engaged in month 2 by month-1 price above or below the centre; mean price by engagement; renewal by engagement | arrows A_1 to L_2, L to A, L to Y |
| 6 | `protocol` | `pricing_protocol()`; summary lines | fingerprint, fields |
| 7 | `identify` | `CausalStudy` with `LongitudinalTreatment(..., continuous_treatment=PRICE_BANDS)`, `RegimeContrast(PRICE_PLANS, reference="natural_prices")`, `history_names(t)`, `effect.summary(protocol="fingerprint")` | history per node (as `ident.py` prints), the MTP assumptions and both interpretations |
| 8 | `ltmle` | `TMLEMethod(ModelSpec(outcome_learner=logistic, pseudo_learner=LinearRegression(), treatment_learner=<poly-2 logistic pipeline>, ratio="classifier"), CrossFitting(enabled=False))`; summary; truth | -0.1026 (-0.1152, -0.0899) and 0.1050 (0.0896, 0.1205) against -0.1003 and 0.1149; label `supported`. The reading quotes `.support.reason` and says in one sentence what `supported` means (B5) |
| 9 | `revenue` | the same fit on `revenue` with `Targeting(q_bounds=(0.0, 10.0))` and a linear outcome learner; one sentence on R-f1 | -0.3130 (-0.4223, -0.2038), truth -0.3122; 0.0740 (-0.0316, 0.1796), truth 0.1254. The cut's interval spans zero on this draw (60 of 200 draws). The reading names the linear learner's bias (R1) |
| 10 | `failure-mode` | section 4.1, both paths and the estimands named first | three numbers beside the truth, per plan |
| 11 | `validation-heading` (markdown, O6) | a "Validation" heading, as in `sequential-offers.ipynb` ("Validation: what each check can and cannot show") | none |
| 12 | `support` | section 4.2 and the truncation sentence of 4.3 | the table of section 4.2 |
| 13 | `assessment` | `result.assess()` on the renewal fit; score equations, the support report (`price_down` node 3: max weight 31.5, effective n 1541, the 15.4% minimum ratio the summary prints) and the nuisance report | ledger rows that ran |
| 14 | `sensitivity` (markdown) | the regime/shift row of the sensitivity table: no omitted-variable bound for these contrasts (X9). The assumption at risk is an unlogged input of the pricing engine; name it | none |
| 15 | `method-evidence` | section 5.1 | none |
| 16 | `interpret` | the answer, population, interval, held-price wording, what `supported` covers, unverified assumptions, unsupported conclusions (no general elasticity, no optimal price) | none |
| 17 | `where-next` | `sequential-offers.ipynb` (categorical rules, censoring, paired comparisons), `longitudinal-survival.ipynb`, the user guide and the technical entry | none |

### 5.1 The `method-evidence` cell (B5)

The cell links the pages and copies no study numbers or row ids. Its table maps the renewal fit,
the revenue fit and the factor ladder (`price_up` only) to `mtp-pricing`, "this page's law". Gap
sentences: (1) the registered cells read a learned ratio only for the `price_up` mean, not for a
contrast or `price_down`; (2) the study's learned ratio is a screened quadratic classifier with the
policy's piece indicators, and this page's poly-2 classifier has none; (3) revenue has one cell,
the `price_up` mean with a correct outcome model, so no cell measures a revenue contrast,
`price_down` or a linear outcome learner; (4) no cell measures the 6% and 25% factors. Probe
sentence: this page's sweep (`reviews/notebook-review/probes/sequential-pricing/`) measures this
configuration. Links: "Validation issues special to this method", "Limits of the continuous-policy
evidence".

`ltmle` reading on `supported`: a registered row covers this configuration (engine, node count,
splitting, outcome scale, ratio route). It does not mean that a study measured this learner, plan
or factor.

## 6. Code, validation probes and runtime

| file | change |
| --- | --- |
| `src/cleverly/datasets/pricing.py` (new, modelled on `offers.py`) | `make_sequential_pricing(n, *, seed)` (no censoring keyword; docstring states that prices are not rounded, O8), `pricing_truth(factor plans, nodes=(8, 24))` with the decomposition keys of section 2, `pricing_protocol()`, `PRICE_PLANS` (the three `DynamicRegimen`s), `price_rise(factor)`, `PRICE_BANDS` (the `Support` per node), `PRICE_NODES = 3`; numpydoc with a fast Example. An independent re-implementation: it imports nothing from `tests/` |
| `src/cleverly/datasets/__init__.py`, `docs/api/datasets.md`, `docs/api/object-index.rst` (O3) | export and list; `test_documentation_api` checks that the two pages agree |
| `tests/unit/test_datasets_pricing.py` (new) | (a) every column equals `mtp_pricing_common.sample(n, seed, 3)`; (b) the quadrature at tau = 2 equals `quadrature_truth`; (c) the tau = 3 truths against a fresh 10^6-draw Monte Carlo within 4 MC SE, and against `TRUTHS[3]` within 4 combined MC SE; (d) mutation controls the Monte Carlo must reject by more than 4 MC SE: previous natural instead of assigned price in the later price mean, lag term dropped; and each single-path held value against a Monte Carlo that holds that path (raise draws if a control lacks power); (e) the gates of section 2, including both decomposition paths; (f) held shares |
| `docs/examples/sequential-pricing.ipynb`, `tests/unit/tutorial_semantics/sequential_pricing.py` | the tutorial; its callback (section 7) |
| `reviews/notebook-review/probes/sequential-pricing/` | `sweep.py` (from `sweep_drop.py`, on the package generator, the notebook's exact learners, plus the factor-ladder fit), `summarize.py`, `sweep.csv`, `summary.log` (also the omit limit at n = 400,000 with its seed), `truth.py` (quadrature without cleverly) |

Sweep: 200 draws, seeds 1000 to 1199, n = 10,000, complete data; about 7.5 s per draw with the
factor ladder, 9 minutes on 3 workers, `run_in_background`. Re-pin every sweep number from the
package generator. Rule (example-notebooks.md): coverage needs 60 draws; a relation narrated
without "on this draw" holds on 90% of them. Review probe (`sweep_drop200.csv`, 4.6 s per draw):

| estimand | coverage | bias (MC SE) | mean SE / SD |
| --- | ---: | --- | ---: |
| renewal, `price_up` | 186/200 | -0.0002 (0.0005) | 0.959 |
| renewal, `price_down` | 187/200 | 0.0003 (0.0005) | 1.034 |
| revenue, `price_up` | 185/200 | 0.0092 (0.0040) | 0.960 |
| revenue, `price_down` | 191/200 | 0.0080 (0.0038) | 1.023 |

Node-3 support: `price_up` max weight 15.1 (SD 2.1), effective n 35.9% of n; `price_down` max
weight 32.4 (SD 5.4), effective n 15.2%. Every draw labels both fits `supported`.
`SparseInfluenceWarning` on 55 of 200 draws, not at seed 1000.

## 7. Callback checks (`tests/unit/tutorial_semantics/sequential_pricing.py`)

| check | assertion |
| --- | --- |
| data, truth | shape (10000, 9), column list, no missing values; `truth` equals `pricing_truth()` to 1e-12; the gates of section 2 |
| graph | each coefficient of the arrow table of section 3 against `pricing._LAW` (offers pattern `_check_graph`), including L_{t-1} to A_t and the L to Y coefficients |
| protocol | `assert_protocol_recorded(NOTEBOOK, "protocol", protocol, result, revenue_result, rises)`; no `replace`, so no `changed_fields` |
| design | `history_names(t)` lists as printed; `continuous_treatment` holds `PRICE_BANDS` |
| labels | every printed estimate `.support.label == "supported"` and `.support.reason` names `G39.ltmle.tau3` (revenue: `G39.ltmle.tau3_revenue`); the check fails if the label changes, so the reading is revisited |
| fits | the narrated covers (`covers(estimate, truth)`) on this draw; the revenue cut interval spans 0 |
| failure mode | adjust estimate between LTMLE and the omit estimate; `price_up` adjust outside the LTMLE interval; `price_down` adjust inside, so no prose claims "outside" for it; the exact "both held" values and the omit approximation of section 2 against `summary.log` |
| support step | held share, CI width and max weight increase with the factor; effective n decreases; `share_truncated` is 0 in every row; `share_assigned_1` not printed |
| decimals | `UNPRINTED_DECIMALS` for every sweep number, each with `_PROBE/summary.log`, and each asserted against that file |
| prose phrases | "on this draw" beside each one-draw relation; no "cap" or "floor" for the plans; "supported" explained once |

## 8. Links, deletions and the roadmap

All rows are X42b and land in one PR (B6). The four quickstart-adjacent edits are pending the
coordinator's OK. Fallback: the coordinator sets a merge order, and X42b follows it.

| file | change |
| --- | --- |
| `docs/examples/longitudinal-tmle.ipynb`, `tests/unit/tutorial_semantics/longitudinal_tmle.py` | `git rm` |
| `docs/examples/index.md:19, 77, 117` | 19: replace the longitudinal row with the pricing row (question, entry `longitudinal-tmle.md#modified-treatment-policies-at-a-node`, failure mode "one regression holds engagement and the engine's later prices fixed, or leaves engagement out, and misses the policy effect"); 77: remove the line, add the tutorial to the retailer section; 117: toctree `longitudinal-tmle` -> `sequential-pricing` |
| `docs/examples/interventions.ipynb:1606` "where next" | point to the pricing tutorial; markdown only |
| `docs/technical-reference/longitudinal-tmle.md:38` | point "A worked applied analysis" at `sequential-pricing.ipynb` and its single-regression control |
| `docs/examples/sequential-offers.ipynb:1378` (where-next) | replace the sentence with the pricing tutorial; markdown only, no re-execution |
| `docs/examples/msm-projections.ipynb:1496` | "Longitudinal TMLE and time-to-event outcomes estimate the per-regimen parameters" -> sequential offers and time-to-event |
| `docs/references.md:1793` | Hernán and Robins "Cited by" -> the pricing tutorial (`failure-mode` cites chapter 20) |
| `docs/README.md:18-30` | recount: ten tutorials; eight health, two retailer; the pricing tutorial joins the pair; drop the roadmap link |
| `docs/technical-reference/method-evidence/mtp-pricing.md`, `longitudinal-tmle.md` MTP section | a reverse link to the tutorial (examples contract: both directions) |
| `docs/roadmap.md` | delete the X42 section (lines 598-615) and the B3 row at line 127; fix line ~111 per the closed-row convention, and record there that the owner accepts the truncation sentence in place of the curve (D2); X68 (line ~920): the X42 link dies, so write "The sequential offers and pricing tutorials count as coverage" with links, and add one sentence that no example shows a cluster-robust longitudinal variance (`cluster=` on `LongitudinalTreatment`) after the deletion (O7) |
| `tests/prose-report.md` | `python -m tests.prose --update`; it holds no `examples/longitudinal-tmle` rows today |

Kept: `make_longitudinal`, `RULE_LABEL`, `longitudinal_navigation_protocol` (studies,
longitudinal-survival and the user guide use them). `reviews/notebook-review/*longitudinal-tmle*`
stay as history. Before handoff run `git grep -n "longitudinal-tmle\b"` and filter out
`technical-reference/longitudinal-tmle.md`; only `reviews/` may hit. This form also catches the
toctree entry.

Checks: ruff format/check on the tree, mypy, the fast suite (`-n 2`, background), the notebook
`--check`, LF endings, `python -m tests.prose`, `nox -s docs` with `-W`.

## 9. Decisions, risks and open questions

| id | item | recommendation |
| --- | --- | --- |
| D1 (owner) | Censoring | closed: DROP (owner confirming on a card). Complete data; the fits print `supported` (G39.ltmle.tau3, G39.ltmle.tau3_revenue) |
| D2 (owner) | X42 asks for a truncation curve; on complete data it truncates nothing | drop the curve; one sentence in `support` (section 4.3). Owner confirms; the roadmap closing edit records it |
| D3 (coordinator) | the four index and interventions edits move from the quickstart thread to X42b (B6) | pending the OK; fallback is the coordinator's merge order |
| R1 | Revenue bias about 0.009 (2.3 MC SE) on complete data, so the linear outcome learner causes it. Revenue `price_up` coverage 0.925 | the final sweep repeats it. Below 0.92 for a narrated interval: switch to the study's quadratic classifier design and re-sweep, or name the shortfall. The revenue reading names the bias |
| R2 | `SparseInfluenceWarning` on 55 of 200 draws (revenue `price_down`), not at seed 1000 | if the package generator's seed 1000 prints it, the reading explains it as the positivity of the cut; never suppress it |
| R3 | The revenue cut contrast spans zero on seed 1000 (0.0740, SE 0.0539) and on 60 of 200 draws | narrate it as inconclusive on this draw; the truth 0.1254 is the teaching value |
| R4, R5 | `mtp-pricing` is `reporting` (`lmtp` pending, five-node red cells); law P re-implemented can drift | the cell links the page only, tau = 3 cells pass; tests (a) and (b) pin equality |
| Q3 to Q5 | an "engaged-only rise" rule; a deployment pilot; the file name | no (one lesson, no cell); no (no data access); `sequential-pricing.ipynb` |

**Disposition of the review's findings:**

| finding | change in rev 2 |
| --- | --- |
| B1 policy wording | question, section 2 policy table, 4.2 mechanism and readings say "otherwise keeps the engine's price"; "held share"; one sentence on why no ceiling cap; prose check bans "cap"/"floor" |
| B2 two blocked paths | lesson, section 3 reading and 4.1 name both paths; exact decomposition in `pricing_truth`; a 0.005 gate per path and plan; mutation control (d) |
| B3 DAG | L_{t-1} to A_t (-0.6), L_{t-1} to L_t (+1.5), L to Y (+1.8, +0.2) and every coefficient in the arrow table; `_check_graph` asserts them |
| B4 complete data | censoring, migration, MAR row, curve cell and complete-case row removed; every number re-derived from the review probes; shape (10000, 9); `supported` labels |
| B5 method evidence | four gap sentences (section 5.1); the `ltmle` reading says what `supported` means and does not mean; no row ids in the cell |
| B6 one PR | the four link edits move into section 8 (D3) |
| O1, O2 | adjust limit is the exact "both held" value, omit limit an approximation; saturation gate on the ratio against 25/6 |
| O3, O5, O8 | `object-index.rst` in section 6; X33(d) "ratio trim"; docstring: prices are not rounded |
| O4 | poly-2 classifier named, its blind spot stated, `share_assigned_1` dropped; exact-ratio column declined |
| O6, O7 | `validation-heading` before `support`; X68 sentence in the roadmap edit |

Plan review: Opus medium. Implementation: Sonnet (high at most). Implementation review: Opus
medium. No study design review: no registered study.
