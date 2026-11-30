# X54 (l) plan pilots (2026-11-29, cleverly-tmle 69f2ff1e7)

Run from the cleverly-tmle root with `PYTHONPATH=. .venv/bin/python <script>`, two processes at most.

- `probe.py`, `probe_l2.py`, `probe_l4.py`: which estimates each clustered floor family computes at
  8 clusters, with each estimate's status (plan section 1.1). Every computed estimate other than the
  measured contrast read `few_cluster_estimand_plugin`; the refusals are listed in the plan.
- `pilot_point.py` (law `C=3, M=0`) and `pilot_m8.py` (law `C=-4, M=8`): the treated-share law of plan
  5.1 with a cluster covariate V, 1,000 and 800 draws per cell at 6, 8, 10 (and 6, 10) clusters,
  in-sample TMLE with the exact propensity and stacked TMLE with a GLM at `g_bounds="auto"`.
  Summaries: `share-c3-m0-summary.txt`, `share-c-4-m8-summary.txt` (`read_pilot.py`). 63 and 35
  CPU-s per 500 and 400 draws.
- `time_l.py`, `msm1.py`: CPU seconds per LTMLE fit at 10 clusters of 40 rows, one process:
  cross-fitted end-of-study 0.071, in-sample two-node 0.038, cross-fitted survival 0.061,
  cross-fitted competing 0.080, cross-fitted MSM over three regimens 0.210.

## Rev 2 additions (2026-11-30, same base)

Run as above, with `OMP_NUM_THREADS=1` for the timings. Each script's output is the `.txt` beside it.

- `probe.py`: its point loop now runs (it was `for fit in ():`, review 1 m3); `probe.txt`.
- `probe_scope.py`: every other point target of the four point families at 8 clusters (ey_obs, par,
  paf, regimes, IPSI, tilt, learned rule, projections, three arms, strata), with status or refusal
  (plan 1.1).
- `probe_ltmle_stochastic.py`: a known stochastic node regimen on both clustered `LTMLE` families.
- `time_rev2.py`: known against estimated mechanisms and MSM fits, cross-fitted and in sample, at
  4, 10 and 39 clusters (`time_rev2_threads.txt`, multithreaded BLAS) and at 10 with one thread
  (`time_rev2_one_thread.txt`).
- `hazard_range.py`, `end_range.py`: the rev 2 panel law's risks, cause incidences and end-of-study
  means by regimen and horizon (2e6 draws), plan 5.2.
- `key_power.py`: per-cell and per-key G1 and G2 pass probabilities by R (plan 5.0, M4).
- `budget_rev2.py`: the CPU-h projections of plan 5.1 to 5.3.
- `read_pilot.py` takes the CSV glob as its second argument (default `pilot_*.csv`). The rev 1 pilot
  CSVs are gone; the step-3 pilots on the declared laws keep theirs here.

## Rev 3 additions (2026-11-30, same base)

Run from a `git archive` of cleverly-tmle `69f2ff1e7` (`src`, `tests`) with `PYTHONPATH=src:.`,
`OMP_NUM_THREADS=1`, one process at a time. Each script's output is the `.txt` beside it.

- `probe_l2.txt`, `probe_l4.txt`, `probe_crd.txt`: the outputs of the three rev 1 probes (review 2
  m6). `probe_l2.py` takes about 2 minutes; its competing and repeated refusals are GLM separation
  on the package's generic panels at 8 clusters, not package refusals.
- `range_rev3.py`: every declared regimen of the panel law (the stochastic regimen at its declared
  `expit(0.4 + 0.8 L_k)`, every static plan, the rule, the continuous designs' three shifts) and
  the point share and dose laws' gated means (review 2 m7, M4, M7, m8). numpy only, 13 s.
- `sizing_rev3.py`: the key enumeration, the per-key target, the boundary cap, a simulation of the
  declared sizing rule with planning truths from the committed arm-mean coverage, and the budgets
  from per-count and per-option rates (review 2 B2, m5). Reads committed files at `69f2ff1e7`
  through `git show`; takes the cleverly-tmle checkout and an optional adequacy coverage
  (`sizing_rev3_c092.txt` is the run at 0.92, kept for the comparison in the plan's remediation
  table).
- `confirm_power.py`: the confirmation's Holm readings and their power (review 2 M1).

## Rev 4 additions (2026-11-30, same base)

Run from a `git archive` of cleverly-tmle `69f2ff1e7` (`src`, `tests`) with `PYTHONPATH=src:.`,
`OMP_NUM_THREADS=1`, one process at a time, under 2 GB. Each script's output is the `.txt` beside it.

- `probe_learned_rule.py` (review 3 B1; about 2 CPU minutes, 100 draws per cell, 50 at 39
  clusters): the learned rule's treated share and the `ate_learned_rule` SEs on rev 3's share law
  and on rev 4's rule laws (`4 a W1` in place of `0.8 a + 0.8 a V`, with the share law's latent
  `c = -4, m = 8` and with the ATE laws' `c = 3, m = 0`), in-sample known and stacked estimated,
  with the declared interacted outcome learner and with the main-terms learner (the mutation).
  Each line gives the declared pilot witness of plan test 13 and the stricter every-draw version.
  The interacted learner passes the declared witness in every rule-law cell and fails it in two
  share-law cells; the main-terms learner fails it in every cell. Last lines: the rule laws'
  population means by Monte Carlo.
- `time_learned_rule.py`: CPU seconds of the learned-rule fit with the interacted learner and of
  its truth refits, as multiples of the plain fit, at 10 and 39 clusters (largest sum 2.20,
  stacked at 10).
- `sizing_rev4.py` (run as `sizing_rev4.py <cleverly-tmle checkout> 2.20`): the key enumeration
  with the learned-rule kinds on the four rule laws, the boundary pass probability of each study's
  largest key at 6,000 and 8,000, the worst-case expected chance raises, and the budgets at the
  study R of 8,000 (review 3 m1, m2).

## Rev 5 additions (2026-11-30, same base)

Run as for rev 4: from a `git archive` of cleverly-tmle `69f2ff1e7` where a script imports the
package, `OMP_NUM_THREADS=1`, one process at a time, under 2 GB. Each script's output is the `.txt`
beside it.

- `follow_share_rev5.py` (review 4 M1, m5; numpy only, about 4 CPU minutes): the follow shares of
  the rev 5 point regimes (the six favourable ones and the two adverse rules) on the seven binary
  laws, the bound by the pooled and by the per-(regime, law) 5th percentile, and the noise at the
  rev 5 bound (measured regimes, a neutral rule, the doubled-index witness); for every
  categorical panel design, the follow shares (censored rows at 0, rows counted through their
  event) of the favourable rule, the adverse rule, the stochastic regimen, a neutral rule and the
  least-likely-level witness, the rule and stochastic bounds, and the noise at 4, 10 and 39
  clusters.
- `rule_laws_rev5.py` (review 4 m2, m3; numpy and scipy, about 3 CPU minutes): the exact
  half-space value of a rule on the rule laws against a Monte Carlo of 1e7 rows, the declared
  tabulated implementation against an adaptive one and its cost per draw, and the SD over clusters
  of each learned-rule-fit estimand on the strong, weak and anti-aligned laws.
- `probe_learned_rule_rev5.py` (review 4 M2, m1; imports `probe_learned_rule.py`): the learned
  rule on the anti-aligned laws with the declared interacted learner and the main-terms mutation,
  the witness of plan test 13 as rev 5 declares it, the SE-0 share, and the follow share of the
  realized rule, beside the aligned strong law.
- `sizing_rev5.py` (run as `sizing_rev5.py <cleverly-tmle checkout> 2.20`): the rev 4 sizing with
  ten point regimes, six rule laws, the split learned-rule contrast kinds, one adverse `LTMLE`
  rule per categorical design in S-l2, and the value integral priced per draw.
