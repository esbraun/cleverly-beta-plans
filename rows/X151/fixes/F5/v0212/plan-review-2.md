# Review 2 of the X151-F5 0.2.12 plan (confirming review of rev 2)

Reviewer: Opus confirming review, 2026-12-20. Subject: `plan.md` rev 2 at plans `088239ab22a`
(branch `claude/x151-f5-v0212-plan`), against `plan-review-1.md` and its remediation table.
Library: `claude/x151-f18-calibrated-g` at `8e45c131`. Everything here ran in under five minutes:
closed-form trace expectations, a 20,000-replicate Monte Carlo on toy designs, and reads of
`red_cells.CLAIMS["X151-F5"]` and of the committed few-cluster `properties.csv` files. The scripts
are quoted at the end.

**Verdict: needs a rev 3.** There are no blockers. Three majors are open: one in the C2 theory and
two in the run's scope and in the owner cards. All three must be settled before the O-1 go, because
they change the 5a library work, the step 5 cost and what Eric is asked to decide. The rev 3 edits
are local. Sections 4.3, 5.3, 5.5, 5.8 and 9 change; the rule, the sizing and the held protocol
stand.

Counts: **0 blockers, 3 majors, 9 should-fix, 4 minors.**

## 1. Review-1 findings

| finding | status | note |
| --- | --- | --- |
| C-1 | resolved | 4.4, 5.6 step 2, card O-3 |
| C-2 | resolved | I11 row and 8 item 1 carry the severity, the ordering and the m ≈ 1.2 witness |
| C-3 | resolved | I12 row and 8 item 3 |
| B-1 | **resolved as a rule**; see N-3 for what it leaves to the owner | see below |
| B-2 | **partly open** (N-2) | the families are now enumerated; C-c covers one law where the keys span about ten, and the candidate keys need the jackknife |
| M-1 | resolved | see below; S-new-1 asks for the count unit |
| M-2 | **resolved: the author's form is right**, verified numerically. A separate open item, N-1, is the clustered count and the first-order error | see below |
| M-3 | resolved | see below |
| M-4 | resolved | K2 dropped as a candidate and measured only for O-2. C-e witness added. m-new-4 covers that witness's n |
| M-5 | resolved | V5 gone; per-reading plug-in, at-target sizing and a simulated family figure (m-new-2) |
| M-6 | resolved, two gaps | regime contrasts under C3 (S-new-5); longitudinal "exempt" (section 4 below) |
| S-1, S-2, S-3 | resolved | 10 xfails and both pins listed; the two live witnesses moved to 5e |
| S-4 | resolved | s_a defined on the residual part with delta-method γ_a, computed in the library |
| S-5, S-6, S-7, S-8 | resolved | I8 routed with its share; n ≥ 200; held responses declared |
| S-9 | resolved in disclosure, one gap | S-new-6 |
| m-1 to m-6 | resolved | |

### M-2: the weighted factor, checked against delete-one refits

The author rejected review 1's form (1 + 2A) + b·(2A − B) and wrote m = 1 + 2A + b·B. **The
author is right.** For a one-parameter weighted fluctuation (covariate h, weights w,
ε̂ = Σwhe/Σwh²), I computed the exact homoskedastic expectations by traces, with no Monte Carlo
error. The delete-one refit jackknife is computed directly from the refits, not from the HC3
formula.

| design (n = 400, `m2b.py`) | A | B | E[JK]/E[HC0] | E[HC3]/E[HC0] | 1 + 2A | 1 + 2(2A − B) (bias count in HC3 form) | 1 + 2/vs (today, w ignored) | truth/E[HC0] | 1/(1 − 2A + B) | 1 + 2A − B (author, b = −1) | 1 + B (review 1, b = −1) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| w independent of h | 0.0282 | 0.0175 | 1.0560 | 1.0587 | **1.0564** | 1.0778 | 1.0156 | 1.0405 | 1.0405 | **1.0389** | 1.0175 |
| w rising with h | 0.0206 | 0.0138 | 1.0398 | 1.0424 | **1.0412** | 1.0547 | 1.0151 | 1.0281 | 1.0281 | **1.0274** | 1.0138 |
| w falling with h | 0.0069 | 0.0076 | 1.0115 | 1.0141 | **1.0139** | 1.0126 | 1.0162 | 1.0064 | 1.0064 | **1.0063** | 1.0076 |

- The jackknife over HC0 is 1 + 2A to first order. Review 1's bias count in the HC3 form
  overshoots it, and today's unweighted factor misses it.
- The bias formula −(2A − B) is exact in expectation: truth/E[HC0] equals 1/(1 − 2A + B) to four
  places.
- At b = −1 the author's 1 + 2A − B is within 0.002 of the truth, and review 1's 1 + B is off by
  0.023. b = −1 is the unbiased level, and b counts margin in units of B (the first-order HC3 − HC2
  gap).

M-2 is closed. Two consequences remain, and they belong to N-1 and S-new-2: the first-order form
breaks down at heavy weights, and the clustered term's count is not derived.

### M-3: K1

Resolved. K1 = κ(1/c_fac − 1/(df_ref + 1))₊ with df_ref = min(F1 df, c_lab − 1) is the derived
term. As a numerator term over c_fac it is κ(1 − c_fac/(df_ref + 1))₊ (4.2 table). It reduces to T
wherever df_ref = c_lab − 1, and every input is on the S records. D6's A1 failure is cited. I
re-read the bracket claim in `out/sel2_160.txt`: at κ = 2.42, `rt` and `k1hi` pass every bar for
every b. At κ = 1.21 they differ only at b = −1, where `rt` fails the contrast stratum (0.9499, 99%
lower 0.934) and `k1hi` passes. That matches 4.2.

The continuity argument in 4.2 (m·q² ≈ 1 + (2 + b + κ)/c_fac whatever df_ref is) holds only while
the K1 bracket is positive on both sides of 40. Where df_ref + 1 < c_fac, K1 is zero and the width
carries κ/(df_ref + 1), not κ/c_fac. C-e measures this; the text should say so (m-new-1).

### M-1: over-width as a preference

Resolved. Over-width falls with width, so a bar on it could only exclude wide candidates. The
lexicographic preference (i), "clears the most owned clauses", followed by (ii), narrowest, does
what M-1 asked: it reads each red's own clause at its owning study's R and forecasts it. Case O-2
covers what is left. The count unit of (i) is undefined (S-new-1).

### B-1: per-reading forecast ≥ 0.90 and the N sizing

Resolved as a rule. 5.6 step 1(b) reads every gated reading's dev plug-in at a sized N. 6.2 sizes
each cell to the largest of the declared R, the at-target N (guide rule) and the plug-in N, capped
at N_max. 5.7 sends a held shortfall to a fresh extended pilot and, if confirmed, to O-4. That is
`guide/studies.md:248-258`.

I checked it against the probe outputs:

- On dev, every candidate's gated readings reach 0.90 within the declared R at F_is = 160
  (`out/sel2_160.txt`, and "cells that move: {}" in `out/joint2_target.txt`). scale_IS is unread.
  So B-1 binds only on scale_IS, as the remediation table says.
- **Feasible N for every gated reading?** On dev, yes; scale_IS is unread at F_is ≥ 40 and goes to
  O-3. On held, no for one reading under the likely winner. scale_rigidQ EY1 reads 0.947 at
  b = −1 K1 and needs about 12,000 > N_max = 6,000. That reading goes to O-4, which the plan
  covers. IS_S0.03_3 ATT (held coverage 0.930-0.931) is feasible: the probe reads 0.905 (F_is = 160)
  and 0.827 (F_is = 20) at N = 8,800, and a normal approximation gives about 0.96 at 12,000. A3_ATT and
  `ladder_n4000` have no dev data yet, so their N is unknown until block W. The plan says so
  implicitly; it should say so explicitly (m-new-3).
- B-1 is satisfied by sizing, and the rule's ordering puts cost last: (iii) comes after (ii)
  narrowest. A narrower candidate that needs N up to 12,000 on several cells therefore wins by
  rule, and nothing in 7 bounds the registered run that results (S-new-3).

What B-1 does not do is protect the claim from the narrowness objective. That is a goal-level
trade, not a sizing one (N-3).

## 2. New findings

### Majors

#### N-1. C2's clustered count c_B = 1/B is not derived, and C2 removes the conservatism that today stands in for the weighted df

4.2 prices the clustered term as the t penalty of a variance with Satterthwaite df near c_fac. 4.3
then carries that term to weighted fits with c_B = 1/B, "which equals c_fac at w ≡ 1". The
Satterthwaite df of the weighted plug-in Σw²h²ê² is (Σw²h²)²/Σw⁴h⁴, the Kish count of w·h. That is
also today's c_fac, the "conservative bound" vs(h = w/g). Every count agrees at w ≡ 1, and they
part as soon as w varies (`m2c.py`, n = 400):

| design | 1/B (plan's c_B) | 1/A | Satterthwaite T²/Σw⁴h⁴ (= today's vs on w·h) | vs on h alone |
| --- | --- | --- | --- | --- |
| w independent of h | 57.0 | 35.4 | **4.7** | 128.0 |
| w rising with h | 72.3 | 48.5 | **25.9** | 132.6 |
| w falling with h | 132.4 | 144.2 | **41.8** | 123.7 |

Two consequences:

1. The clustered term on a weighted clustered fit should divide by the Satterthwaite count, not by
   1/B. The same applies to K1's c_fac, because K1 subtracts the reference's t from a t term whose
   df is that count.
2. **On unclustered weighted fits, C2 narrows the interval while the df stays t(c_lab − 1).**
   Today, 1 + 2/vs(w·h) is wide. In the first row it is 1.43 against C2's 1.056, and that excess
   covers, without being designed to, the small df of a heavily weighted variance (4.7 against
   c_lab − 1 = 399). C2 is "not a selection factor: theory fixes them" (4.6), so it is imposed on
   every candidate. If heavy-weight cells under-cover after C2, no candidate is eligible. That is
   found only after about 70 core-hours (5.6 step 5).

The first-order form also fails at heavy weights. On the toy designs of `m2.py` (n = 40-120, log-sd
of w 1-2, A = 0.13-0.41), the exact unbiased factor 1/(1 − 2A + B) matched the Monte Carlo truth
within 1-2%. 1 + 2A − B was 1.53 against a truth of 2.15 at A = 0.36, and 1.47 against 1.91 at
A = 0.41. I6 and I7 are heavy-weight reds, and their A is not on record.

**Fix.**
- (a) Use the Satterthwaite count (Σw²h²)²/Σw⁴h⁴ (cluster sums on a clustered fit) for the
  clustered term and for K1's c_fac.
- (b) Take the df from the same count, t(min(df_ref, satt − 1)) on weighted fits, or state why it
  is not needed. Either way, add a heavy-weight, low-Satterthwaite cell to block W or H with a
  coverage reading, and witness it in 5a.
- (c) Write the unbiased level in its exact form, m = (1 + (1 + b)·B)/(1 − 2A + B) or similar,
  so it is exact at b = −1 and reduces to today's factor to first order at w ≡ 1. Otherwise bound
  A over the cells where C2 applies and show the first-order error is small there. Either way,
  record A and B per arm (5.1 already adds them), so 5d can report the first-order error.

#### N-2. Block C (B-2) still misses most of the point-estimands keys and the candidate keys, and its cost is optimistic

Read from `red_cells.CLAIMS["X151-F5"]` and the committed `properties.csv` files:

- **C-c fits "its point-estimands law", one law.** The 62 keys are `point-floors.csv` floors per
  (family, kind). Each floor is derived over the study's laws. Its kinds read `arm_mean` (laws
  `equal10_arms`, `unequal_arms`); ate, rr, or, paf and par (`equal10`, `unequal_informative`,
  the `*_share` laws and `equal10_crd`); `arms3_*` (`equal10_share3`, `unequal_share3`); and
  `stratum_*` (`equal10_strata`, `unequal_strata`). See
  `tests/studies/few_cluster_point_estimands.py:84-105`. One law can neither re-derive the floor
  table (I3) nor forecast its keys.
- **36 floor-stacked keys are candidate keys:** 20 `cluster_jackknife` and 16
  `reference_for_cluster_jackknife`, plus 4 pooled. They read the candidate's coverage gain over the
  reference (`few_cluster_floor.candidate_rule`, clause S7). 5.8 says "the cluster jackknife is not
  fitted here", so block C cannot forecast those keys. The claim in 5.3 that "every family that
  carries a ledger key is fitted" is true of the families, not of the candidates in them.
- **The J grid omits 5, 7 and 9.** Those values carry 109 of the 313 arm-means keys (52 at J = 9
  alone), 18 floor-stacked keys and 14 of the 46 floor-tmle keys.
- **Cost.** About 1.5 s per (law, J) draw is built from main-fit times (0.017-0.027 s a family,
  0.74-0.87 s for `drtmle_known`). Each draw also replays five variants across 15 families on C-a.
  At 0.025 s a replay, that alone adds about 1.9 s. C-a and C-b then cost about 29 core-hours, not
  17. C-c at the laws above is about ten laws × 6 J × 1,200 draws: 20-30 core-hours, not 3. Block C
  would then be 50-60 against its cap of 32, and step 5 would be 95-105 against 86.

**Fix.**
- List C-c's laws by kind and add J = 9 to C-a and C-b, or state how a key at an unfitted J is
  forecast: from its J-band, and named as such in `select.json`.
- Either fit the cluster jackknife on the floor-stacked cells that carry candidate keys, or move
  those 40 keys to Regen with that reason.
- Re-cost C with the replays. Declare the descoping order now (for example: C-c laws by key count,
  then J = 30 and 39, then `*_fixed_bounds`), so a smoke over cap shrinks C by rule instead of
  stopping for a decision.
- Update O-1's figures.

#### N-3. The narrowness objective trades claim scope for about 1% of width: a goal-level choice with no card

The rule takes the narrowest eligible candidate. On dev that is b = −1 with K1 at 2.42. Its mean
SE/SD is 1.0044, against 1.0135 for b = 0 K1 and 1.0192 for today's (`out/sel2_160.txt`). The
plan's own held read (6.4, `out/joint2_target.txt`) shows the cost of that choice:

| | b = 0, K0 2.42 (today) | b = −1, K1 2.42 (dev winner) |
| --- | --- | --- |
| scale_rigidQ EY1 held plug-in | 0.735 | 0.348 |
| N for 0.90 if the held level is confirmed | about 5,600 (≤ N_max) | about 12,000 (> N_max) |
| family simulation | 0.251 | 0.125 |

The procedure is legitimate: the held block must not reselect. But the predictable path is that
the extended pilot confirms, O-4 goes to "report", and F18's approved rigid-Q claim narrows, all to
buy 0.9% of mean width. Whether the selection objective is "narrowest valid interval" or "narrowest
interval whose registered claim survives" is Eric's call. The selection objective of D-F18-2 does
not settle it either: D-F18-2 read with SE but did not meet a held departure of this size.

**Fix.** Add card O-5, posed before any draw:

| option | consequence |
| --- | --- |
| Narrowest eligible | as written; scale_rigidQ may move to reported via O-4 |
| Narrowest within δ | take the narrowest among candidates within δ of the narrowest mean SE/SD (for example, δ = 0.01, about the dev SE of that mean). Break ties by the smallest added registered draws; this is still a dev-only rule |
| Fix b at 0 (the jackknife level) | select only shape and κ; b = −1 stays a reported alternative |

### Should-fix

- **S-new-1. Unit of preference (i).** "Clears the most owned clauses" counts what: ledger keys,
  readings or reds? Counted by keys, C-b's 313 control keys outweigh every H red. Name the unit.
  I suggest reds of section 2 (I1, I3, I5-I9), weighted equally.
- **S-new-2. The C2 witness in 5.2 is under-specified and, as worded, may be unsatisfiable.** It
  compares "its ratio to HC0" on one weighted law with 1 + 2A "to the first-order tolerance", on a
  law where 1 + 2/vs and 1 + 2(2A − B) fall outside that tolerance.
  - A single-draw ratio is noisy.
  - At heavy weights the second-order error is larger than the gap to be detected. At A = 0.36,
    E[JK]/E[HC0] = 2.25 against 1 + 2A = 1.71; the bias count in HC3 form, 2.06, is *closer*.
  - Fix: compare the exact expectations (traces, as `m2b.py`), E[JK]/E[HC0] against the library's
    b = 0 factor. Use a law in the moderate regime (A ≈ 0.02-0.03, A/B ≥ 1.4), such as the first
    row of the M-2 table, where they agree to 0.0005 and the two wrong forms miss by 0.02-0.04.
    Pair it with the library-level refit (the harness's actual fluctuation) on the same design at
    a tolerance set from that table.
- **S-new-3. Registered cost is unbounded under B-1(b).** Sizing up to N_max = 12,000 can make a
  narrow candidate eligible. Preference (iii), fewest added draws, only breaks ties after
  narrowness. Fix: cap the registered run's added core-hours in eligibility (for example, sized step
  7 ≤ 2 × the declared cost), or let N-3's card govern.
- **S-new-4. Which 5.5 bars read block C?** 5.6 (a) says "no validity bar of 5.5 fails on S′, W, C
  or H". The 5.5 bars are sparse-arm-support constructs (near-floor bands, the stratum, the ATT
  pool, coverage ≥ 0.94, SE/SD ≥ 0.97). The few-cluster rule gates a coverage floor of 0.90 on
  *shown* fits, plus the ratio ceiling. At J = 4 the committed positives read all-draw coverage
  0.84-0.88 against shown coverage 0.985-0.991. Fix: name the bars that apply to block C (shown
  coverage, and an SE/SD floor only where the reference is not a small-df t) and give the reason
  for any bar stricter than the owning study's own.
- **S-new-5. C3 for regime contrasts.** 2.1 corrects regimes "with contrasts by C3". C3's
  s_a = γ_a²R_a/Σγ²R assumes disjoint arms: residual parts with no cross-term. Two dynamic regimes
  share every row where d₁(W) = d₂(W), so their residual parts covary. Fix: add the cross-term
  (R_ab over shared rows) or label regime contrasts as for MSM. Then add a witness where two regimes
  share most rows.
- **S-new-6. Held reuse: two numbers were set after the held read.** N_max = 6,000 for the scale
  cells and O-4's "Gate at sized N up to 6,000" sit between held scale_rigidQ's 5,600 (b = 0) and
  its 12,000 (b = −1). 5.7 also says the held block "is read once", but it has been read twice
  (6.4). Fix: derive N_max from cost alone, or disclose that it was set with the held numbers in
  view; reword 5.7 to "read once more"; and for the scale cells, whose held numbers were all read
  under three candidates, let the extended pilot alone carry the filed forecast.
- **S-new-7. Longitudinal "exempt" conflicts with the composition rule.** Longitudinal treatments
  are discrete and have arm row counts at every time. "No arm-count derivation for a sequential
  fluctuation" is the MSM situation (unsupported composition), and MSM is labelled. A sparse arm in
  an LTMLE fit therefore ships a supported interval with no correction and no label. Either label it
  (CLAUDE.md "Scientific changes") or make the scope cut an owner card (section 4 below). Its
  reach across the longitudinal studies is large, which is why it is the owner's call.
- **S-new-8. Weighted HC2 naming.** 4.3 calls 1 + 2A − B "HC2". The weighted HC2 (dividing ê² by
  1 − ℓ) multiplies HC0 by 1 + A to first order, so it is unbiased only at w ≡ 1. Call it "the
  unbiased level" so 5a does not implement HC2 by name.
- **S-new-9. ATT/ATC pooled column under C2/C3.** 4.3 puts the control arm's weight g/(1 − g) in h.
  For the ATT the target is normalized by P(A = 1), whose estimation adds an IC term that is not a
  residual. State that s_a reads only the residual parts, as for the arm means, and extend the 5a
  ATT witness to a nonzero-weight design.

### Minors

- **m-new-1.** The 4.2 continuity argument holds only where the K1 bracket is positive on both
  sides of 40 clusters; say so, and let C-e's widths decide.
- **m-new-2.** The simulated family figure (6.3) includes the pilot's own uncertainty through
  Bayesian-bootstrap weights. At 600 draws that dominates, which is why it reads 0.251 against a
  product of 0.612. Label it a posterior-predictive figure, and keep the guide's plug-in and
  at-target numbers as the standard.
- **m-new-3.** A3_ATT and `ladder_n4000` have no dev data; state that their N is set in 5d from
  block W, and that B-1 for them is unread until then.
- **m-new-4.** The C-e sparse-arm witness needs n ≥ 200 supported fits out of 600 dev draws with
  c_lab "near F". Choose the law so that at least half the fits are supported at J = 6, or raise
  its draws.

## 3. Cost, block C feasibility, held disclosure, feasible N

- **Arithmetic.** The 5.8 lines sum to 70.7 core-hours, and the caps to 86.2. O-1's "skip S′"
  option, about 49, is 70 − 22. Both are consistent.
- **Block C** is under-costed and under-scoped (N-2). Re-costed, step 5 is likely 95-105 core-hours.
  The O-1 card should carry the new figure, or the descoping order that holds it at 86.
- **Held disclosure** (6.4) is honest about the two reads and that no grid, bar or rule used them.
  N_max and O-4's threshold are the exception (S-new-6).
- **Feasible N.** Covered under B-1 above: feasible for every read gated reading on dev; infeasible
  on held for scale_rigidQ at b = −1 (O-4); unknown for the two W cells; scale_IS unread above
  F_is = 20 (O-3).

## 4. Section 9: are O-1 to O-4 the only owner choices?

They are owner choices, and their recommendations are sound. Two more are goal-level:

1. **O-5, the selection objective** (N-3): narrowest eligible, against narrowest within δ, against
   fixing b. This decides whether F18's rigid-Q claim is put at risk for width.
2. **O-6, longitudinal and non-discrete sparse arms in 0.2.12** (S-new-7): label below F now,
   changing verdicts in the longitudinal studies at step 7, against documenting an exempt scope.
   The non-discrete exemption is a fair one (there is no arm to count). The longitudinal one is a
   claim-scope cut that CLAUDE.md does not allow the plan to make by itself.

Nothing else in the body is an owner choice. The C2/C3/K1 forms are theory (N-1 corrects one). The
lower-end reading of 6.1 is what the code runs (V4). The I8 route and the I10 labels follow the
CLAUDE.md rule. The O-1 numbers need updating after N-2.

## Scripts

```python
# m2b.py: exact (trace) expectations under homoskedastic noise for a weighted one-parameter fluctuation.
import numpy as np
def exact(h, w):
    n = len(h); S = np.sum(w*h**2); T = np.sum(w**2*h**2)
    A = np.sum(w**3*h**4)/(S*T); B = np.sum(w**2*h**4)/S**2
    a = w*h/S; P = np.eye(n) - np.outer(h, a)          # eps_hat = a@e, residuals = P@e
    c0 = w**2*h**2/S**2; ell = w*h**2/S
    EHC0 = np.sum(c0*np.sum(P**2, axis=1)); EHC3 = np.sum(c0/(1-ell)**2*np.sum(P**2, axis=1))
    L = np.outer(1/(S - w*h**2), w*h); np.fill_diagonal(L, 0.0)   # delete-one refits
    EJK = (n-1)/n*np.sum((L - L.mean(axis=0))**2)
    return dict(A=A, B=B, jk_hc0=EJK/EHC0, hc3_hc0=EHC3/EHC0, f_1p2A=1+2*A,
                f_bias_hc3form=1+4*A-2*B, f_today=1+2*np.sum(h**4)/np.sum(h**2)**2,
                true_hc0=np.sum(a**2)/EHC0, f_author_bm1=1+2*A-B, f_review_bm1=1+B,
                exact_unb=1/(1-2*A+B))
r = np.random.default_rng(3)
for n, mode in [(400, 'indep'), (400, 'pos'), (400, 'neg')]:
    g = np.clip(r.beta(0.8, 5, n), 0.02, 1); h = 1/g; z = r.normal(0, 1, n)
    s = np.log(h)/np.log(h).std()
    w = {'indep': np.exp(1.2*z), 'pos': np.exp(0.9*s + 0.6*z), 'neg': np.exp(-0.9*s + 0.6*z)}[mode]
    print(n, mode, {k: round(float(v), 4) for k, v in exact(h, w/w.mean()).items()})
# m2c.py: the same designs, printing 1/B, 1/A, T**2/sum(w**4 h**4) and (sum h**2)**2/sum h**4.
# m2.py: the heavy-weight Monte Carlo (n = 40-120, log-sd of w 1-2, 20,000 noise draws per design),
#        comparing Var(eps_hat)/E[HC0] with 1/(1 - 2A + B), 1 + 2A - B and 1 + B.
```

## Remediation (plan rev 3)

| finding | adopted or rejected | section changed | reason, where not adopted as written |
| --- | --- | --- | --- |
| N-1 (a) | adopted | 4.2, 4.3, 4.6 | c_S = (Σw²h²)²/Σw⁴h⁴ (cluster sums when clustered) is the count for the clustered term and for K1 |
| N-1 (b) | adopted for weighted fits; gap stated for unweighted | 4.3, 5.2, 5.3, 10 | Weighted fits read t(min(df_ref, c_S − 1)). Unweighted fits keep t(min(F1 df, c_lab − 1)), which D5 and D-F18-2 validated. The same argument would cap them at vs(h) − 1; 5d reads that variant exactly on S′ and reports it, without selecting it. Heavy-weight cells `W_heavy` and `W_heavy_cl` added to W as eligibility readings |
| N-1 (c) | adopted | 4.1, 4.3, 5.2 | m = (1 + (1 + b)·B)/(1 − 2A + B): exact unbiased level at b = −1. On the review's designs b = 0 gives 1.0587 / 1.0424 / 1.0139, within 0.0002 of E[HC3]/E[HC0] and 0.003 of the refit jackknife. At w ≡ 1 it is (c + 1 + b)/(c − 1), above today's form by (2 + b)/(c(c − 1)), which is exact from S's records. A, B and c_S are recorded per arm, and 5d reports the first-order error |
| N-2 | adopted | 2 (I2), 5.3, 5.4, 5.8, 9 (O-1) | C-c lists its seven laws by kind (strata, share3, share/crd); its other kinds are read on C-a's and C-b's laws. J = 9 added and J = 39 dropped from C-a/C-b (no keys there; C-e covers the threshold). J = 5 and 7 are band forecasts, named in `select.json`. The cluster jackknife is **not** fitted: its 40 keys move to Regen, because no multiplier candidate selects it and it costs J refits a draw. Re-costed with replays at 0.025 s each: C about 56 (cap 65), step 5 about 107 (cap 125). The descoping order is declared, and saves about 22 |
| N-3 | adopted as card O-5 | 4.1, 5.6 step 1, 6.4, 9 | Recommended: fix b at 0. Both b-margin options land on b = 0 on dev, and its narrowest shape is no clustered term (1.0104) |
| S-new-1 | adopted | 5.6 step 1 (i) | Unit: reds I1, I3, I5, I6, I7, I9, counted once each |
| S-new-2 | adopted | 5.2 | The trace-expectation witness on a moderate design, tolerance 0.005, plus a b = −1 exactness witness at heavy weights and the library's own refit |
| S-new-3 | adopted | 5.6 step 1 (d), 7 | Eligibility caps the sized sparse-arm-support run at 28 core-hours, twice the declared |
| S-new-4 | adopted | 5.5 | Block C reads the few-cluster rule's shown-coverage floor, and an SE/SD floor only where the reference is not a small-df t. The sparse-arm witness keeps the 0.92 coverage bar, with the reason. Its SE-ratio clause was dropped |
| S-new-5 | adopted (label) | 2.1, 4.3, 5.2, 8 item 2 | Contrasts of regimes that share rows are labelled. Disjoint ones go through C3 |
| S-new-6 | adopted | 5.7, 6.2, 6.4, 9 (O-4 note) | N_max is derived from cost (7 core-h a cell), and its setting with the held numbers in view is disclosed. 5.7 now reads "once more". The scale cells' filed forecasts read fresh pilots alone (5 × 1,200), which is costed |
| S-new-7 | adopted as card O-6 | 2.1, 9 | Recommended: label below F. The table is written for that option |
| S-new-8 | adopted | 4.1, 4.3 | "the unbiased level"; the weighted HC2 is named as a different quantity |
| S-new-9 | adopted | 4.3, 5.2 | R_a excludes the Q-term and the P(A = 1) term; the ATT witness is on a weighted design |
| m-new-1 | adopted | 4.2, 5.2, 10 | |
| m-new-2 | adopted | 6.3 | |
| m-new-3 | adopted | 5.4 | |
| m-new-4 | adopted | 4.2, 5.8 | |
