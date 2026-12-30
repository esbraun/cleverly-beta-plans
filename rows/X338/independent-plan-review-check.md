# X338 check of the independent review

Checked [rev 9 and the review](independent-plan-review.md) from plans `31d82bc84f` against library `fcae02df915bfdb07c1e94d8c87d6d709453331f`. All eight findings confirmed. Acceptance of the losses remains with the owner. No implementation before that decision and the amendment reading.

| Finding | Verdict and evidence | [Rev 10](plan.md) |
|---|---|---|
| 1. Default-bound losses and few-event gate | Confirmed. Both designs lose intervals, including well-covering ones. The first 100 draws below are subsets of the evidence. The old reader resets inference. | Owner decision, §§1, 2a, 5 ordinary stop and few-event gate, 7 |
| 2. Registered replay cost | Confirmed. Absence of scored clips implies no omitted curve. The product check must cover every node. Timing remains an estimate. | §5 Registered studies, steps 3–6 |
| 3. Early check of weak gates | Confirmed. Jeffreys predictive pass from the review counts is .8836 for C4 reference and .9963/.9662 for E1 shown/reference. | §5 Sizing and risk, five build probes |
| 4. No weighted or clustered gated stream | Confirmed. The laws draw independent rows. Clustered calculations and X54 have separate roles. | §§4 T1–T2 and T7, 5 evidence limit, 7 |
| 5. Weight-0 rows | Confirmed. Deletion changed R by up to .015022 and H by .043778 in `review/own.py`. | §§1, 7 known limit |
| 6. Shown coefficient and withheld contrast | Confirmed. Replicated 86/92 including 84 without a joint hit. The rare screen has 118/120 joint hits in [joint counts](probes/joint.md). | §§2a, 7 method limits |
| 7. E1 cannot establish reach performance | Confirmed. Review 5/712 added, rerun 0/17. Only Mix gates the added subset. | §5 Gates and Sizing and risk, §7 |
| 8. E alone | Confirmed. Absent O gives R=1, so even infinite H cannot fire the joint rule. | §§2 common convention, 5 registered step 4 |

## Replication

Single-threaded serial calls to the review scripts' draw functions, redirecting old paths in memory. Same seeds and truth routines. Counts are exploratory plug-in hits on the identical subset at the default (E1 uses .055) and $10^{-6}$ bounds. Every tested term was public before the joint check. No lost draws.

| Script and IDs | Term | Withheld | Hits withheld / small bound | Hits shown / small bound |
|---|---|---:|---:|---:|
| `lossc.py` 0–99, attempt 0 | d | 44/100 | 39 / 44 of 44 | 50 / 51 of 56 |
| same | V | 43/100 | 42 / 43 of 43 | 55 / 56 of 57 |
| `three.py` 0–99, root 4402, persistence 2.5, 4,000 rows | W | 22/100 | 21 / 21 of 22 | 69 / 71 of 78 |
| same | dose | 2/100 | 1 / 1 of 2 | 93 / 95 of 98 |
| `edge.py` first batch 0–39, root 90210 | dose | 23/40 | 21 / 21 of 23 | 17 / 17 of 17 |

The larger review series gives 219/700 and 220/700 for d and V, 86/410 for W (78 versus 79 hits). The early counts differ in magnitude and confirm the problem. They do not estimate a general loss rate.
Reused matching coefficient decisions in `parity.py` and refitted the unprojected comparisons. In 150 confounded draws all 58 hidden d terms had a joint contrast hit, as did 2/92 shown. In 90 three-visit draws at least one contrast hit in 20/20 hidden W and 23/70 shown. These comparisons establish no chargeable loss in the checked hidden groups. They do not settle V or the full streams.

## Code trace and limits

- `tests/studies/working_model_few_events_law.py:208,333,575` gives the estimated treatment law and zero truths. `tests/studies/working_model_few_events.py:250,323–346,430–440,475–489,524–526` sets 1%, restores inference and selects eligible attempts before the exact 99% gate. The committed decisions and gates tables give 0/2,000 per term, upper .002646.
- Under `src/cleverly/longitudinal`, `estimator.py:6147,7612–7672` separates the automatic trigger from the joint test and uses clipping for floor eligibility. `msm.py:1175–1181,1326,1471` weights contributions and solves the projection on the fitted panel. Zero score mass does not ensure deletion invariance. `sequential.py:5499,5857`, `blip.py:1401,1575` and `_prefix.py:238,606–618` locate scored clips, node fits and observed prefix products.
- Under `src/cleverly/inference`, `results.py:1355–1372` combines omissions and absolute errors. `influence.py:5115,5166` returns 1 for absent omission and requires both cuts. `tests/long_horizon_design.py:63,203` checks a design floor. The minimum nonempty `smallest_cumulative` in `hazard_multinode/pilot.csv.gz` was .008826, evidence only for recorded pilot readings.
- [Pair times](probes/table.md) give 6.54 CPU h for the five build probes before overhead. Allow about 8. The 30–60 CPU h mechanism estimate and .3 for confounded pairs require first-200 pricing. No full registration replay, new pilot, long review streams or numerical multi-step prefix test here. Missing replicate files are listed in §5. T4 and X54 remain pending.
