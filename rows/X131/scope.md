# X131 Survival nuisance calibration: scope

Proposed 2026-11-30 by thread "Plan and build nuisance validation tools" from the survey
`guide/learner-assessment/survey.md` (tool T3), at Eric's ask for rows that give users the tools to validate their
own nuisance estimators. Kind: code and statistical. Priority: high for part A. Unclaimed. The
split reviews are `guide/learner-assessment/split-review*.md`.

## Frame

Eric's principles (`guide/decisions.md`, 2026-11-29 and 2026-11-30 lines): bring your own
nuisance estimator; own its validation; the library provides the tools. This row is a tool of the
third kind. It prints what it found and what it cannot show, never that a learner is adequate. It
covers TMLE estimators only (`guide/decisions.md`, the 2026-11-30 TMLE-only line; see "Scope of estimators").

## Why

The continuous-time families give a user with a misspecified hazard or censoring model no
evidence today: `nuisance_models()` reports candidate CV losses only, and for a cross-fitted fit
only the first fold's (cleverly-tmle `docs/technical-reference/continuous-time-survival.md:445`,
`continuous-time-longitudinal.md:224`, at main `69f2ff1e`). The censoring curve enters every clever
covariate's denominator. The check is single-fit and needs no refit.

## Parts

One cleverly-tmle PR per part, in order. Each part's plan settles its own derivation first.

**Part A, `continuous_survival`, global test (high).** A censored probability integral transform
(D-calibration) of the fitted conditional survival curve, from out-of-fold curves at each row's own
time: bin masses with censored rows spread over the bins above their censoring PIT (Haider et al.,
arXiv 1811.11347v1, sec. 3.5 eqs. (9)-(11), App. B.5 eqs. (24)-(26)). Their Thm. B.2 gives equal
expected bin mass for a continuous, strictly decreasing curve with `C` independent of `T`; this row
extends that to independence given baseline covariates `x`, its own (straightforward) extension,
which the plan states. That is this family's setting and no other's (split review M1). The fitted
curves are step curves (Breslow-type), so they meet the theorem only approximately; the plan
states how ties and steps are handled (a randomized PIT within a step is one option) and the study
reads the false-alarm rate on the correct law (split review 2, m2).
- Run for the all-cause survival curve and, with the roles of event and censoring swapped, for the
  censoring curve. Both stay well defined under competing risks; only a per-cause check is refused,
  until a source defines a cause-specific censored PIT (split review M2). Ties follow Haider et
  al.'s convention (a row with `d = c` counts as an event). On step curves the event and
  censoring indicators read the row's observed status, not a comparison of `S(d)` with `S(c)`; in
  the swapped run a row observed as an event is a censored observation of the censoring time, and
  the plan states it (split review 2, m3; split review 3, m3).
- A Wald test of the vector of per-row bin contributions against `1/B`, with its empirical
  covariance (and the fit's clusters), on `B - 1` df. Haider et al.'s Pearson df does not hold once
  censored rows contribute fractions; the Wald form is this row's own proposal, derived and
  reviewed in the part's plan.
- The PIT histogram as a picture.
- A storage check first: the record must keep out-of-fold per-row curves at each row's own time;
  if it does not, the part adds that storage.
- A time-specific risk calibration table at each target time, descriptive, if its source is read
  (Graf et al. 1999 or Austin, Harrell and van Klaveren 2020, both blocked in the cloud; the local
  research thread reads one before the plan). An IPCW table reads the censoring model this row
  also tests, and its caveat says so.

**Part B, local test (medium, gated).** The regression form of Zhao et al. (arXiv 2102.10473v6,
Alg. 1 and 3), because a global PIT test passes any model equal to the true conditional law given
a reduction `g(x)` of the covariates, such as one that drops covariates (their Thm. 1). Their Monte
Carlo null redraws `U ~ U(0,1)` independent of `X`; under censoring, whether a row is censored
depends on `U` and on the censoring law, which is the other model under test (split review m4).
The part starts with a derivation of a valid null (possibly a parametric bootstrap from the fitted
censoring law); if none holds, it is refused with that reason.
Plan `plan-B.md` (2026-12-06) derives a null that needs no censoring model (a sample-split
studentized regression test) and ships it as a separate call, `local_calibration(result)`, not
inside `nuisance_models()`, because it fits regressions (plan-B Q1).

**Part C, longitudinal and `continuous_longitudinal` (medium, gated on sources).**
- `longitudinal` fits: the event model where a hazard is fitted (hazard `LTMLE`, `SurvivalCTMLE`
  and `SurvivalDRTMLE`; SDR and IPSI fit no hazard, refusal H12; iterated-mean `LTMLE` fits none either), and the
  censoring model for every TMLE in the family. The plan settles the conditioning set when
  covariates are measured after baseline (split review 3, M2). Discrete hazards give a PIT with
  atoms, so the plain test would reject a correct model. A randomized PIT for discrete forecasts (Czado,
  Gneiting and Held 2009, *Biometrics*, not yet read) is the candidate.
- `continuous_longitudinal` event and censoring intensities given a time-varying history: the
  time-rescaling (compensator) form (Brown et al. 2002, *Neural Computation*, not yet read) is the
  candidate. Recurrent processes are that theorem's home case, so the visit intensity may be
  covered once the source is read; the plan decides (split review 2, N2).
- Both sources go to the local research thread before Part C's plan. If neither is readable, the
  part is refused with its reason.

## Scope of estimators

TMLE estimators only: the event model on hazard `LTMLE`, `SurvivalCTMLE` and `SurvivalDRTMLE`; the
censoring model on those three, `SDR` and `IPSI`; and the continuous-time TMLEs (split review 4, N3).
`MediationTMLE` (X5) has no survival or censoring curve, so this row has nothing to read there. Sequential g-computation and IPW refuse with
`API_REDIRECTION`. The 2026-11-14 decision says no
new work extends a non-TMLE estimator; Eric confirmed on 2026-11-30 that it covers validation tools (`guide/decisions.md`, 2026-11-30).
The parametric g-formula takes only fixed nuisances, so a learner tool has nothing to read there.

## What it cannot show

Printed with every reading: the test reads only under the estimator's own coarsening-at-random
assumption; heavy early censoring makes any model look calibrated (Haider et al. App. B.5);
calibration is necessary, not sufficient, for the rate the estimator needs.

## Dependencies

Readings go into `nuisance_models()` first. X130's `learners()` picks them up in the X130 part
that reaches each family (Part D for the continuous-time families, Part C for `longitudinal`).

## Validation study

Per part. Part A: a correct Cox law, a non-proportional-hazards law and an omitted-interaction
law, each with covariate-dependent censoring and with and without a competing event. Cells: the
Wald test's false-alarm rate at 5% on the correct law; detection on the two wrong laws, for the
event model and for the censoring model; a deliberate-mutation control (the censored spreading of
eqs. (25)-(26) dropped, which must bias the bins). The laws use correct and deliberately wrong
nuisances to exercise the tool; no learner is studied or labelled. The verdict cells register rows
in the implementation validation grid (decision 2026-11-30: tools are validated like estimators).

## Next step

Eric looks at the proposed split. Then a thread claims the row, opens its `docs/roadmap.md`
section in cleverly-tmle with the first PR, and writes Part A's plan.
