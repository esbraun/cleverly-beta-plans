# X130 A3: detecting a misspecified pipeline on binary outcomes (research, 2026-12-02)

Asked by Eric (2026-12-02 03:02Z). Scripts and outputs in this folder. About 65 CPU-minutes.
Rates marked "engine" are population-limit predictions (`engine.py`); "refits" are real refits.
The engine matches refits (per-sample correlation 0.92 and equal means at n = 4000; within about
0.07 SD at n = 1000).

## Answer

Detection on L2 at n = 1000 is limited by the law, not the method. P-mis's true bias is 0.65 SD
(population limit; direct simulation 0.68). Every one-sample reading carries a frozen sample
error of SD 0.19 (exact) to 0.24 (`U_n`), so a confident fail needs a reading of about 0.57 to
0.67 SD. Even an oracle construction (true propensity, true potential-outcome surfaces, exact
frozen variance) detects 0.49 of samples; one keeping 100% of the bias would reach about 0.66.
The frozen SD does not shrink with n while the signal grows like sqrt(n), so the design's
per-sample resolution is about 1 estimate-SD for any outcome type (L1: P-mis reads 1.37 against
frozen 0.25; L2: 0.45 against 0.24).

The unchanged design detects at n = 4000: P-mis 20 of 20 (CP lower 0.83), P-qg 0 of 20 false
alarms with `U_n` (2 of 20 without), P-ok2 0 of 3 (refits). Engine detection 0.17, 0.63, 0.97 at
n = 1000, 2000, 4000.

## Options evaluated

| option | result | verdict |
| --- | --- | --- |
| (a) remove the frozen term | with continuous W, sum c_i Y_i is the only estimator unbiased for every mu, and its variance is the frozen term; cross-fitting the construction, half-sample copies and jackknife do not remove it. `U_n` overstates the exact frozen SD by about 22% (0.243 vs 0.181) because it ignores noise the pipeline's refit absorbs; the exact variance (a frozen-outcome parametric bootstrap, about 5x refits) lifts n = 1000 detection 0.17 to 0.28 | keep `U_n`, state it is conservative |
| (b) paired contrast with a reference pipeline | cancels no frozen error (contrast SD 0.16 to 0.19); identifies a disagreement between outcome learners (ranking, against principle 3); shifts the valid P-qg by -0.18 SD through the reference's own error, growing with n | rejected |
| (c) log-RR, log-OR, arm levels, plug-in line, sign test, one-sided | log scales read 0.44 and 0.45 vs 0.45 for the ATE; arm levels have sqrt(U) 0.5 to 0.6; plug-in SD 0.36 to 0.51; one sample shares one frozen term; one-sided only 0.17 to 0.23 | no gain |
| (d) other binary imputations | fitted latent couplings detect 0.05 (vs 0.17); true-mu coupling 0.25 but unavailable; kept-Y null reads high through a propensity-shaped surface (P-qg +0.10) | keep the plan's thin/flip; keep `cate` refused for binary |
| (e) a stronger binary law | P-mis's real-law bias saturates in the slope c1 (0.65 to 1.22 SD at n = 1000 over c1 = 0.5 to 2.0); L2 at n = 4000 has 1.22 SD, comparable to L1's 1.62 at n = 1000 | use L2 at n = 4000 |

Where L2's signal goes (P-mis mean reading, 60 samples): selected propensity 0.45 vs oracle 0.46
(the estimated propensity costs nothing when its class is in the library); the thin/flip
imputation keeps 69% of the true bias at n = 1000 and 81% at n = 4000. The binary residue
correlates with the cross-fitted reference effect (-0.55 for P-mis, -0.47 for P-qg).

Dependence on propensity structure (review M2): no option weakens it. By (I2) the reading is
Rem2_n, a product with (e - g); in the engine stress arm (main terms selected) the TMLE reading is
0.00 and the plug-in line reads -0.19 against a real-law +0.47.

## Recommendation

1. Keep the method, the imputation and `U_n` (documented as conservative by about 22% in SD;
   the frozen-outcome bootstrap named as the exact alternative, not built in A3).
2. Move L2's separating cell to n = 4000 (S1 pass probability above 0.999 at rate 0.97; S4
   retention about 0.82). L2 at n = 1000 is a printed readings arm (P-mis and P-qg, O = 10).
3. Docs: a misspecification below about 1 estimate-SD is usually not shown confidently, which is
   typical of binary outcomes at moderate n.
4. Section 3 gains rejected rows: paired contrast, log-scale targets and arm levels, half-sample
   copies.

Cost: P-mis and P-qg at n = 4000 about 0.06 to 0.07 s per fit (0.5 CPU-h for 2 x 30 x 400); P-ok2
about 2.5 s per fit (about 9 CPU-h at O = 30).

## Literature (read first-hand from arXiv; texts in the research's `lit/`, not copied)

- Abadie, Athey, Imbens & Wooldridge, arXiv:1706.01778v2, sec. 2 Comments 1 to 6, sec. 4 Lemma 3:
  the Neyman/EHW variance is conservative for the sample effect; the attribute-residualized
  analogue was tested here and does not shrink `U_n`.
- Knaus, Lechner & Strittmatter, arXiv:1810.13237v2, sec. 5.2, Table 3: keep controls, draw a
  pseudo-treatment from an estimated logit propensity, Y1 = Y0 + xi; ITEs specified, not
  estimated, "because estimation might favor similar estimators under investigation"; n = 1000
  and 4000.
- Schuler et al., Synth-Validation, arXiv:1711.00083v1, sec. 3.1: treatment-real construction;
  methods in the generator's model space are correctly specified relative to it (p. 7).

Unread, for the local reader: Aronow, Green & Lee (2014), Ann. Statist. 42(3) (sharp variance
bounds for binary potential outcomes); Fogarty (2018), JRSS-B (confirm title and volume);
Huber, Lechner & Wunsch (2013), J. Econometrics 175.
