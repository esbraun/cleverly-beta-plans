# X94: why the joint fit's interval is wide (diagnosis, 2026-12-02)

Thread "Fix joint learner interval width". Scripts in `rows/X94/joint-interval/` (run against
cleverly-tmle `claude/project-thread-3i7y6h`; torch 2.15 CPU, 4 cores). Single-draw results are
pilot replicate 0 of S-c (n = 2,000, T = 5); the pooled numbers are the committed pilot (1,600
draws) and confirm (120 draws) parts.

## 1. The interval is wide because the estimate is biased, not because the variance is wrong

Pilot, 1,600 draws (bias = mean estimate minus truth):

| target | J bias / SD | J SE / SD | K bias / SD | K SE / SD |
| --- | --- | --- | --- | --- |
| ate_t3 | +0.43 | 1.12 | -0.03 | 1.00 |
| ate_t5 | +0.50 | 1.16 | -0.03 | 1.00 |
| risk_always_t3 | +0.32 | 1.08 | 0.00 | 1.01 |
| risk_always_t5 | +0.36 | 1.12 | -0.01 | 0.99 |
| risk_never_t3 | -0.29 | 1.10 | +0.03 | 1.00 |
| risk_never_t5 | -0.33 | 1.10 | +0.03 | 0.97 |

Bias standard errors are about 0.025 SD, so every J bias is far from zero. With an SE equal to the
SD, a 0.4 to 0.5 SD bias gives coverage of about 0.92 to 0.93. The inflated SE is what holds J's
coverage at 0.954 to 0.964. A variance-only correction (a projection term, a cap) would make the
interval narrower *and* invalid. `sc-diagnosis.md` read the bias as small; at these replication
counts it is not.

K uses the same fold networks with the true mechanism declared, so its remainder is zero, and it is
unbiased and calibrated. The difference between J and K is the second-order remainder, the sum over
nodes of the Q error times the cumulative mechanism error (plan 2.2), and it is first order at
n = 2,000.

Confirm run (120 draws): JG (the same network Q, with a near-correct polynomial logistic g) has
biases of -0.25, -0.32, -0.10, -0.09, +0.23, +0.33 SD on the same six targets. Its signs flip, but
its magnitude is similar. A better g alone does not remove the remainder, because Q is the poor
factor.

## 2. The network's Q heads are weak on this law

Replicate 0, horizon 5, RMSE against `law_q` by node 1..5 (Monte Carlo noise removed):

| fit | always | never |
| --- | --- | --- |
| ours, defaults (early stop at best epoch 17 to 37) | .153 .171 .146 .126 .083 | .140 .120 .100 .092 .060 |
| spread of the true Q (SD over rows) | .200 .195 .162 .136 .093 | .119 .117 .098 .099 .067 |
| near-correct ICE: quasibinomial on poly2(W, L_t), in sample | .055 .062 .062 .051 .058 | .074 .070 .063 .052 .061 |
| main-terms ICE (K0's learner), in sample | .224 .196 .166 .137 .093 | .125 .100 .083 .078 .056 |
| **canonical dltmle** (authors' code, Table 4 complex-τ=10 settings, 100 fixed epochs, in sample) | .147 .171 .197 .213 .220 | .169 .179 .181 .190 .177 |

The never-treat Q is biased low at early nodes in every fit (ours -0.11 at node 1, dltmle -0.10):
the network extrapolates into the high-f(W) region where few units follow never-treat, because
f(W) drives both treatment and outcome.

## 3. No training setting closes the gap (replicate 0, pooled q_error ate_t5)

| variant | q_error ate_t5 | g_error |
| --- | --- | --- |
| defaults | 0.133 | 0.072 |
| patience 300 (same best epoch restored) | 0.133 | 0.072 |
| no early stopping, 100 fixed epochs, no hold-out | 0.157 | 0.182 (overfits) |
| alpha = beta = 0 (Q only) | 0.137 | heads untrained |
| alpha = beta = 0.1 (paper range) | 0.138 | 0.113 |
| 4 layers, 8 heads, lr 5e-4 | 0.130 | 0.096 |
| lr 3e-4 | 0.130 | 0.076 |
| weight decay 1e-2, d_ff 128 | 0.125 | 0.087 |
| full-path targets (TD(λ=1), switch to V̂ at deviation or censoring) | 0.117 | 0.071 |
| full-path targets + regimen inverse-weighted Q loss | 0.121 | 0.076 |
| one-step TD + regimen inverse-weighted Q loss | 0.132 | 0.075 |

Full-path targets are the only change that helps (about 12%); they are unbiased because each
unit switches to the model's value at the node where it leaves the regimen, and by sequential
randomization the conditional mean of the target given the history is unchanged. The canonical
implementation is worse than ours here, so matching it does not fix the interval.

## 4. Reading

- The deviations from the paper and dltmle (plans #1228, `sources-dltmle.md`) do not explain the
  wide interval: the canonical code reproduces the weak Q on this law, and nothing in it corrects
  the variance.
- The fix has to reduce the remainder, which means a better Q (the factor the network gets
  wrong). The variance formula is right (K is calibrated).
- Candidate fix: a cross-validated (Super Learner) choice of each node's initial sequential mean,
  with the network's regimen-pass head as one candidate beside the shipped learners, so the
  remainder rides on the best candidate (oracle inequality), followed by the shipped targeting.
  This departs from the source's "network Q, no re-regression" (Lemma 4.4), so it needs Eric's
  call (Eric 12-02: default to the canonical implementation unless findings say otherwise).
