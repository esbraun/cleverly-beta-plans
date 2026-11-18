Probes for impl-review-5.md (cleverly-tmle 360eff5e + ed4be08e). Run from a `git archive ed4be08e`
copy with PYTHONPATH=<copy>/src:<copy> and the repository .venv python. Generic logistic (Logit of
tests/unit/test_classifier_policy_steps.py), 5 folds. Outputs as run on 2026-11-18:

table_a.py (10 draws, n = 2,000; median ratio RMSE, edge-region bias)
  T_und rule_a 0.1121 (+0.000)  parent 0.1121 (+0.000)  open 0.1520 (+0.238)  declared 0.1117 (+0.000)  omit 0.1752 (+0.222)
  Exp   rule_a 0.0666 (+0.001)  parent 0.0719 (+0.001)  open 3.6771 (+0.517)  declared 0.0412 (+0.000)  omit 3.6771 (+0.517)
w11b_numbers.py (impl-review-4 probe) at the head: r_n/r0 on draws 0-9
  1.054 1.339 1.042 1.168 1.235 1.183 0.992 1.190 1.053 0.994

used_side_tails.py (Shift(1), rows with a - 1 below the sample minimum, 20 draws at 2,000, seeds 557000+)
  G: rows 5 | truth 0.114 | fitted (a) 0.067 open 0.112 | share of (a) sq err med 0.0057 max 0.1224 | RMSE med (a) 0.0453 open 0.0447
  S: rows 1 | truth 0.618 | fitted (a) 0.046 open 0.043 | share med 0.0003 max 0.0015 | RMSE med (a) 0.8098 open 0.8110
  C: rows 8 | truth 0.128 | fitted (a) 0.034 open 0.144 | share med 0.0000 max 0.0629 | RMSE med (a) 84.35 open 91.30

atom_edge.py (atom at 0 on 25% of rows, continuous 1 + Exp(1 + W/2), atom held, Shift(0.5) above it, 5 draws)
  head:                 RMSE on continuous rows 0.042 0.033 0.065 0.071 0.114; mean fitted on [1, 1.5) (truth 0) 0.000 x5
  atom mask removed:    RMSE 3.19 3.27 4.02 5.80 2.37; mean fitted on [1, 1.5) 0.52 0.50 0.52 0.50 0.53
  (the atom-mask mutation passes test_classifier_policy_steps, test_mtp_atoms, test_mtp_component_atoms,
   test_mtp_declared_support: 155 passed)

inside_witness.py (Piecewise: Shift(-1) below 0, Shift(+1) from 0; law G with W11b's moved maximum, draws 0-4)
  head:                 r_n/r0 0.818 1.336 0.984 0.604 0.493
  inside mask removed:  r_n/r0 0.000 0.000 0.000 0.004 0.000
  (the inside-mask mutation also passes the same 155 tests)

pooled_sides.py (50/50 up/down randomizer pooled into one step set, as at a longitudinal node)
  pooled (shipped) r_n/r0 3.31 1.22 0.99 1.60 0.59 0.64 0.93 0.92 1.38 0.45
  per_branch       0.87 0.39 0.41 0.50 0.27 0.79 0.51 0.37 0.99 0.42
  open             0.27 0.22 0.16 0.36 0.19 0.30 0.24 0.18 0.37 0.34   -> no collapse from pooling

grid_moves.py run under src 5b6867c5 (what set B ran) and under ed4be08e, on every pilot draw of the
boosting, logistic, stacked, learned, cluster and ic_gap n20000 labels (15,520 draws, 35 labels):
  0 changed bin_edges digests, 0 changed cluster flags (sanity: ic_gap_C_n20000 draw 25 differs, 04a65904de vs 1ed08566bb)

doseonly.py: DoseOnlyRatio in hazard-mtp (outcome_correct)
  gaussian_classifier design (1600, 4), last column identical in both stacked halves; u = 0.5 exactly; ratio 1.0 to 1.0
  vector              design (1600, 4), same; ratio 1.0 to 1.0
hazard_steps.py: RatioLogistic (both_correct) receives a (4000, 4) design [A, step, W1, W2] at some
  nodes under rule (a), (4000, 3) under cf1fc429; converged True; the SparseInfluenceWarning pattern
  is the same on both trees (draws 0 and 2), so it is not from the step.
