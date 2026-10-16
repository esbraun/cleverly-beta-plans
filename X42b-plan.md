# X42b plan: the sequential pricing tutorial (rev 1)

Owner: cloud:eimhlw. Roadmap: `docs/roadmap.md` "X42. Applied tutorials for offers and pricing" (B3).
Base: cleverly-tmle main c1b2ce12 (X40 #359, RM42b #344, Method evidence #339 merged). No new
theory, estimator, interval or registered study. Governing standard: `_x42/TUTORIAL-STANDARD.md`
with its addenda; repo rules: `docs/development/example-notebooks.md`. Model: the merged
`sequential-offers.ipynb`, its callback and `reviews/notebook-review/probes/sequential-offers/`.
Prototypes: `_x42b/` (copied from the scratchpad, see section 6).

## 1. The one lesson and the question

**Lesson.** When a price changes later engagement and engagement steers later prices, the effect
of a pricing policy is a sequential question. It needs a policy that modifies the prices the firm
would have set and stays inside the price band the data support. One regression cannot answer it,
and the further a policy moves prices, the fewer customers carry the answer.

**Reader's question** (the pricing lead of the retailer program): "If we had raised each
subscriber's monthly renewal price by 12% for three months, never above that month's price band,
what share would renew in month 3, and what would month-3 revenue be, compared with the prices the
pricing engine actually set?" A 15% cut, floored at the band, is the second policy.

What moves from `longitudinal-tmle.ipynb` and what does not:

| lesson of the old page | new home |
| --- | --- |
| a confounder affected by an earlier decision; why one regression fails both ways | this page, Step 7 (failure mode), on the price feedback |
| censoring declared as a design role, under an untestable assumption | this page (app-store billing migration), see decision D1 |
| cumulative support and the truncation curve | this page, Steps 8 and 9, where the price band is a real limit |
| a dynamic rule against a plan, paired contrast | already taught by `sequential-offers.ipynb`; not repeated |
| covariate-drop benchmark | not possible here (section 4.4); the page states the MTP row of the sensitivity table instead |
| cluster-robust longitudinal variance | dropped. No other example shows it; listed for X68 (section 8) |

## 2. The law: law P of X40 plus app-store migration

`tests/studies/mtp_pricing_common.py` holds law P (`mtp-pricing`). The tutorial uses it at
tau = 3 unchanged, so the registered study measures the same price, engagement and outcome law,
and adds a censoring node drawn from an independent random stream, so every uncensored column
equals `mtp_pricing_common.sample(n, seed, 3)` row for row.

| variable (program name) | law (X40 notation) |
| --- | --- |
| `usage` (W1) | N(0, 1) truncated to [-2.5, 2.5] |
| `engaged_t` (L_t) | Bern(expit(0.3 + 0.6 W1 - 0.35 (A_{t-1} - c_{t-1}) + 0.8 L_{t-1})), c_t = 6 + 2 L_t, A_0 = c_0 = 6, L_0 = 0 |
| `price_t` (A_t) | N(c_t + 0.3 (A_{t-1} - c_{t-1}) + 0.3 W1, 1.5^2) truncated to the declared band [4 + 2 L_t, 8 + 2 L_t] |
| `billed_here_t` (C_t, new) | Bern(expit(2.6 + 0.8 L_t - 0.5 (A_t - c_t) + 0.2 W1)) after the price; 0 ends the record. Rate 14.6% by month 3 at seed 1000 |
| `renewed` (Y) | Bern(expit(0.5 - 0.45 (A_3 - c_3) + 0.9 L_3 + 0.3 W1 - 0.1 sum_{s<3} (A_s - c_s))) |
| `revenue` (R) | Y A_3, declared support [0, 10] |

Censoring story: a subscriber who moves billing to an app store leaves the retailer's billing
data, so later engagement, prices and the renewal are unobserved. It depends on engagement and on
a high price (MAR given the recorded history). A cancellation is `renewed = 0`, not censoring.

**Policies** (X40's plans, `MAPS`/`node_policy`, re-declared in the package):

| plan | map at node t | registered? |
| --- | --- | --- |
| `natural_prices` (reference) | the engine's price | yes |
| `price_up` | 1.12 a below u_t / 1.12, held at a above it (the band ceiling binds for 19.4%, 20.2%, 20.2% of prices) | yes, `mtp-pricing` |
| `price_down` | held below l_t / 0.85, 0.85 a above (the floor binds for 17.6% to 18.9%) | yes |
| `up_6`, `up_25` (Step 8 only) | the `price_up` map with factor 1.06 or 1.25 (ceiling binds 8.6% and 45.0% at node 3) | no cell; the support key ignores the factor |

Each cap reads `engaged_t`, so every plan is already a rule tied to observed demand: engaged
customers have a higher band. A fixed price path (for example $8 every month) is not pathwise
differentiable and is refused at a continuous node (`regimen.py`); the plan cell says so in one
sentence and does not run it. No extra "engaged-only rise" rule: it would repeat the offers page's
rule-versus-plan lesson and has no registered cell (open question Q3).

**Exact truths.** Gauss-Legendre quadrature over `usage` and the three prices, split at every
break of each plan (l_t, u_t, u_t / f, l_t / 0.85), summed over the 8 engagement paths, with the
assigned (not natural) earlier prices in each later price mean. Prototype `_x42b/quad3.py`: order
8 per panel and 24 for `usage` agrees with order 20/48 to 1e-14 and runs in 0.12 s per plan.

| key | renewal | revenue |
| --- | ---: | ---: |
| `natural_prices` | 0.730130 | 5.37654 |
| `price_up` | 0.629827 | 5.06429 |
| `price_down` | 0.845040 | 5.50191 |
| `ate_regimen[price_up vs natural_prices]` | -0.100302 | -0.31225 |
| `ate_regimen[price_down vs natural_prices]` | 0.114910 | 0.12537 |
| `up_6` / `up_25` against natural | -0.058653 / -0.128338 | -0.17009 / -0.41303 |

These agree with X40's pinned 10^7-draw Monte Carlo (`TRUTHS[3]`) within 1.5 to 2.8 MC SE on one
shared sample (contrasts within 0.9 MC SE). Censoring is removed under every plan (hypothetical
strategy), so it leaves the truths unchanged.

**Inequality gates** (fast test on the exact truths, so a retune cannot erase the lesson):

| gate | value |
| --- | --- |
| the up contrast is material: `ate[price_up] <= -0.05` | -0.1003 |
| the adjust-engagement regression's limit misses by at least 0.015 (n = 400,000, `_x42b/p4.py`) | -0.0808 vs -0.1003, gap 0.0195 |
| the omit-engagement limit misses by at least 0.05 | -0.0208, gap 0.0795 |
| saturation: `ate[up_25] - ate[up_6]` smaller in size than 2.5 times `ate[up_6]` | -0.0697 vs 0.147 |
| each binding share >= 0.15 for `price_up` and `price_down` (X40's assertion) | 0.176 to 0.202 |

## 3. The DAG and its arrow table (title cell, `text` fence)

```text
 W (usage) --> L_t, A_t, C_t, Y            for t = 1, 2, 3
 L_{t-1} --> L_t --> A_t --> L_{t+1}       (price feedback: a price above the centre lowers engagement)
              |       |  \--> A_{t+1}      (the engine carries 0.3 of the last price gap)
              |       +----> C_t           (a high price pushes billing to an app store)
              +------------> C_t, Y        (engaged customers stay and renew)
 A_1, A_2 --> Y  (reference price)   A_3 --> Y --> R = Y A_3
 U - - -> A_t and Y   (assumed absent: the engine logs every input it reads)
 U - - -> C_t and Y   (assumed absent: migration depends only on the recorded history)
```

| arrow or absent arrow | assertion | role |
| --- | --- | --- |
| W to L_t, A_t, C_t, Y | usage raises engagement, price, staying and renewal | baseline confounder |
| L_t to A_t | the band and centre are 2 higher for engaged customers | confounder of the price; it also sets the support |
| A_t to L_{t+1} | coefficient -0.35 per unit above the centre | the treatment changes a later confounder |
| A_{t-1} to A_t | 0.3 of the last gap | engine persistence; history the policy must carry |
| L_t to Y (through L_3 and the gaps) | engagement raises renewal | path from the confounder to the outcome |
| A_1, A_2 to Y | -0.1 per unit of earlier gaps | reference-price effect, a direct path |
| L_t, A_t to C_t | censoring with recorded causes | informs the censoring model |
| no U into A_t and Y | strong sequential randomization (Díaz et al. 2023, Assumption 3) | encoded; design argument from the engine log, scientific judgment |
| no U into C_t and Y | migration is MAR | encoded and open, judgment |
| no arrow between customers | no reference-price spillover | no interference, protocol field |

Reading: `engaged_2` lies on A_1 -> L_2 -> Y and causes A_2. A regression that holds it fixed
blocks part of the price effect; one that omits it leaves A_2 confounded. Step 7 shows both.

## 4. The instructive comparisons

Prototype numbers at n = 10,000 (sweep: `_x42b/sweep.py`, seeds 1000 to 1199, section 6).

### 4.1 Failure mode: one regression against LTMLE (Step 7, cell `failure-mode`)

| analysis | estimand it targets | mechanism | seed 1000 | 200-draw mean (SD) |
| --- | --- | --- | ---: | --- |
| LTMLE, `price_up` | the MTP effect | each node conditions on its own history and averages it under the plan | -0.1010 (SE 0.0073) | -0.1004 (0.0075), coverage 188/200 |
| one logistic regression of `renewed` on usage, engagement 1 to 3, prices 1 to 3, complete cases, prices replaced by the plan with engagement held at its observed values | the price effect with engagement held at its natural values: a different estimand. The difference is the lesson | blocks A_t -> L_{t+1} -> Y. The model is correctly specified for E[Y given the full history], so the gap is structural, not a fitting error | -0.0796 | -0.0807 (0.0054) |
| the same regression without engagement | an association | L_t raises both the price and renewal, so a high price looks harmless | -0.0213 | -0.0210 (0.0040) |

Population limits (n = 400,000): -0.0808 and -0.0208 against the truth -0.1003; for
`price_down` 0.0975 and 0.0276 against 0.1149. Over 200 draws the adjust regression was further
from the truth than LTMLE on 193 (up) and 191 (down), and outside the LTMLE interval on 178 (89%)
and 140 (70%). The reading states "further from the truth" as a sweep result, and "outside the
interval" only "on this draw"; the omit regression lay outside on 200 of 200. The naive fit is sklearn code, so it
runs inside `with thread_limit():`.

### 4.2 Support: a larger move rests on fewer customers (Step 8, cell `support`)

One LTMLE fit of `up_6`, `price_up` (12%) and `up_25` against `natural_prices` (4.3 s). Mechanism,
stated before the code: the declared band caps each rise, so a larger factor sends more prices to
the ceiling, the density ratio concentrates on the customers whose natural price was already
high, and the effect saturates.

| plan (seed 1000) | ceiling binds, node 3 | estimate (truth) | 95% CI width | max weight, node 3 | effective n of 8510 followers |
| --- | ---: | --- | ---: | ---: | ---: |
| `up_6` | 8.6% | -0.0597 (-0.0587) | 0.0147 | 7.9 | 5223 |
| `price_up` | 19.2% | -0.1010 (-0.1003) | 0.0287 | 19.7 | 2716 |
| `up_25` | 45.0% | -0.1194 (-0.1283) | 0.0450 | 24.4 | 1503 |

A rise that would leave the band is not shown: the pre-fit check (R-a1) refuses an assigned price
outside the declared `Support`. The reading states the requirement in one sentence ("cap a rise at
the band ceiling with a piece"), as `example-notebooks.md` asks for a limit, and never executes the
refusal.

### 4.3 What the truncation curve can and cannot see (Step 9, cell `assessment`)

`result.assess(include_refits=True, arguments={"truncation_curve": {"bounds": [0.01, 0.5, 0.7, 0.8]}})`.
At a continuous node `g_bounds` bounds only the censoring and categorical factors; the price ratio
is not truncated (`longitudinal-tmle.md` "Modified treatment policies at a node"; ratio truncation
is X22(d)). Seed 1000: the bound replaces 0, 0, 304 and 3680 of 53914 score cells, and the
estimates move by at most 0.0002. The support table on the same fit shows `price_down` at node 3
with max weight 33 to 56 and effective n near 16% of followers. The reading: the curve describes
the app-store factor only, it is a descriptive estimator change and not a sensitivity interval;
the price positivity is read from the support table of Steps 8 and 9. Comparison kept because it
names a real, non-obvious distinction; it requires censoring (D1).

### 4.4 Comparisons considered and dropped

| candidate | why not |
| --- | --- |
| SDR beside LTMLE | identical to 4 decimals on seed 1000 (prototype p2). The plan cell's method table says when SDR is preferred and links "The interval under heavy cumulative density ratios" |
| g-computation under the MTP | runs (experimental, nearest G40.tau3, differs on engine); -0.0982 vs truth -0.1003 on one draw. The wrong-outcome lesson is the offers page's; a table row only |
| IPW | refused for a modified treatment policy by design (`IPWMethod`); one table row with the reason |
| complete-case LTMLE (drop migrated customers) | bias 0.0005 (up) and 0.0034 (down) at 15% censoring, n = 60,000; 0.016 even at 40% censoring. Below one SE at n = 10,000, so it teaches nothing on this law (`_x42b/p5.py`) |
| covariate-drop benchmark | `usage` is the only baseline (a design needs one) and `engaged_t` defines the band and the policy pieces, so nothing can be dropped. The sensitivity table's regime/shift row applies: state that no omitted-variable bound exists (X9) |
| synthetic deployment pilot | repeats the offers page's Step 10; the roadmap condition is "where data access permits", and none exists (Q4) |

## 5. Cell-by-cell outline (`docs/examples/sequential-pricing.ipynb`)

Seed rule, fixed before any fit: data seed 1000, the first seed of the swept range 1000 to 1199;
learners `random_state=42`; `Runtime(random_state=1000, n_jobs=1)`. n = 10,000.

| order | cell id | content | output read |
| --- | --- | --- | --- |
| 1 | `title` | situation table (data, time order, treatment, outcome, observed, counterfactual), the DAG and arrow table of section 3, learning table | none |
| 2 | `plan` | question; population; the policy as an MTP (definition, the two interpretations the identify summary prints); why not a fixed price (one sentence); why not an elasticity regression (forward pointer to Step 7); assumptions table (strong sequential randomization: judgment from the engine log; positivity: declared band plus Steps 8 to 9; consistency; no interference; MAR migration: judgment); "why this method" table tying LTMLE, the continuous node, `ratio="classifier"` (the route `mtp-pricing` registers), in-sample fitting (G39 rows) and `q_bounds` to features of the problem; a when-to-use table for LTMLE, SDR, g-computation, IPW; terms table (natural price, modified treatment policy, band/support, density ratio, effective n) | none |
| 3 | `setup` | imports, version | version |
| 4 | `data` | `frame, truth = make_sequential_pricing(10_000, seed=1000)`; shape, `list(frame.columns)`, head, missing values per column, the truth | 14.6% migrated by month 3 |
| 5 | `association` | three arrows in the data: share engaged in month 2 by month-1 price above or below the centre; mean price by engagement; renewal by engagement | arrows A_1 to L_2, L to A, L to Y |
| 6 | `protocol` | `pricing_protocol()`; summary lines | fingerprint, fields |
| 7 | `identify` | `CausalStudy` with `LongitudinalTreatment(..., continuous_treatment=PRICE_BANDS, censoring=...)`, `RegimeContrast(PRICE_PLANS, reference="natural_prices")`, `history_names(t)`, `effect.summary(protocol="fingerprint")` | history per node, the MTP assumptions and both interpretations |
| 8 | `ltmle` | `TMLEMethod(ModelSpec(outcome_learner=logistic, pseudo_learner=LinearRegression(), treatment_learner=<poly-2 logistic pipeline>, censoring_learner=logistic, ratio="classifier"), CrossFitting(enabled=False))`; summary; truth | estimates, the `experimental` label and its note: "Nearest row: G39.ltmle.tau3 (mtp-pricing), differing on missing". The reading explains the label (section 7, D1) |
| 9 | `revenue` | the same fit on `revenue` with `Targeting(q_bounds=(0.0, 10.0))` and a linear outcome learner; one sentence on R-f1 | -0.2924 (truth -0.3122) and 0.0689 (truth 0.1254) on seed 1000. The cut's interval spans zero on this draw; the reading says so |
| 10 | `failure-mode` | section 4.1, mechanism and estimands named first | three numbers beside the truth |
| 11 | `support` | section 4.2 | the table of section 4.2 |
| 12 | `assessment` | section 4.3; score equations and nuisance report rows that the reading uses | ledger rows that ran, support table, curve |
| 13 | `sensitivity` (markdown) | the regime/shift row of the sensitivity table: no omitted-variable bound for these contrasts (X9). The assumption at risk is an unlogged input of the pricing engine; name it | none |
| 14 | `method-evidence` | table: Step 8 renewal fit -> `mtp-pricing` ("this page's law without migration"); Step 9 revenue -> `mtp-pricing` (same); Step 11 -> `mtp-pricing` (`price_up` only; 6% and 25% have no cell). Gaps, one sentence each: migration with a continuous policy (hence the label); the poly-2 classifier differs from the study's screened quadratic classifier; the linear pseudo-outcome learner; 6% and 25%. Probe sentence. Links: "Validation issues special to this method" and "Limits of the continuous-policy evidence" | none |
| 15 | `interpret` | the answer, population, interval, label, unverified assumptions, unsupported conclusions (no general elasticity, no optimal price) | none |
| 16 | `where-next` | `sequential-offers.ipynb` (categorical rules, paired comparisons), `longitudinal-survival.ipynb`, the user guide and the technical entry | none |

Runtime (prototype, one core): data 0.1 s, renewal fit 2.3 s, revenue 2.0 s, naive 0.5 s,
support fit 4.3 s, assess and curve 1.5 s. About 12 s; the limit is 60 s.

## 6. Code, validation probes and runtime

| file | change |
| --- | --- |
| `src/cleverly/datasets/pricing.py` (new, modelled on `offers.py`) | `make_sequential_pricing(n, *, seed, censoring=True)`, `pricing_truth(factor plans, nodes=(8, 24))` by the quadrature of section 2, `pricing_protocol()`, `PRICE_PLANS` (the three `DynamicRegimen`s), `price_rise(factor)`, `PRICE_BANDS` (the `Support` per node), `PRICE_NODES = 3`; numpydoc with a fast Example. An independent re-implementation: it imports nothing from `tests/` |
| `src/cleverly/datasets/__init__.py`, `docs/api/datasets.md` | export and list |
| `tests/unit/test_datasets_pricing.py` (new) | (a) uncensored columns equal `mtp_pricing_common.sample(n, seed, 3)`; (b) the quadrature at tau = 2 equals `quadrature_truth`; (c) the tau = 3 truths against a fresh 10^6-draw Monte Carlo within 4 MC SE, and against `TRUTHS[3]` within 4 combined MC SE; (d) mutation controls the Monte Carlo must reject by more than 4 MC SE: previous natural instead of assigned price in the later price mean, lag term dropped, censoring weighting in the truth (raise draws if a control lacks power, CLAUDE.md nonzero witness); (e) the inequality gates of section 2; (f) binding shares |
| `docs/examples/sequential-pricing.ipynb` | the tutorial |
| `tests/unit/tutorial_semantics/sequential_pricing.py` | section 7 |
| `reviews/notebook-review/probes/sequential-pricing/` | `sweep.py` (copy of `_x42b/sweep.py` on the package generator, the notebook's exact learners), `summarize.py`, `sweep.csv`, `summary.log`, `truth.py` (quadrature without cleverly) |

Sweep: 200 draws, seeds 1000 to 1199, n = 10,000, both fits per draw plus the naive regressions
and the support-step fit: about 9 s per draw, 200 x 9 / 4 = 8 minutes on 4 cores (prototype: 4.5 s
per draw without the support fit; 60 draws in 90 s on 3 workers). Run with `run_in_background`.
Rule (example-notebooks.md): a coverage sentence needs at least 60 draws; a relation narrated
without "on this draw" must hold on at least 90% of the draws.

Prototype pilot (`_x42b/sweep200.csv`, 200 draws, poly-2 classifier, 4.2 s per draw, about
5 minutes on 3 workers):

| estimand | coverage | bias (MC SE) | mean SE / SD |
| --- | ---: | --- | ---: |
| renewal, `price_up` | 188/200 | -0.0001 (0.0005) | 0.953 |
| renewal, `price_down` | 189/200 | 0.0005 (0.0006) | 1.006 |
| revenue, `price_up` | 186/200 | 0.0099 (0.0045) | 0.962 |
| revenue, `price_down` | 189/200 | 0.0092 (0.0041) | 0.999 |

Node-3 support: `price_up` max weight 20.6 (SD 3.3), effective n 32% of followers; `price_down`
max weight 33.5 (SD 5.6), effective n 17%.

## 7. Callback checks (`tests/unit/tutorial_semantics/sequential_pricing.py`)

| check | assertion |
| --- | --- |
| data | shape (10000, 12), column list, migrated count, NaN pattern after migration |
| truth | `truth` equals `pricing_truth()` to 1e-12; the gates of section 2 |
| graph | the arrow table's coefficients against `pricing._LAW` (offers pattern `_check_graph`) |
| protocol | `assert_protocol_recorded(NOTEBOOK, "protocol", protocol, result, revenue_result, rises)`; no `replace`, so no `changed_fields` |
| design | `history_names(t)` lists as printed; `continuous_treatment` holds `PRICE_BANDS` |
| labels | every printed estimate `.support.label == "experimental"` and `.support.reason` names `G39.ltmle.tau3` and `missing` (revenue: `G39.ltmle.tau3_revenue`); a guard that fails if a later support row covers the fit, so the reading is revisited |
| fits | the narrated covers (`covers(estimate, truth)`) on this draw, and the revenue cut interval spans 0 if the reading says so |
| failure mode | adjust estimate between LTMLE and the omit estimate; each naive gap to the truth above 0.015 and 0.05; the population limits of section 4.1 against `summary.log` |
| support step | binding share, max weight and effective n increase or decrease monotonically with the factor; CI widths increase |
| curve | `delta_from_fitted` at most 0.001 in size at every bound; truncated cells 0 at 0.01 and positive at 0.8; the curve header names a descriptive estimator change |
| decimals | `UNPRINTED_DECIMALS` for every sweep number, each with `_PROBE/summary.log`, and each asserted against that file |
| prose phrases | "on this draw" beside each one-draw relation; no "Wald interval" claim beyond the label |

## 8. Links, deletions and the roadmap

| file | change | owner |
| --- | --- | --- |
| `docs/examples/longitudinal-tmle.ipynb`, `tests/unit/tutorial_semantics/longitudinal_tmle.py` | `git rm` | X42b |
| `docs/technical-reference/longitudinal-tmle.md:38` | point "A worked applied analysis" at `sequential-pricing.ipynb` and its single-regression control | X42b |
| `docs/examples/sequential-offers.ipynb` (where-next, line 1378) | replace the sentence with the pricing tutorial; markdown only, no re-execution | X42b |
| `docs/examples/msm-projections.ipynb:1496` | "Longitudinal TMLE and time-to-event outcomes estimate the per-regimen parameters" -> sequential offers and time-to-event | X42b |
| `docs/references.md:1793` | Hernán and Robins "Cited by" -> the pricing tutorial (Step 7 cites chapter 20) | X42b |
| `docs/README.md:18-30` | recount: ten tutorials; eight health, two retailer; the pricing tutorial joins the pair; drop the roadmap link | X42b |
| `docs/technical-reference/method-evidence/mtp-pricing.md`, `longitudinal-tmle.md` MTP section | a reverse link to the tutorial (examples contract: both directions) | X42b |
| `docs/examples/index.md` rows 19 and 77, toctree, retailer section row | **hand-off** to the quickstart thread: remove the longitudinal row and line 77, add the pricing row (question, entry `longitudinal-tmle.md#modified-treatment-policies-at-a-node`, failure mode "one regression holds engagement fixed or leaves it out, and misses the policy effect"), toctree entry | quickstart |
| `docs/examples/interventions.ipynb:1606` "where next" | **hand-off** to the quickstart thread: point to the pricing tutorial | quickstart |
| `docs/roadmap.md` | delete the X42 section (lines 598-615) and the B3 row at line 127; fix line ~111 (B3 "sequential baselines and the two applied tutorials" -> mark done or reword per the roadmap's closed-row convention); X68 line 920: the X42 link dies, so write "The sequential offers and pricing tutorials count as coverage" with links to the notebooks | X42b |
| `tests/prose-report.md` | `python -m tests.prose --update`; stale longitudinal-tmle rows drop | X42b |

Kept: `make_longitudinal`, `RULE_LABEL`, `longitudinal_navigation_protocol` (longitudinal-survival
and the user guide use them). `reviews/notebook-review/*longitudinal-tmle*` stay as history. Run
`git grep -n "longitudinal-tmle.ipynb\|longitudinal_tmle"` before handoff; only `reviews/` may hit.
X68 note: no example shows a cluster-robust longitudinal variance after the deletion.

Checks: ruff format/check on the tree, mypy, the fast suite (`-n 2`, background), the notebook
`--check`, LF endings, `python -m tests.prose`, `nox -s docs` with `-W`.

## 9. Decisions, risks and open questions

| id | item | recommendation |
| --- | --- | --- |
| D1 (owner) | Censoring makes every fit on the page experimental: no G39/G40/G10 row covers `missing=censoring` with a continuous policy. On this law censoring shows no visible bias (section 4.4), and billing data rarely lose renewals. Without migration, the renewal and revenue fits are **supported** (G39.ltmle.tau3, G39.ltmle.tau3_revenue, checked) and the truncation curve has nothing to bound | The plan follows the owner's decision (migration kept; the label explained; the curve teaches what it cannot see). Ask the owner to confirm. Option B: `censoring=False`; drop 4.3 and the label paragraph; censoring stays taught by the offers and survival pages |
| D2 (owner) | The truncation curve on this page moves by at most 0.0002 | keep it with the reading of 4.3, or drop it under D1 option B |
| R1 | Calibration of this configuration (poly-2 classifier, linear pseudo learner, migration) is measured only by the probe: coverage 0.93 to 0.945, SE / SD 0.95 to 1.01 (section 6). Revenue bias about 0.0095 (2.2 MC SE, under 0.16 SE) | The final sweep repeats it on the package generator. If a narrated interval's coverage falls below 0.92, use the study's quadratic classifier design (piece indicators from the declared policy) and re-sweep, or name the shortfall. The revenue truth comes from the quadrature, not the MC pins |
| R2 | `SparseInfluenceWarning` on the revenue `price_down` estimate on some draws (Kish 50 to 60) | if seed 1000 prints it, the reading explains it as the positivity of the cut; never suppress it |
| R3 | The revenue cut contrast covers zero on seed 1000 (0.0689, SE 0.057) | narrate it as inconclusive on this draw; the truth 0.125 is the teaching value |
| R4 | `mtp-pricing` publishes `reporting` with the `lmtp` comparator pending, and five-node red cells | the method-evidence table links the page only; tau = 3 cells pass |
| R5 | Re-implementing law P can drift from the study module | test (a) and (b) of section 6 pin equality |
| Q3 | Add an "engaged-only 12% rise" rule? | no (one lesson; no registered cell) |
| Q4 | Synthetic deployment pilot as in offers? | no; state that no applied data access exists |
| Q5 | File name `sequential-pricing.ipynb` (stem `sequential-pricing`) | yes, mirrors `sequential-offers` |

Plan review: Opus medium. Implementation: Sonnet (high at most). Implementation review: Opus
medium. No study design review: no registered study.
