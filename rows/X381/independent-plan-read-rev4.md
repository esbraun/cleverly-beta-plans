# X381 independent read of rev 4

Scripts and outputs: [evidence-review/rev4](evidence-review/rev4/). The report calls that folder `scratch`.

**Blocker closed, hold can be cleared.**

0 blockers · 0 major · 3 minor

## 1. What τ bounds

**Minor · high confidence · §2, plan.md:69–80.** The coverage numbers are approximations. The rule gives a useful deterministic comparison on one fit.

Write C for the plug-in curve plus U, and F = C + V. The denominator s = SE(F) includes V. For a positive s and the same design seminorm, |SE(C) − s| ≤ SE(V) ≤ .01s, regardless of covariance. Even relative to SE(C) the discrepancy is at most 1/99. The fitted denominator is appropriate here. This says nothing by itself about a refit, the final leverage correction or the true sampling SD.

With the retained equation solved, the error is (Pₙ − P)C − PV + R, equivalently (Pₙ − P)F − PₙV + R. The observed missing correction is at most .02s. The population shift from a wrong regression is bounded by .02s **on the event** |(Pₙ − P)V| ≤ 2 SE(V). This needs calibrated design errors, enough independent information, control of nuisance fitting and a negligible remainder for inference. Selection matters.

`audit.py → audit.txt` gives a normal example with PV = .021s and SE(V) = .005s. It passes τ 1.39% of the time, always with shift above .02s. Fixed Gaussian length and shift losses are .002335 and .0000458 separately. **Smallest fix** is to call these marginal approximations and avoid implying a guarantee among kept fits.

## 2. Three witnesses

**No finding.** `witness.py → witness.txt`, seeds starting at 8130. At 1e−12 the prototype refused bounded 60/60, bounded wrong 15/15, cubic 30/30 and omit 30/30. At 1e−8 bounded covered 57/60 with mean SE/oracle 1.004. Forcing the normalized gap in cubic gave 28/30 and 1.001.

## 3. Four attacks

**No finding specific to the condition.** Declared before drawing in this report, implemented in `laws.py → laws.txt`. Seeds 9250–9289, randomized half treated, 4,000 rows unless specified. X and B occupy disjoint equal-probability cells with random signs. S = .001X, Z = S + ε(X + dB), noise SD .001 on X and 1 on B. Compare ε = 1e−12 and 1e−5 against exact truth.

| Law | Near | Full rank |
|---|---:|---:|
| 400 clusters of ten, shared treatment and noise, B alternates in half, d = 2e−6 | 39/40 | 39/40 |
| JK1, 40 PSUs, one row weighted 30, d = 4e−6 | 40/40 | 40/40 |
| 20,000 rows, additive regression omits .2AB, d = 2e−5 | 1/1, 39 refused | 37/40 |
| In-sample nearest neighbour, continuous B scaled by 10,000 as predictor, effect S + .5B, d = .008 | 0/40 | 0/40 |

Counts are plug-in interval hits. Only the wrong-regression pairs read `supported`. One near pass gives little information about conditional coverage. Interpolation defeated both ranks, with median errors −16.395 and −16.394 SE, both `experimental`.

## 4. Three recorded runs

**Minor · high confidence · §2a.3, plan.md:173–176, probes/fifth/attack.py:124–138.** The .037 maximum measures a change in standardized discrepancy. The raw discrepancy reached .479. **Smallest fix** is to name the subtraction and denominators and call the coverage measure plug-in ±1.96 SE hits.

- Run one failed its original test. Of 2,127 kept, 82 exceeded .04 and 36 exceeded .10. Even at the smallest size the cross term reached .111 and the rare log ratio .424. A wider fit can move independently of V.
- Run two lost 1,673/1,863 baselines. At zero size the difference control is affine, rank two, excluded by the rank-three minimum. Of 190 readable comparisons, three exceeded .04. Replaying seeds 1005, 1023 and 1027 gave .0633, .1524 and .0679. Each control went from rank five to seven while the near fit stayed at five and moved at most .000466 SE.
- Run three changed the yardstick after those failures. It used fresh seeds, a nonzero baseline and rank matching. Of 1,952 kept, 1,816 had matched controls, 130 used near movement alone (maximum .0025) and six lacked a baseline. Three matched SE discrepancies exceeded 3%, maximum 3.3%. One hit in 72 differed in one law. Repeated sizes share draws.

`audit.py → audit.txt` and `replay.py → replay.txt` support the comparison and design explanations. The failures rule out uniform closeness to a wider refit. The third run tests a narrower claim. The recorded .01/.02 cutoffs stayed fixed. Outcome bounds were widened after aborted starts, which can affect targeting. The final script blob matches the pre-result commit aac46eac. I found no evidence of tuning on completed third-run results.

## 5. Sparse log ratio

**Minor · high confidence · §2a.3, probes/fifth/laws.md:93.** The .4792 SE maximum had **eight** quiet events (3 + 5), seed 2014. Seed 2009 had seven and moved .3656. **Smallest fix** is to give counts by draw and distinguish baseline distances from changes.

`selected.py → selected.txt, today.txt` shows .4783 today. At seed 2014 the near pair reads `supported` with a 95% interval [−1.708e−13, 3.331e−14], δ .001492 and τ .01880. The wide assessment reads `experimental` but its pair reads `supported`. Evaluating the same local risk derivative on full-rank single and wide fits (5/5 and 8/8) gives −.00068727 and −.00094276, already .479 wide SE apart. The near estimate divided by ε is −.00068727. **No finding against τ.** The support label supplies an interval without promising stability across targeting spans.

## 6. Practical refusals

**No finding.** `check.py → check.txt` used seeds 8130–8179 in `ordinary()`. Zero refusals in 500 calls across both scales, 100 each for prediction, rounding, binary, recalibration and same split. 250 dropped a direction.

## 7. T15

**No finding.** `check.py` and `omit_terms.py → omit_terms.txt` used the fixtures in `probes/fourth/test_score_units.py:220–257`. Removing δ admits silent (δ .08714, τ .00284). Removing the mean admits wrong (.07989 mean, .01441 error). Removing the error admits cluster (.00295, .03443) and replicates (.000065, .03177). Each breaks a required refusal. Noise alone would miss the last omission.

## Scope and commands

Both worktrees stayed clean. The patched copy implements §3 item 11 with the full curve before correction and the design-specific SE. The initial rare-event scan used an invalid interval accessor. I corrected it and reran the two cited seeds using `.ci`. I ran no suite or registered study. The historical attack script blobs at f9db0665 and c2076079 were unavailable, so I used the printed tables and current draw code. I could not independently verify the 204 study draws or registered coverage from the absent `tests/canonical/score_assessment/{property-replicates,replicates}.parquet` and `tests/canonical/asymmetric-refit/score-assessment/settle.csv`.

Commands abbreviated below. Python used the supplied environment, bytecode disabled, one BLAS thread, with the copy selected in probe scripts except for `today`.

```text
git -C plans diff 19f9da4b 2efe5461 -- rows/X381/plan.md
git -C plans log --oneline 2efe5461 -- rows/X381/probes/fifth
git -C plans ls-tree aac46eac rows/X381/probes/fifth/attack.py
git -C tmle ls-files -t
git -C tmle archive -o ../scratch/src.tar HEAD src
git -C tmle archive -o ../scratch/tests.tar HEAD tests/unit
tar -xf scratch/src.tar -C scratch/copy
tar -xf scratch/tests.tar -C scratch/copy
git -C scratch/copy apply ../../plans/rows/X381/probes/fourth/prototype.patch
python scratch/witness.py
python scratch/check.py
python scratch/laws.py
python scratch/audit.py
python scratch/rare.py
python scratch/selected.py
python scratch/selected.py today
python scratch/replay.py
python scratch/omit_terms.py
```
