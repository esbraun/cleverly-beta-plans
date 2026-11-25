# X126 Informative visit processes (self-censoring) and pooled longitudinal curves: parked

**Status: parked. Not scheduled, not a roadmap item, not in the TRACKER priority tiers** (Eric, 2026-11-25: "Let's not make it a
roadmap item for now; keep enough detail documented we can pick up later if need be"). Nothing here is on cleverly-tmle's
public `docs/roadmap.md`. No thread should claim the row without a new decision from Eric. This file is the pick-up summary; the
full detail is in the two sources files and nothing in them needs to be re-read from the papers to resume.

## Where the detail is

| file | holds |
| --- | --- |
| `rows/X126/sources.md` | first-hand read of Díaz (2026), arXiv:2610.09234 (self-censoring and shadow-variable identification for longitudinal modified treatment policies): the assumptions, bridge and adjoint equations, gradients `D = D^seq + D^br`, second-order remainders, the estimator, nuisance learning, stated limits, and the mapping to cleverly rows (what fits, what does not) |
| `rows/X126/sources-2.md` | first-hand read of Susmann et al. (2025), arXiv:2509.26554 (pool-and-smooth SDR curves with isotonic calibration and multiplier bands): algorithms, theorem, simulations; **what a row would need** for pooled multi-horizon curves with sporadic outcome missingness; **the TMLE-first call** (a pooled LTMLE design sketch); and the **derivation of a TMLE version of Díaz's bridge (visit-bias) correction with a difficulty call** |

PDFs and extracts are in `cleverly-references\arxiv-2610.09234\` and `cleverly-references\arxiv-2509.26554\` on the local machine.

## The two candidate rows, if picked up

1. **Pooled multi-horizon `Repeated`-outcome curves with sporadic outcome missingness (the nearer-term candidate).**
   Susmann et al.: lag-diagonal pooling with calendar time as a predictor (`τ` learner fits instead of `τ(τ−1)/2`), a declared sporadic-measurement
   indicator `R_t` separate from dropout `C_t` (the `R` weight enters only the terminal node), cross-fitted SDR with an isotonic calibration of each
   regression, joint multiplier bands. It extends the shipped `Repeated` outcome of `LTMLE`/`SDR`/`IPSI` (X91/X92 area), which today refuses a missing `Y_t`
   on an uncensored row and tells the user to encode it as `C_t = 0`. The paper's estimator is **SDR, not TMLE**; the TMLE-first design is "smooth the
   initial regressions, target each horizon separately" (a sketch, not a theorem; `sources-2.md` section 5). The row would need: the `R_t` declaration and
   its refusals (an `R_t` that reads the unobserved outcome is MNAR), a long-form pooled regression layer with a Markov order, an exact-law test that a
   pooled fit saturated in time equals the shipped per-horizon fit, mutation controls on the terminal-only `R` weight, a registered study (missingness
   `α ∈ {0, 0.5, 0.8}`, an `n` ladder, the shipped per-horizon curve as comparator, runtime row, and the strong-confounding cells if the isotonic step ships:
   the paper's isotonic version under-covers there, about 90% pointwise), and an `experimental` status until it registers.
2. **Visit-contingent policies and the missing-not-at-random bridge (the larger bet).**
   Díaz (2026): policies that read the counterfactual visit indicator with a known continuation rule (grace period, escalation at visits, random continuation);
   under MAR this reduces to existing machinery plus a policy declaration (usable without any shadow variable; the shipped declarations may not expose the
   counterfactual visit, not checked). The MNAR shadow-variable route is untested (no simulations or software in v1), has a restrictive dual range condition
   (likely to fail with a binary shadow variable), and its bridge correction is a one-step add-on. A **TMLE version of the bridge correction** for the
   observed-history setting is straightforward in outline: one extra targeting equation per bridge (`β → β·exp(εg)` with `P_n[λ̂(Rβ − 1)] = 0`, run before the
   usual LTMLE passes), validity from the paper's Proposition 1 plus the usual TMLE argument, labelled a targeted-estimating-equation TMLE (not a substitution
   estimator in a model), difficulty low to moderate; the full-history setting is moderate to high; a strict efficient TMLE is research-level. What blocks every
   version is estimating the adjoint and the range condition (`sources-2.md` section 6).

## Not for now

The shadow-variable identification family, F16 (d) (the paper does not give a tilt), X99, the hazard and continuous-time engines (X91/X6; the papers are
discrete-time), and any sensitivity analysis for the shadow-variable restriction (future work in both the paper and here).

## To resume

Get a decision from Eric, then: for candidate 1, a plan row that starts from `sources-2.md` sections 5 (what a row would need) and the exact-law tests;
for candidate 2, first re-check whether the author has released finite-sample evidence or software (v1 had none) and whether the `lmtp` `curve` branch
can serve as a comparator.
