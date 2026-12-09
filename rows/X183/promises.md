# X183 promise inventory (C1)

Pinned cleverly-tmle commit: `828bb2c7` (main, cleverly 0.2.10). One line per promise, with the
probe that tests it (`probes/pNN_*.py`, outputs in `probes/out/`). Sources: the module and function
docstrings of `src/cleverly/datasets/` (DS), `docs/api/datasets.md` (API, autodoc of DS), the
tutorials that build the shipped protocols (TUT), and plan sections 2 and 3. The 123 symbols of the
symbol map's `## X183` section are all exercised: 113 by name in a probe, and the other 10 `*_protocol()` functions through the p01 tutorials, which build all 11 protocols.

Truth checks follow one method (brief in the plan-phase notes, applied by every C2 probe): an
independent simulator written from the docstring's law, checked against the shipped frame (law
check, every conditional within 4 SE), then each truth key against about 1e6 independent draws
or an independent quadrature. A candidate needs a gap above 4 MC SE and above 1e-3, confirmed at
a second seed. Exact identities are checked to 1e-12.

## Common contract (every generator)

| # | promise | source | check |
| --- | --- | --- | --- |
| P1 | every generator returns `(frame, truth)`; `truth` maps estimand names to population values | DS `synthetic.py:21-27` | p02, p20 |
| P2 | `truth["sample_*"]` holds the realised-sample estimands, the reference for one fit | DS `synthetic.py:24-27` | p24, p26, p88, p89 (X183-F5, F6 item 6) |
| P3 | the same seed reproduces the frame and truth; a new seed changes the frame; the population truth does not depend on seed or n | DS, plan C7 | p02 (37 of 37) |
| P4 | the global NumPy and `random` states are untouched | plan C7 | p02 (37 of 37) |
| P5 | `backend=` pandas, polars or pyarrow gives the same values and truth; an unknown backend refuses | DS `backend` entries | p02 (polars identical; bogus and 'PANDAS' ValueError), p05 (pyarrow identical on all 37) |
| P6 | `seed` accepts an int, a `Generator` or None | DS | p02 (np.int64 too; -1, 1.5, 'a' NumPy errors, X183-F3) |
| P7 | a size below one and a bad cluster size refuse with one error type across siblings | plan C4, C7 | p02, p03 (X183-F3) |
| P8 | generators are usable at n = 1e5 | plan C6 | p04 (largest 1.0 s, peak 486 MB incl. 220 MB import) |
| P9 | `available()` lists `GENERATORS`; each registered generator has a binary `A` and an `ate` truth | DS | p05 |
| P10 | each `*_dgp()` factory reproduces its `make_*` frame and truth; standalone `*_truth()` equals the `make_*` truth | DS | p05 (biased and shift differ only by documented extra keys and default policies) |

## Point treatment (`synthetic.py`)

| # | promise | source | check |
| --- | --- | --- | --- |
| P11 | `DGP.truth` integrates the closed-form regressions to about 1e-5; ATT/ATC are `g`-weighted | DS module | p22, p23 (9.8e-6) |
| P12 | linear, nonlinear, bounded, weak overlap, instrument, missing outcome (3), binary outcome (rr, or), CDE, heterogeneous, clustered: every population key | DS | p21 law, p22 MC, p24 identities |
| P13 | constant-effect laws: `ate = att = atc = effect` | DS `make_linear_ate` | p24 (exact) |
| P14 | docstring numbers (heterogeneous 1.68/0.32, missing-outcome shares, clustered contrast) | DS | p24, p26 (X183-F6 items 1, 2; clustered contrast checked correct) |
| P15 | multi-arm means, contrasts, reference; shift-dose policies to about 1e-5; incremental truths | DS | p25, p26, p27 (capped shift 1e-4, X183-F7) |
| P16 | `make_biased_sample`: population keys, sampling probability and weights; `ate_selected` is what an unweighted analysis targets | DS | p26, p89 (X183-F5) |
| P17 | `make_clustered` rows share a cluster latent; `cluster_size < 2` refuses | DS | p24, p03 |
| P18 | `make_shift_dose` policies are `(delta, cap, name)` with the first as reference | DS `ShiftDGP.truth` | p03 (duplicates, X183-F4) |

## Longitudinal and survival (`longitudinal.py`, `survival_point.py`, `exact_times.py`, `heart_failure.py`)

| # | promise | source | check |
| --- | --- | --- | --- |
| P19 | `longitudinal_truth`, `longitudinal_rule_truth`, `survival_truth`, `competing_truth`, `competing_rule_truth`, `repeated_truth`: quadrature "well under 1e-10"; every regimen key | DS | p40, p41, p42 (MC, IPW, law) |
| P20 | truth functions take probabilities of treatment | DS | p03 (X183-F4; `nodes<1` raw NumPy error also X183-F4) |
| P21 | `point_survival_truth` / `make_point_survival`: arms {2, 3}, causes {1, 2}, dose, time-varying, hazard scale, continuous time, grid, end of study, clusters | DS | p43 (9 configs pass), p02, p03 (X183-F1, F2) |
| P22 | `make_point_survival` refuses invalid layout combinations and `hazard_scale` | DS `:403-418` | p03 (pass) |
| P23 | exact event times: RMST, RMTL, deaths prevented at every horizon; quadrature | DS | p44 (GH 9e-15, IPCW) |
| P24 | heart failure separable effects, 9 dose pairs, both orders | DS | p45 |

## Sequential decisions (`offers.py`, `pricing.py`, `weekly_orders.py`, `recovery.py`, `readmission.py`, `two_decisions.py`, `treatment_rules.py`)

| # | promise | source | check |
| --- | --- | --- | --- |
| P25 | offers: every policy, cohorts, documented 0.072 | DS | p60 |
| P26 | pricing: natural, price up/down, extra rises, decomposition keys, documented -0.1003; `price_rise` refuses factor <= 1 | DS | p61 (2 seeds), p03 (`pricing_truth` factors, X183-F4) |
| P27 | weekly orders: plans, tilts, tracking and missingness | DS | p62 |
| P28 | recovery: always/never/ATE, five blips, `recovery_score_truth`, `recovery_offer_count` | DS | p63 |
| P29 | team readmission: always/never/offer-only, clustered; `team_readmission_truth` | DS | p64, p03 (X183-F4) |
| P30 | two decision rules: four fixed plans, best rules and cutoffs | DS | p65 (cutoffs 4e-5, X183-F7) |
| P31 | `learned_regimen_truth`, `learned_rule_truth`: fold rules refit identically | DS | p66, p68 |
| P32 | treatment rules: law, best rule, cutoff, `treatment_rule_value`, `treatment_rule_effect`, documented 0.7197 / [0.0, 0.134] / 0.0434 | DS | p67 |

## Population and practice (`pilot.py`, `population_impact.py`, `discharge_practices.py`, `home_support.py`, `schedules.py`, `navigation.py`)

| # | promise | source | check |
| --- | --- | --- | --- |
| P33 | randomized pilot: design chances, every key | DS | p80 |
| P34 | population impact: 22 keys incl. PAR/PAF and CDE | DS | p81 |
| P35 | discharge practices: 16 keys, documented chance ranges | DS | p82, p83 |
| P36 | home support: 32 keys, projections, `home_support_effect` | DS | p84, p05 |
| P37 | contact schedules: level means, tilts, `reference=` | DS | p85, p03 (pass: an unknown reference refuses when tilts are given; with no tilts there are no contrast keys) |
| P38 | navigation doses: quadrature "<1e-9", `DOSE_PLANS` | DS | p86, p87 (1.3e-12) |
| P39 | `navigation_data` equals `make_nonlinear_bounded` renamed | DS | p88 |
| P40 | constants (`EXACT_*`, `OFFER_*`, `ORDER_*`, `PRICE_*`, `RECOVERY_*`, `SCHEDULE_LEVELS`, labels) match frames and truths | DS | p05 |

## Protocols

| # | promise | source | check |
| --- | --- | --- | --- |
| P41 | the 11 shipped `*_protocol()` designs load and fit as the tutorials show | TUT, roster focus | p01 (11 of 11 tutorials pass) |
| P42 | option arguments outside their documented sets refuse | plan C4 | p02, p03 (X183-F1, F3, F4) |
