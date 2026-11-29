# X81 source read: WP302 Lemmas 1 and 2

Local research session on Eric's machine, 2026-11-28, for plan Q6.
**[derivation]** marks this session's own reasoning.

**Source.** van der Laan (2012), "Statistical Inference when using Data Adaptive Estimators of
Nuisance Parameters", U.C. Berkeley Division of Biostatistics Working Paper 302,
<https://biostats.bepress.com/ucbbiostat/paper302/>. The bepress PDF, downloaded through the
browser (`cleverly-references\X81\wp302.pdf`). Printed pages 5-6 and 26-29 were rendered and read
as images; page numbers below are the printed ones. The journal version (Int J Biostat 10(1):29-57,
2014, doi:10.1515/ijb-2012-0038) is closed and was not read.

## Answers

| question | answer |
| --- | --- |
| What does Lemma 2 say about a truncation bound? | **Nothing.** No bound appears in Lemma 1, Lemma 2 or their derivations. |
| Does it describe a targeting loop? | No. It takes any g*_n that solves the score. The loop is covered only through that. |
| Where does a bound appear in the paper? | In one remark after Theorem 1 (p. 6): the first second-order condition holds if ḡ*_n − ḡ_0 is o_P(n^{−1/4}) in L2 **and** ḡ*_n > δ > 0 with probability tending to 1. That is a positivity condition, not a truncation rule. A text search finds no "truncat" anywhere in the PDF. |
| Sign of the H(A − g) term | **Plus in Lemma 2**, for Lemma 2's own functional Ψ1(g) = ∫H0 ḡ dP0. That functional is minus the first-order change of the IPTW functional, so the influence curve of the IPTW estimator carries **minus** H0^r(A − ḡ0). |
| Re-running the loop at several bounds? | **Not covered.** Nothing in the paper concerns several bounds, a truncation curve, choosing a bound, or joint behaviour across bounds. |

## Lemma 2 as printed (p. 28)

Definitions: Ψ1(g) = ∫H0(W) ḡ(W) dP0(W), H0 = Q̄0/ḡ0; Ψ1^r(g) = ∫H0^r(W) ḡ(W) dP0(W),
H0^r = Q̄0^r/ḡ0; D_H(g) = H(W)(A − ḡ(W)) (p. 27).

Hypothesis: "Let g*_n satisfy P_n D_{H^r_n}(ḡ*_n) = 0, where H^r_n = Q̄^r_n/ḡ_n for some estimator
g_n (not necessarily equal to g*_n) and estimator Q̄^r_n of E0(Y | A = 1, ḡ0(W))."

Conditions, each o_P(1/√n):

- R_{1,n} = P0(Q̄^r_n − Q̄^r_0)(ḡ0 − ḡ*_n)/ḡ0
- R_{2,n} = P0(H^r_n − H^r_0)(ḡ0 − ḡ*_n)
- R_{3,n} = (P_n − P0){D_{H^r_n}(ḡ*_n) − D_{H^r_0}(ḡ0)}

Conclusion: Ψ1(g*_n) − Ψ1(g0) = (P_n − P0) D_{H^r_0}(ḡ0) + R_{1,n} + R_{2,n} + R_{3,n}.

The lemma states no Donsker, consistency or positivity condition of its own; those are Theorem 1's
(pp. 5-6) and are what make R_{3,n} small.

**Sign chain.** p. 26 reduces P0(D(g*_n) − D(g0)) to P0 Y A(g0 − g*_n)/g0² plus a quadratic term,
and p. 27 writes the first as P0 Q̄0(ḡ0 − ḡ*_n)/ḡ0, which is −(Ψ1(g*_n) − Ψ1(g0)). With Lemma 2's
plus sign this gives IC = D(g0) − ψ0 − H0^r(A − ḡ0). Theorem 1 prints **plus** (p. 6). The
contract page's defect 1 and its minus sign are confirmed.

## Lemma 1 (p. 27)

Defines Q̄^r_{0,n} = E0(Y | A = 1, ḡ0(W), ḡ*_n(W)) and Q̄^r_0 = E0(Y | A = 1, ḡ0(W)); assumes
R_{1,n} = P0(Q̄^r_{0,n} − Q̄^r_0)(ḡ0 − ḡ*_n)/ḡ0 = o_P(1/√n); concludes
Ψ1(g*_n) − Ψ1(g0) = Ψ1^r(ḡ*_n) − Ψ1^r(ḡ0) + R_{1,n}.

## Two further print errors **[derivation]**

Neither changes the package's formula. They are not among the three the contract page records.

1. Lemma 1's statement has P0 Q̄0(ḡ*_n − ḡ0)/ḡ0, as its definition of Ψ1 requires. Its proof, and
   the sentence after the proof, write (ḡ0 − ḡ*_n), the opposite sign. R_{1,n} is likewise
   defined with (ḡ0 − ḡ*_n) but added where (ḡ*_n − ḡ0) is needed, which does not matter for an
   o_P term.
2. Lemma 2's R_{1,n} has the estimator Q̄^r_n where Lemma 1's has Q̄^r_{0,n}. The lemma's identity
   follows only with Q̄^r_{0,n} (as in Lemma 1 and in Theorem 1's second condition, which takes
   Q̄^r_{0,n} at g_n). The difference between Q̄^r_n and Q̄^r_0 is what R_{2,n} already holds.

## What this means for plan section 2.4

- **"Lemma 2 covers each point" is too strong.** Solving the bounded score is only the lemma's
  hypothesis. Its conclusion also needs R_{1,n}, R_{2,n} and R_{3,n} to be o_P(1/√n) with
  H^r_n estimating H0^r = Q̄0^r/ḡ0. **[derivation]** If a bound l binds on g0 on a set of positive
  mass, ḡ*_n (clipped at l) does not converge to ḡ0 there, so these conditions fail in general
  and the lemma gives nothing for that point. If l < inf ḡ0, the bound stops binding in the limit and the lemma
  applies to that point as to the unbounded fit, under the same conditions.
- This agrees with the plan's own paragraph that a bound binding on g0 moves the limit to a
  truncated functional, and with its rule that interval columns are kept only where g0 is
  unclipped. The wording to change is the attribution: the curve at bounds that bind is the
  package's step, not Lemma 2's.
- Each point can be justified one bound at a time at most. Nothing supports a joint statement
  across the curve.
- The plan's section 0 says Theorem 1 "assumes" ḡ*_n bounded away from 0. In the paper this is in
  the remark after the theorem, as part of a sufficient condition for the first second-order term.

## Not read

- The journal version (2014).
- WP302's TMLE theorems beyond the iteration statements on pp. 9 and 11, which target Q and g
  together and are not the IPTW loop this row uses.
