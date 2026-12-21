# Science rules

These rules decide what a row may ship and how it must argue for it. The cleverly-tmle
`CLAUDE.md` ("Scientific changes") and `docs/architecture-invariants.md` hold the code-side
rules; read them too.

## TMLE first

The point of the library is TMLE estimators and the related EP learner; users expect the
methods to be TMLE-related. When a row chooses an estimator, prefer a TMLE or EP form.
Non-TMLE estimators (IPW, g-computation, one-step or pseudo-outcome regressions, comparators)
enter only as utilities or auxiliaries a TMLE method needs: baselines, nuisances, diagnostics or
comparators. The plan says which role each one plays.

## Natural extensions

Be generous with extensions built only from standard steps: linearity, the delta method, a
fixed-dimension stack, the chain rule, an indicator reduction, a finite partition, a cluster as
the unit, and stacked estimating equations. Such an extension qualifies unless a source records a
step as open or defective, or it needs a new limit theorem.

Do not extend into anything that needs a new fundamental proof: data-adaptive selection, a
training-fold fluctuation replacing the pooled one, a growing target dimension, or arbitrary
dependence. Refuse an unsupported but well-posed composition explicitly, with the reason, and
never return an approximation to a different estimand.

## Theory and comparators

A missing comparator never blocks a method, a study or a release. A comparator is acceptance
evidence for the claims it covers, labelled comparator-backed, but it never replaces missing
theory and never lifts a hard stop. Each changed term keeps its own independent check
(`docs/architecture-invariants.md#theory-and-comparators`).

## The nuisance standard

Users bring their own nuisance estimators, own their validation, and use the library's tools to
validate them ([decisions](decisions.md), 2026-11-30). Every plan, implementation, study design
and docs review checks a row against these four points, and a breach is at least a major finding.

1. **No nuisance learner code without a need.** The library ships a nuisance learner only when an
   estimator, a study or a validation method needs it: a default an estimator fills a slot with,
   a part of an estimator (the binned density, the classifier ratio route, X94 C's joint path and
   the torch core it runs on), a study's declared learner, or a learner a validation tool fits. A
   general-purpose learner offered for users to pick (for example a stand-alone MLP or hazard
   network) does not pass. Users plug in their own.
2. **No nuisance tracking.** No support key, row, label, qualifier, reason, failure list or
   exemption reads a nuisance learner's class or settings, the default library included. What
   may read a learner: a theory condition of the estimator (the Donsker marker, a stacked
   parametric score), the few-cluster regime gate, which treats every adaptive learner alike, and
   an estimator part.
3. **No learner certification in studies.** Studies follow "Nuisances in estimator studies" in
   [studies](studies.md). A learner's measured behavior goes into `limits` or docs as
   information, never into a gate.
4. **Docs teach the three principles.** A page that describes learners says that the user picks
   and validates them, and points to the validation tools (X130 to X133). No page implies that a
   label vouches for a learner, or recommends a shipped learner as validated.

## The linear-remainder check

Every plan and implementation that ships an interval says whether its remainder is linear in one
nuisance's error. That happens when the estimator fits a reduced regression or mechanism on an
estimated index (`g_n` or `Qbar_n`) and the theory treats conditioning on `(index_n, index_0)` as
harmless. Three rows found this flaw: X21, the shipped DR-TMLE and X17.

If the remainder has this form, the interval ships only where the term vanishes (H1, H2 or a
known mechanism), and elsewhere it takes a withholding status. A registered study then needs one
cell on a non-H1 law with an estimated index, so the evidence can see the term.
[linear-remainder-audit.md](linear-remainder-audit.md) gives the pattern, the identity and the
test.

## Defects found along the way

A defect is fixed in the row that finds it. When the fix gives a registered study a reason to
rerun ([studies](studies.md#when-a-study-reruns)), the study is regenerated in the same row; a study
the fix only moves stands, with a **Recorded before** row. Do not defer it to a new roadmap item. Fix issues within the row rather than opening new
rows for them.

## Citations and sources

- Read sources first-hand. When a paper is blocked in the cloud, the coordinator sends the
  reading to the local research thread, which writes a sources file through a plans PR. Do not
  work from memory or abstracts.
- Cite the published (DOI) version at a locator someone read. Preprint and published numbering
  and substance differ. Example: Díaz, Williams, Hoffman and Schenck (2023), *JASA* 118(542):
  published section 5 is arXiv section 4, published Lemma 4 is arXiv Lemma 3, and published
  section 5.2 Step 3 fluctuates "using all the data points in the sample", which the arXiv
  revision omits.
- Never cite unread material.

## Examples and tutorials

Examples and notebooks show working workflows, not refusals.
