# X45 sources (research session, relayed 2026-10-15 12:08)

Read by the local research session; files on Eric's machine in
`C:\Users\erics\Documents\Projects\cleverly-references\x45` (`NOTES.md` holds the full locator
table). R was not run.

| point | finding | locator |
| --- | --- | --- |
| time-0 row | the observed row is used as is; only time-0 treatment is overwritten by the intervention | McGrath et al. (2020) Supplement 1 (mmc1) p. 6 step 2a; `gfoRmula` 1.1.1 `simulate.R:195-222` |
| Monte Carlo sample | `nsimul` defaults to n, each unit once; `nsimul != n` draws ids with replacement; never a fixed replication per unit. Every arm reuses the same seed | mmc1 p. 6 step 2; `gformula.R:962-964, 1022-1042, 968-971`; `simulate.R:149` |
| outcome | predicted value, not a drawn outcome: predicted mean at K for end of follow-up; survival risk from predicted hazards (Y and D also drawn, every unit simulated at every time) | mmc1 p. 8 eq. 10; `simulate.R:580-600` |
| competing risk | risk(t) = mean_v sum_{k<=t} p_k (1-q_k) prod_{j<k} (1-p_j)(1-q_j) (sequential form: q first) | mmc1 p. 7 eq. 9; `simulate.R:285-315, 557-629`; `gformula.R:1126` |
| normal truncation | clamped to the observed min/max over all times by default; ranges not recomputed in bootstrap replicates | mmc1 p. 9 C.2; `gformula.R:977-987`; `simulate.R:478-496`; `bootstrap.R:195` |
| normal SD | sqrt(mean(resid^2)), divisor n, one pooled model over time | `helper.R:425-427` |
| inference | nonparametric bootstrap of ids with refit and re-simulation; percentile CI default, `ci_method='normal'` gives estimate +- 1.96 boot SD | mmc1 p. 7, C.4 p. 12; `bootstrap.R:130-200`; `gformula.R:1252-1281` |
| analytic variance, Monte Carlo error | none in paper or code; Monte Carlo noise enters only through the bootstrap's re-simulation | as above |
| code vs paper | categorical covariates take the most likely class (`predict type='class'`, `simulate.R:350`), not multinoulli draws as C.2 states; zero-inflated positive part is log-normal | `simulate.R:350`; `pred.R:116-140` |
| Robins (1986) | G-computation algorithm in words Sec. 3D p. 1412; formula eq. (4.7) Sec. 4E p. 1423 (Corollary 4.1); Monte Carlo evaluation Sec. 4I pp. 1426-1427 (averages predicted survival products, not drawn deaths); variance "bootstrap" Sec. 5A p. 1430 | selected pages read |
| Taubman et al. (2009) IJE | 200 bootstrap replicates, percentile CI; Monte Carlo contribution judged small by rerunning at the full sample size | Simulations section, Appendix 1 Step 5 (PMC publisher version) |
| Keil et al. (2014) | 4000 bootstrap replicates; Monte Carlo sample 1000 x n | Steps 2-3 (author manuscript; published version not read) |
| Westreich et al. (2012) | 500 bootstrap replicates; 50 x n and 100 x n Monte Carlo agree | author manuscript |
| Bartlett et al. (arXiv 2301.12026v2) | synthetic-data multiple-imputation variance replacing the bootstrap | arXiv only; published SMMR 2025 not read |
| Zivich et al. (arXiv 2306.10976v3) | sandwich variance for ICE only (Sec. 3.1), not the simulation form | arXiv only |
| Hernán & Robins, What If (19 Aug 2026) | TP 13.1 p. 180; Sec. 21.1 pp. 278-280; TP 21.9 p. 297 (bootstrap; Monte Carlo error not discussed) | |

## Consequences for the plan (rev 2.1)

- No published analytic variance or Monte Carlo accounting exists for the simulation form. The
  stacked interval with the per-unit Monte Carlo term is a natural extension (stacked estimating
  equation, chain rule, simulated-estimator step of R2.3, Pakes-Pollard and Newey-McFadden still
  to read), not published support. The evidence page says so, and the calibration labels of R2.6
  (including the `n_draws = 1` Monte Carlo cells) are the required repeated-sampling evidence.
- The fixed per-unit replication and the declared types depart from `gfoRmula` (resampling,
  most-likely-class categorical draws, truncation, pooled SD). The comparator configuration and
  docs name each difference. The comparator tolerance accounts for `nsimul = n` (no resampling).
- Time-0 natural treatment: `gfoRmula` overwrites only the treatment of the observed time-0 row,
  which agrees with R2.3's observed A_1 for an MTP.

## Follow-up read (relayed 2026-10-15 12:12; published pages)

| source | locator | content used |
| --- | --- | --- |
| Pakes & Pollard (1989), *Econometrica* 57(5):1027-1057 | Lemma 2.16 p. 1036 (stochastic equicontinuity, Euclidean class with square-integrable envelope); Lemma 2.17 p. 1037 (parametric form, L2(P)-continuous at theta_0); Theorem 3.1 p. 1038 and Corollary 3.2 p. 1039 (consistency); Theorem 3.3 p. 1040, proof pp. 1041-1043 (asymptotic normality under conditions (i)-(v)); Section 4 from p. 1046 (simulation estimators) | the simulated-estimator step of R2.3: the copy-averaged functional of indicator draws at fixed uniforms is a Euclidean class, L2-continuous in theta, so Lemma 2.17 gives condition (iii) and the derivative is that of the expectation |
| Newey & McFadden (1994), *Handbook of Econometrics* IV ch. 36 | Theorem 7.2 p. 2186 (nonsmooth or simulated GMM, condition (v) stochastic equicontinuity); Theorem 7.1 pp. 2185-2186; Theorem 7.3 p. 2188 does NOT cover discontinuous simulators; Lemma 2.8 p. 2137 | second citation for the same step; primitive conditions come from Pakes-Pollard, not Theorem 7.3 |
| `gfoRmula` 1.1.1 | `pred.R:298` (one pooled fit on time > 0 rows), `pred.R:40`, `helper.R:425-427` (one RMSE per covariate, divisor n), `simulate.R:165, 347, 360, 416, 427, 432` (draw SD at every t) | pooled residual SD confirmed; the comparator uses T = 2 fixtures for the covariate laws (R2.7) |
| `gfoRmula` 1.1.1 | `simulate.R:195-229` | the observed time-0 treatment is the natural value; for t > 0 it is drawn from the treatment model. Matches R2.3 |

Caveats from the reader: formulas transcribed from page images (check `<` vs `<=` before quoting
verbatim); Newey-McFadden pp. 2111-2112 and the Section 7 proofs not read.
