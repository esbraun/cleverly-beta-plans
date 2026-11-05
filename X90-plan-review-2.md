# X90 plan review 2 (plan rev 2, plans `266e57b`; code at `b7e799cb`)

**Verdict: amend then implement.** Rev 2 resolves both blockers and five of the six majors, and
M4 waits correctly. The remaining amendments touch section 5 and some wording only, so stages T1
and T2 (engine, exact tests, public workflow) can start now. Fix the section 5 items before the T3
design test.

Counts: **0 blockers, 2 majors, 7 minors, 4 nits.**

Same rules and severity scale as `X90-plan-review.md`. Scratch checks are in
`/tmp/claude-0/x90-review/`. Each was run as
`/home/user/cleverly-tmle/.venv/bin/python -I <script> > <log> 2>&1`, exit 0.

## 1. Are the rev 1 findings resolved?

| finding | rev 2 | verdict |
| --- | --- | --- |
| B1 projection equals Psi on App B laws | product form (2.3), law E1, K2 and K4 moved to E1, A2c/A2d relabelled | **resolved**. E1's box reaches 3 SE (section 2 below). The 2.5 wording is stale (n1). K2's selected model differs from the one the power was computed for (X2) |
| B2 Psi_2 gate blind | law H2, K5, A3 row fixed | **resolved** for H2 and K5a. K5b cannot fail (X1) |
| M1 dictionary rank | splines without a main term, indicators for few-valued covariates, pivoted QR, psi without the duplicate constant, full-rank test | resolved. The QR also catches coincident quantile knots on concentrated covariates, which the 9-distinct-values rule alone would not |
| M2 V = 2, cap, refused replicates | n_folds >= 3, V = 5, refused replicate counts as failed, pilot refusal rate with a 1% trigger | resolved. At n = 2,000 and V = 5, \|V_v\| = 400 and the cap is 40 columns |
| M3 family wiring | explicit branches, six operations, contract test, entry-point test with a "point" mutation | resolved in substance. The branch list is incomplete (n4); the entry-point test is the safety net |
| M4 publication status, Karim (2026) | third read requested; citation and the F1 reading follow it; T1 and T2 do not wait | handled correctly, with two gaps (n5) |
| M5 truth cost, fold transformers | quadrature truths on stored transformers; truth seconds in the budget; local queue if over 24 h | resolved. The quadrature rule should break at each fold's knots (n3) |
| M6 binomial cell | B1y | resolved in name only. The law is not stated (n6) |
| m1 joint perturbations | section 4 | resolved. Section 2.8's last sentence is stale (n2) |
| m2 MAR wording | 2.8 | resolved |
| m3 allowlist | 3.3 and a fields test | resolved |
| m4 catalog | 3.3 | resolved |
| m5 status registry and doc pages | 6 | resolved |
| m6 K3 power | 5 | resolved, but the fallback is underspecified (n7) |
| m7 efficiency contrast declared | 5 | resolved |
| m8 lasso scaling | 3.3 | resolved. Lambda-grid parity is a nit (t2) |
| m9, m10, m11 | 3.3, 3.6 | resolved |
| N1, N3, N4 | 2.4, 2.5, 5 | resolved |
| N2 | 2.5 | half resolved. 2.8 still calls the IPCW term "the linear-remainder pattern" (t1) |

## 2. Probes of the new study design

### E1: can the box reach |Psi_w - Psi| >= 3 SE with inf pi >= 0.02 at n_total <= 16,000? Yes, at about 2,000

`e1_probe.py` searched a grid inside the plan's box: a_S in {1.5, 2, 3, 4, 6}; c_S in
{-0.6, -0.3, 0, 0.3, 0.6}; a_A in {-6, -3, 0, 3, 6}; b in {-2, 0, 2} x {-2, 2} x {-2, 2}; and
inf pi >= 0.02, which left 960 points. It used the main-terms dictionary phi = [1, W1, W2, W3]
and psi = [1, A, W, A W], with population projections and D_w at P0 (true nuisances, population
betas). The required size is n_req = 9 var(D_w) / bias^2.
`e1_probe.log` (panel 10^5) shows the top candidates:

```text
aS=3 cS=+0.0 aA=-6 b=(-2,-2,+2) inf_pi=0.047 p=0.50 bias=+0.3218 sd(D_w)=4.82 sd(Lemma1)=4.13 n_req(3SE)=2021
aS=2 cS=+0.6 aA=+6 b=(-2,+2,+2) inf_pi=0.039 p=0.28 bias=-0.3081 sd(D_w)=6.51 sd(Lemma1)=5.31 n_req(3SE)=4025
aS=4 cS=-0.3 aA=-6 b=(-2,-2,+2) inf_pi=0.057 p=0.64 bias=+0.2641 sd(D_w)=3.69 sd(Lemma1)=3.44 n_req(3SE)=1761
```

`e1_check.log` repeats these on a 3x10^5 panel:

```text
(3, 0.0, -6, -2, -2, 2)  bias 0.3217  sd 4.8541  mean_D -0.0045  n_req 2049
(4, -0.3, -6, -2, -2, 2) bias 0.2639  sd 3.7000  mean_D -0.0002  n_req 1769
(2, 0.6, 6, -2, 2, 2)    bias -0.3077 sd 6.3748  mean_D  0.0037  n_req 3863
```

mean(D_w) is zero within Monte Carlo error (4.85 / sqrt(3x10^5) = 0.009), which sanity-checks
the D_w construction. So criterion (ii) is met at n_total of about 1,800 to 2,100, well inside
16,000. The K4 ladder at {500, 1,000, 2,000} runs from about 1.5 to 3 SE. The plan's "return to
review" branch will not trigger.

On E1, sd(D_w) under the main-terms model exceeds the Lemma 1 SD (4.85 against 4.18), so this law
shows no efficiency gain. Nothing gates efficiency on E1, but the evidence page must not claim one
there (t4).

### H2: the separation is easy; K5b is dead

`h2_probe.log` (panel 4x10^5, main-terms projection):

```text
gamma=0.25: |Psi-Psi_2|=0.1163 sd(D_2)=3.041 n_total for 3 SE=6156; K5b SE ratio sd(D_2 without pi/p)/sd(D_2)=1.0014
gamma=0.5:  |Psi-Psi_2|=0.2326 sd(D_2)=3.098 n_total for 3 SE=1597; K5b SE ratio ... =1.0002
gamma=1.0:  |Psi-Psi_2|=0.4652 sd(D_2)=3.317 n_total for 3 SE=458;  K5b SE ratio ... =0.9981
```

- gamma = 0.5 separates the two truths by 3.4 SE at n_total = 2,000. H2's projection bias is
  -0.0066, below 0.1 SE.
- K5a (S/p replaced by 1) estimates Psi, so it misses Psi_2 by more than 3 SE and has ample
  power.
- K5b cannot fail; see X1.

## 3. Findings

### X1 (major). K5b cannot reach power 0.90 on H2

**Evidence.**

- Dropping pi(W)/p from D_2 changes the SE by 0.02% to 0.2% (`h2_probe.log`: ratios 1.0014,
  1.0002, 0.9981). No SE-ratio rule can see that.
- Dropping it from the Pi covariate C leaves P_n (pi/p - 1) C (S - Pi_n) as the only change. With
  the near-correct spline-GLM Pi of section 5, that has mean of order (Pi_n - Pi0), so there is no
  bias either.
- On H2 the Pi-component C (S - Pi) is a small share of D_2. The bias tau_S = -(0.3 + 0.8 W1 (1 - A))
  is modest against the S/p (Y - Q) noise.
- The plan requires power of at least 0.90 for each control before declaration and gives K5b no
  fallback, so the design test would stall.

**Remediation.**

- The pi(W)/p factor already has a witness: the section 4 Gateaux test drops each component on F.
  Name that test as K5b's evidence.
- Either drop K5b from the study, or move it to a fallback law like K3's: a misspecified Pi learner
  with correct g and Qt, and a large tau_S so that C is large. There the factor moves the bias.
  Compute its power exactly before declaration.

### X2 (major). K2's power is computed for a model that the K2 fit does not run

**Evidence.**

- Criterion (ii) (section 5, E1) is computed for "the main-terms dictionary of K2", that is, the
  full main-terms projection, which is what `e1_probe.py` computes.
- K2 runs the A-TMLE with that dictionary through the lasso, so each replicate's working model is
  a selected subset. Its projection, and so its bias against Psi, differs from the full projection
  and varies by replicate.
- The power that justifies K2 therefore refers to a different estimand from the one run. Also,
  (ii) asks for "the A-TMLE's own SE from the pilot" while the same sentence says "from exact-law
  computations only (never from estimator runs)".

**Remediation.**

- Fit K2's main-terms working model unpenalized, with no lasso step (a declared option of the
  study driver, not of the public method). Then the exact-law bias and sd(D_w) at P0 are exactly
  the K2 targets.
- Or compute (ii) for every subset the lasso could keep at the pilot's selection frequencies, and
  require 3 SE for the worst one with frequency of at least 5%.
- Use sd(D_w) at P0 (as in `e1_probe.py`) for the declaration, and use the pilot only to confirm
  it. Fix the contradictory sentence.

### Minor

- **n1. Section 2.5 contradicts 2.3.** Section 2.5 says the projection "equals Psi only when
  tau_A and tau_S lie in that span (SR(7))". By the product form adopted in 2.3 that is false: it
  also holds when the representer lies in the span. Write "for example when".
- **n2. Section 2.8, last sentence, is stale.** "A remainder-slope test with g^Delta perturbed
  (slope 2 for the augmented form ...)" is the rev 1 single-nuisance test that m1 removed.
  Point it at section 4's joint (g^Delta, Q) perturbation.
- **n3. Quadrature rule for the projection truth.** The integrands contain each fold's cubic
  splines, which are piecewise polynomials with data-learned knots. A fixed Gauss-Legendre grid is
  not exact across a knot, and a doubling check on one transformer does not bound the others. Add
  each stored fold's knots, along with the indicator thresholds 0.3 and 0 (sign(W2)) on E1, as
  node breaks. The spline factors are then integrated exactly, and only the smooth expit
  mechanisms carry rule error.
- **n4. Family branches.** The list in 3.5 omits other equality branches whose fall-through is
  point code:
  - `assessment.py:725`, `:2781`, `:2871`, `:2969`, `:3093` and `:5125`;
  - `sensitivity/_simulated_confounding_request.py:218`, `:486` and `:493`;
  - `sensitivity/simulated_confounding.py:1746`;
  - `validation/refute.py:1098`;
  - `validation/_structural_refute.py:81`.

  Either list them, or have the entry-point test enumerate the public sensitivity and validation
  callables from the package namespace rather than from a hand list, so a missed branch fails.
- **n5. Handling of the M4 wait.** The ordering is right: T1 and T2 proceed, and the third read
  lands before T4 and before the F1 reading is declared. Two gaps remain:
  - Section 0 still labels the source "(preprint, no journal)". Mark it "publication status
    pending (M4)" until the read lands.
  - Section 6's "otherwise arXiv:2405.07186v2 and a fix to `docs/references.md`" conflates "no
    JCI version exists" with "a JCI version exists but was not read". In the second case, keep the
    published entry, cite the arXiv locators, and record that the published text was not read. Do
    not delete a true citation.

  Also, if the published App C differs from SR(1), T1's CV engine changes. Say that the T1 and T2
  start accepts this risk.
- **n6. B1y has no law.** State it: the trial logit, the external bias on the risk scale, and the
  S mechanism. Show by computation that Q(0, W, a) = Q(1, W, a) + B stays in [0, 1] on the
  support, and report the cell's projection bias as E1 does.
- **n7. K3 fallback.** Pi targeting removes the first-order term only when g is consistent, since
  the remainder is (Pi - Pi0)(g - g0)/g, and beta_S is orthogonal in (Pi, Qt) only when Qt is
  consistent. So the fallback law must keep the g and Qt learners correct and misspecify Pi only.
  It also needs a positive-control cell, the targeted A-TMLE on the same law, which must pass.
  Its power comes from the exact limit bias E[C (Pi0 - Pi_lim)].

### Nits

- **t1.** Section 2.8 still calls the IPCW term "the linear-remainder pattern". It is plain
  non-orthogonality of IPCW in g^Delta (rev 1 N2, second half).
- **t2.** For lambda-grid parity with cv.glmnet, also copy its weight normalization (weights
  rescaled to sum to n) and its lambda_max formula. Otherwise equal lambda indices select
  different models.
- **t3.** In 3.5, "corrections available (the Pi epsilon and the passes)" reuses an operation whose
  interpretation is "the correction identities solved by guarded doubly-robust targeting". Give
  the row its own interpretation text. Also, `replayability` says the fit reruns while `refute` is
  unavailable, so give the refusal reason for refute explicitly.
- **t4.** On E1, sd(D_w) = 4.85 exceeds the regular TMLE's 4.18 (`e1_check.log`). The evidence
  page should say that E1 tests the status label, not efficiency.

## 4. Anything new in rev 2 that is wrong

There are no other errors. The 3.3 allowlist, the n_folds >= 3 refusal text, the controls-only
warning floor, the per-fold p_v and pi, the budget rule (local queue above 24 cloud hours, no
shrinking cells) and the declared refused-replicate reading are each sound.

## Scratch files cited

`/tmp/claude-0/x90-review/e1_probe.py` and `e1_probe.log`, `e1_check.py` and `e1_check.log`,
`h2_probe.py` and `h2_probe.log`. Files from review 1 are unchanged.
