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

A defect whose fix moves a registered study is fixed, and the study regenerated, in the same
row. Do not defer it to a new roadmap item. Fix issues within the row rather than opening new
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
