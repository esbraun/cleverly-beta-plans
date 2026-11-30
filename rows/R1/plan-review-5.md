# R1 plan review 5: rev 7 (pilot remediation)

**Verdict: amend, then implement.** 0 blockers, 3 majors, 5 minors, 4 nits.

The control-variate (CV) SE ratio is sound. Its algebra is exact. The coded oracle matches
`var_eff` within 0.1% on every law. Every claimed figure reproduces to the printed digit, and the
weak-overlap diagnosis holds. One of the two witnesses that the plan says guard the statistic does
not bite, however, and nothing else in the plan checks the one quantity the statistic depends on.
That is the main amendment.

Scope: `git diff HEAD -- rows/R1/plan.md` (rev 6 to 7), the "Pilot remediation (rev 7)" section of
plan-review-4.md, `proto/rev7/`, the progress.md pilot readings, and the r1-studies worktree at
8f2ac426. Scripts are in `rows/R1/proto/review5/` and run from that worktree with
`PYTHONPATH=<wt>/src:<wt>`:

- `check.py var|pooled|witness|paired|power|wo <diag_wo.jsonl>`
- `extension.py`
- `trend.py`

## Checks that pass (no finding)

1. **The algebra is exact.** On any sample,
   `Var-hat(e - L) + 2 Cov-hat(e - L, L) = Var-hat(e) - Var-hat(L)`. So
   `SD_cv^2 = Var-hat(e) + (var_eff/n - Var-hat(L))`: a control variate with coefficient 1.
   - It is unbiased for `Var(e)` if and only if `n Var(L_coded) = var_eff`, whatever `L`'s relation
     to the estimator. A poorly matched `L` costs only the variance reduction.
   - `L` is a mean of i.i.d. rows that involves no fit. Cross-fitting, MAR and MTP therefore do not
     enter `Var(L)`.
   - The denominator targets the estimator's true SD, and the reported SE enters only the
     numerator. The statistic cannot hide an SE deficit. A missing curve term, a missing MAR
     `1/pi`, or the plug-in-only SE (C-invalid) still reads far below 0.93.
   - The SE from the untargeted curve would pass, but it would pass any calibration instrument,
     because it differs from the targeted SE at O(n^-1/2) (see m4).
2. **The coded oracle has the right variance** (`check.py var`, 4,000,000 rows per law).
   `Var(phi_coded)/var_eff` reads:

   | law | ATE | log RR |
   | --- | --- | --- |
   | NA | 0.9990 | 0.9990 |
   | DL-point | 1.0004 | 1.0009 |
   | DL-mar | 0.9995 | 0.9999 |
   | WO moderate | 0.9989 | 0.9991 |
   | DL-mtp smooth | 1.0005 | |

   The SEs are 0.0007-0.0014.
3. **Every claimed ratio reproduces exactly** (`cvratio.py point|direct`):

   | row | CV ratio (bootstrap SD) | empirical ratio |
   | --- | --- | --- |
   | A-both ate | 1.0038 (0.0025) | 1.033 |
   | A-both rr | 1.0054 (0.0026) | 1.043 |
   | D-both ate | 0.9852 (0.0046) | 1.014 |
   | D-both rr | 0.9860 (0.0050) | 1.023 |
   | DL-point | 0.9706 (0.0078) | 0.952 |
   | DL-mar | 0.9660 (0.0095) | 0.970 |
   | DL-mtp | 0.9832 (0.0022) | 0.977 |
   | DL-na | 0.9719 (0.0072) | 0.951 |

   Other figures that reproduce:
   - The paired D/A mean-SE ratio is 0.9762 (bootstrap SD 0.0005).
   - The mean SE over the efficient SD is 1.001, 1.013, 1.009 and 0.990 (DL-point, DL-mar, DL-na,
     DL-mtp).
   - `sizecv.py` reproduces the family probabilities: riesz-direct 0.968 at R = 4,000 (DL-mar
     0.974), and riesz-point 0.999 at 3,200.
   - `paired_separation` reproduces 0.810 at R = 3,200, 0.949 at 10,000 and 0.958 at 12,000. The
     detection check reads 1.0.
4. **Weak overlap: the diagnosis holds.**
   - On the 1,200 fresh draws (`diag_wo.jsonl`), coverage is 0.943 (analytic) and 0.939 (direct),
     and the CV ratios are 1.003 and 0.975. The 200-draw blocks range from 0.92 to 0.985.
   - Regenerating the pilot's own 200 moderate draws shows that the data block itself was low:
     the oracle linear term alone, with no fit, covers 0.915 at the efficient SD (0.945 on the
     fresh draws).
   - On those 200 pilot draws the CV ratios are 1.007 and 0.972, and the correlation between the
     estimate's error and `L` is 0.997 and 0.986.
   - At a true coverage of 0.94, a 200-draw reading of 0.915 or less has probability 0.095. The
     floor (lower bound 0.90) passes easily on the extended 1,200 draws, even with the low block
     included (expected about 0.935).
5. **The direct shortfall shrinks with n**, which supports "second order" (`trend.py`, CV ratio at
   n = 1,000 / 2,000 / 4,000):

   | law | n = 1,000 | n = 2,000 | n = 4,000 |
   | --- | --- | --- | --- |
   | DL-point | 0.917 | 0.957 | 0.971 |
   | DL-na | 0.957 | 0.966 | 0.972 |
   | DL-mtp | 0.973 | 0.986 | 0.983 |
   | DL-mar | 0.947 | 0.932 | 0.966 |

   DL-mar is noisy (200 draws at the two smaller rungs).
6. **Budget arithmetic.**
   - Runs: 63 + 46 + 58 + 3.3 = 170 CPU-h. Pilots: 1.4 + 7.3 + 0.4 = 9.1 CPU-h. Total 179.
   - Budgets: 79 + 2 + 57 + 75 + 9 + 4 + 0.5 = 227, plus 24 contingency, so 251 at most.
   - Spent: 2.4 + 3.1 + 0.2 = 5.7 CPU-h.
   - The point pilot's per-fit times (0.1-1.9 s over about 25 fits) agree with the 19 s smoke rate.
7. **Q2: a 3% short SE with coverage about 0.94 is acceptable under the plan's band.** The band is
   [0.93, 1.07] and coverage must lie in [0.92, 0.98]. The 5.3 claim states it honestly: about
   3% short, coverage about 0.94, no claim of exact calibration, and both sources named.
8. **Q3: family-wise false-red probability.**
   - Per study: riesz-point about 0.957 (the paired gate), riesz-direct 0.968, weak-overlap 0.999.
   - Across the three sized studies, about 0.93. With riesz-regimen at the 0.95 floor, about 0.88.
   - So the chance of at least one designed false red is about 12%. That is inside the guide's
     per-study rule, but the brief should state it.

## Major

**M1. Witness (1) does not detect the plan's own mutation (2b), so the statistic has no effective
guard. (Plan 5.1, "Calibration statistic"; review-4 design-test item 1.)**

- The plan says that flipping the control arm's sign in `phi_0` makes the empirical-vs-CV
  agreement check fail on every row. It fails on none (`check.py witness`, z of emp - CV):

  | row | z | CV ratio, mutated | CV ratio, true |
  | --- | --- | --- | --- |
  | point A-both ate | -1.68 | 1.079 | 1.004 |
  | point A-both rr | -1.15 | | |
  | point D-both ate | -1.60 | | |
  | point D-both rr | -1.18 | | |
  | DL-point | -1.49 | | |
  | DL-mar | -2.05 | | |
  | DL-na | -1.33 | | |
  | DL-mtp | -0.03 | | |

- So a sign error that biases the CV ratio up by 5-7.5% passes the witness. It would let a
  7%-short SE read about 1.0.
- The reason: a mismatched `L` no longer tracks the estimator, and the noise of the difference
  rises to about 0.03. At a 1,200-draw pilot the check sees only variance errors above about 14%
  (7% in SD). Dropping the residual term is gross (z about +22) and is caught.
- DL-mtp and RL have no control arm, so mutation (2b) is undefined there.
- The risk is in oracles that are not written yet: RL's enumeration and the drivers' per-draw `L`.

**Fix.** The statistic depends on one fact, `n Var(L_coded) = var_eff`. Check it directly. Per law,
over the pooled rows of all pilot draws (2.4-4.8 M rows), assert:

- `|Var-hat(phi_coded)/var_eff - 1| <= 0.005`. Its SE is 0.001, so this passes today.
- `|mean(phi_coded)|` within 4 SE of zero.

Re-run both on the full run's rows in `*_properties.py`. Then:

- Keep the agreement check as a secondary guard.
- Keep the drop-residual mutation. It reads 0.003-0.006 of `var_eff` (0.43 on DL-mtp).
- Replace "flip the control sign" with mutations that change the variance and that the pooled
  check catches: the flip reads 1.04-1.10 on the pooled check, which is 30 or more SEs; add a
  `var_eff` scaled by 0.96.
- State that a variance-preserving error, such as a sign flip of DL-mtp's shift term, is harmless
  to the statistic, and why.

**M2. The calibration statistic departs from the shared rule after the pilots, and the plan
neither records a decision nor states what the change loosens.**

- guide/studies.md "Sizing" and method-benchmarking S5 define the leg on the empirical ratio. "Red
  cells / Never game" bars any change that makes a test easier to pass.
- The CV leg is sharper at the band edges. It is also easier to pass inside the band (`check.py
  power`). For a true ratio of 0.95:

  | instrument | riesz-direct, R = 4,000 | riesz-point, R = 12,000 |
  | --- | --- | --- |
  | CV leg | 0.90 | 1.0 |
  | empirical leg | 0.24 | 0.75 |

  At a true ratio of 0.94: 0.26 against 0.05 (direct), and 1.0 against 0.17 (point).
- The plan says "a sharper instrument, not a looser one". Only half of that is true.
- The change is legitimate: same target, less noise, declared before the run. But it is a gate
  change made after a failed sizing.

**Fix.**
- Record it in guide/decisions.md for owner sign-off, and add the CV variant to guide/studies.md
  "Sizing", with M1's check as its condition.
- State both sides of the change in 5.1.
- Apply the change to every R1 calibration row. C-invalid must read the same CV leg, so that the
  control binds the clause.

**M3. The riesz-point R = 12,000 may not survive its own pilot extension, and the plan has no path
for that case.**

- The paired gate's probability is dominated by the pilot's uncertainty. It rises slowly with R:
  0.958 at 12,000, 0.963 at 14,000, 0.967 at 16,000, 0.984 at 40,000.
- Simulating the 1,200-draw extension (`extension.py`), the 2,400-draw pilot leaves the
  (`ey1`, n = 1,000) cell below 0.95 with probability 0.19 at R = 12,000 and 0.22 at the
  budget ceiling of about 15,000 draws (79 CPU-h / 19 s).
- The text says R "may fall, never rise past the budget", which promises an outcome the plan cannot
  guarantee.

**Fix.** Pre-declare what happens if the extended pilot sizes no R within the budget plus the
contingency: diagnose the n = 1,000 `ey1` remainder (rate or defect) before the declaration. The
cell is not dropped and `tau` is not moved.

## Minor

- **m1.** The 15 A-Qwrong coverage-floor cells of riesz-point have no pilot. The pilot fits A-both,
  D-both, D-Qwrong and C-additive only, which breaks rev 7's new rule ("every coverage-floor cell
  reads a pilot of at least 1,200 draws"). The risk is low: at R = 12,000 the floor fails only
  below a true coverage of about 0.906. Either pilot them, or exempt them in the plan and give that
  reason.
- **m2.** The harness work is deferred ("raise if required"). Name the work in the plan:
  - `L` as an extra replicate column;
  - the module `PROPERTY_RULES` entry for the CV clause;
  - its lost-value candidate set, since the S5 enumeration covers only the empirical ratio. `L`
    of a lost draw is computable, so only its estimate needs fills;
  - the property differential's perturbations of the `L` column;
  - the clause binding, which a `std_error` scale decides.
- **m3.** The 5.3 claim calls `FLEX`'s noise one that "an analytic arm with the same fit shares".
  The spread is shared, but on NA the analytic SE tracks it and the direct SE does not: A-flex
  1.005 against D-flex 0.988. The shortfall is specific to the direct arm. Say so.
- **m4.** 5.1 says that the untargeted curve in place of the targeted one would move SE/eff. It
  would not measurably: the two differ at O(n^-1/2). Drop that item from the list.
- **m5.** The witness tolerance of 3.5 SD at a 1,200-draw pilot leaves about 7% undetected in SD.
  Once M1's check exists, state that the agreement check is only a coarse cross-check.

## Nits

- **n1.** "At R = 3,200 its 99% interval is about +-0.01". That holds for GLM rows. `FLEX` rows
  read about +-0.015.
- **n2.** The direct spread is "about 3% above efficient". It is 3.2-5.0%: 1.032 DL-point, 1.050
  DL-mar, 1.038 DL-na.
- **n3.** The direct CV ratio reported at n = 1,000 reads 0.917 on DL-point, below the band. Say
  how a below-band reporting cell is narrated: reported, not gated, part of the n trend.
- **n4.** The joint family probability for shared-draw rows is still to be simulated (5.1).
  `sizecv.py` multiplies, and its docstring's "bounded below by the product" assumes positive
  dependence. That is harmless at 0.999, but the design test must do the joint simulation as
  planned.

## Remediation (rev 8)

| finding | decision | where in the plan |
| --- | --- | --- |
| M1 | Adopted. The statistic's condition, `n Var(L_coded) = var_eff`, is now checked directly: per law and scale, over the pooled pilot rows, `abs(Var-hat(phi_coded)/var_eff - 1) <= 0.005` and `mean(phi_coded)` within 4 SEs of 0. This covers DL-mtp and RL, and each `*_properties.py` re-runs it on the full run. Mutations that must fail: drop the residual term, and `var_eff` times 0.96. The control-sign flip (1.04-1.10) is caught too. A variance-preserving error is stated to be harmless, with the reason. The agreement check stays as a coarse cross-check (about 7% in SD at a 1,200-draw pilot) | 5.1 "Its condition, checked directly" |
| M2 | Adopted. The leg is an R1-only variant awaiting the owner's decision; the shared rule is unchanged, and if the variant is declined R1 re-sizes on the empirical leg. The method is written up for reuse (coefficient-1 control variate, unbiased if and only if `n Var(L) = var_eff`). The table states both sides: at a true ratio of 0.95 the pass probability is 0.90 against 0.24 (direct, R = 4,000) and 1.0 against 0.75 (point, R = 12,000); at 0.94 it is 0.26 against 0.05 and 1.0 against 0.17. "Not a looser one" is withdrawn. C-invalid reads the same leg in `riesz-point` and `riesz-regimen`. The guide/decisions.md line and the TRACKER note are drafted for the coordinator | 5.1 "Calibration statistic", "What changes, both ways"; 5.2 C-invalid row; 5.4 |
| M3 | Adopted. Pre-declared: if the 2,400-draw extension sizes no R up to the ceiling of about 15,000 draws, the declaration waits for a diagnosis of the n = 1,000 `ey1` remainder (rate or defect), using fresh paired draws at n = 500, 1,000 and 2,000, the exact first-order remainder from the stored folds, and the `c1` selections. A defect is fixed first; a rate finding goes to the coordinator and the owner. The cell is not dropped, `tau` does not move, and R does not pass the ceiling without a budget decision | 5.2 "If the extension sizes no R within budget" |
| m1 | Adopted: A-Qwrong's 15 coverage-floor cells are fitted on the existing pilot draws (1,200 per rung, about 0.5 CPU-h) | 5.2 "A-Qwrong coverage-floor pilot"; 5.7 |
| m2 | Adopted. Harness items named: `L` as a replicate column, a module `PROPERTY_RULES` clause, its lost-value candidate set (`L` recomputed from the seed, so only the estimate is filled), property-differential perturbations of `L`, and the clause's binding by a `std_error` scale. The general change is a backlog item | 5.1 "Harness work" |
| m3 | Adopted: the shortfall is specific to the direct arm (A-flex 1.005, D-flex 0.988) | 5.3 "What the study will claim" |
| m4 | Adopted: the untargeted-curve item is dropped, with the reason | 5.1 "Pilot diagnosis" |
| m5 | Adopted: the agreement check is stated to be a coarse cross-check | 5.1 |
| n1 | Adopted: the interval is about +-0.01 with GLM rows and +-0.015 with `FLEX` | 5.1 "Method" |
| n2 | Adopted: the spread is 3.2-5.0% above efficient (1.032, 1.050, 1.038) | 5.1 "Pilot diagnosis" |
| n3 | Adopted: the n = 1,000 and 2,000 control-variate readings are reporting cells, narrated as the n trend even below the band. The `trend.py` table is in 5.1 | 5.3 calibration family; 5.1 |
| n4 | Adopted: the design test simulates shared-draw rows jointly. The `sizecv.py` docstring now says it multiplies | 5.1; `proto/rev7/sizecv.py` |

Also changed:
- The budget adds 0.5 CPU-h of pilot (A-Qwrong): 180 CPU-h estimated, 228 budgeted, 252 at most.
- The runner brief's designed false-red chance is stated: about 12% across the four studies (5.7).

No gate, law or R changed apart from what is listed above, so a further review is needed only for
the owner's decision on the control-variate leg.
