# S-d exploration screen (plan-d section 5), 2026-12-02

Four draws of S-c's law at n = 2,000 on an exploration stream (sample seed 7,740,000 + rep, fit
seed 7,741,000 + rep; not S-d's stream). Script `joint-interval/screen_sd.py`, raw lines in
`joint-interval/screen/screen_sd.jsonl` (`screen_sd_v1.jsonl` is the first pass, full-history S
only, draws 0 and 1). cleverly-tmle `claude/project-thread-icanou` at 783af34b4. Not evidence for
any row.

## Q error (mean over regimens, horizons and nodes of the at-risk RMSE against `law_q`)

| arm | S library | mean Q RMSE | horizon-5 Q RMSE |
| --- | --- | --- | --- |
| JI (`full_path_ensemble()`, network only) | none | .0835 | .0925 |
| JS | poly2 in (W, L_t) | **.0627** | **.0695** |
| JS0 (w = 0) | poly2 in (W, L_t) | .0680 | .0760 |
| JS | poly2 in the whole history | .0743 | .0850 |
| JS0 | poly2 in the whole history | .1089 | .1413 |
| JS | main terms, whole history (JSm) | .0825 | .0918 |
| JS0 | main terms, whole history | .1155 | .1289 |

- The stack beats both of its candidates with every library (selection works in both directions:
  with a poor S the weight goes to the network and JS ≈ JI; with a good S it beats S alone).
- Weights with poly2 in (W, L_t) are interior: 0.6 to 0.95 at the horizon node, 0.2 to 0.5 at
  node 1 (the network is worse at early nodes, as the diagnosis found).
- poly2 over the whole history (3 + t columns, 44 terms at node 5 on about 200 followers)
  overfits late nodes (JS0 horizon-5 RMSE .14). **Declared S library: quasibinomial GLM on a
  degree-2 basis of (W1, W2, W3, L_t)**, the history's first three and last columns
  (`LongitudinalData.history_names`), as plan section 5 wrote it.

## Estimates (4 draws, mean error / mean SE; noise on a 4-draw mean is about 0.5)

| arm | risk_always_t3 | risk_never_t3 | ate_t3 | risk_always_t5 | risk_never_t5 | ate_t5 |
| --- | --- | --- | --- | --- | --- | --- |
| JI | -0.09 | -0.11 | +0.04 | +0.27 | -0.58 | +0.63 |
| JS | -0.32 | +0.06 | -0.23 | -0.02 | -0.44 | +0.35 |
| JS0 | -0.44 | +0.18 | -0.40 | -0.18 | -0.22 | +0.07 |

Too few draws to read bias; the pilot measures it. Mean SE is about equal across arms
(.0185 to .0187).

## Cost (4-core container, default torch threads, wall)

JI's five-member ensemble: 570 to 650 s per draw (all 5 folds). Each stack arm on the shared
networks: 0.4 to 1.2 s. Timing under `OMP_NUM_THREADS=1` for the brief is still to do.
