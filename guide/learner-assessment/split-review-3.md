# X130 split review 3: rows X131, X132, X133 after the review-2 remediation

2026-11-30. Convergence pass on the remediation of `guide/learner-assessment/split-review-2.md` (review 2) and on
Eric's 2026-11-30 decision that the validation tools cover TMLE estimators only. Plans at main
`dc6069f7`; code at cleverly-tmle main `69f2ff1e`. Read: `guide/decisions.md` (both 2026-11-30
lines and the 2026-11-14 line), `split-review.md` and `split-review-2.md` with their remediation
tables, the three scopes, TRACKER rows 112 to 114, the survey's header note, the "For the Part B, C
and D plan revisions" section of `progress.md`, and `git diff c2e2864a dc6069f7`. arXiv
2306.10590v4 and 1811.11347v1 were downloaded again and re-read at the cited equations.

## Verdict

**Amend.** Every review-2 finding is resolved, and the citations hold against the sources: (3.7)
has the `z * se_hat[IF22->33,k] / se_hat[psi_1]` term the mutation drops, (1.5) is the chain
`|Bias_k| <= CSBias_k <= CSBias`, and Thm. B.2's `N_k` counts a row as an event on `S_d >= S_c`.
The new decision is carried into X131 and X132, but two scope statements do not fit the code. The
first is X132's change to the shared balance tables, which already run on non-TMLE fits. The second
is X131 Part C's estimator list. Both are majors because they leave a row's reach wrong.

Counts: 0 blocking, 2 major, 4 minor, 2 nits.

## Findings

### M1. X132: the balance-table change meets non-TMLE fits that the tables serve today

- **Location.** `rows/X132/scope.md` (closed row; at plans ae1962b0f5), "What ships", "Tested balance" ("giving `covariate_balance`
  and `balance_over_time` an interval"), and "Scope of estimators" ("`structural` and the non-TMLE
  longitudinal methods are refused with `API_REDIRECTION`").
- **Defect.**
  - `covariate_balance` is a shipped table, not a new tool. Its guard
    (`src/cleverly/sensitivity/balance.py:649-679`) refuses only g-computation and parametric
    g-formula fits, and point fits that hold no `nuisance`. So a `longitudinal` IPW fit reaches
    it today. `AdaptiveIPTW` is in the `point` family (`assessment.py:1416`), and its support and
    nuisance diagnostics run (`adaptive-iptw.md:312`), so it probably reaches the table as well.
    The plan should check that.
  - The scope can be read in two ways. Under one, X132 refuses the whole table on those fits, which
    removes a shipped reading that the decision does not ask to remove. Under the other, the
    tables gain an interval on every fit they serve, and that extends a non-TMLE estimator against
    both decision lines.
  - The decision line names `AdaptiveIPTW` among the refused fits. X132 does not name it, and Part
    A reads "`point`", the family that holds it. An `AdaptiveIPTW` user, whose estimator is the
    inverse weight, is the reader most likely to expect the inverse-weight test.
- **Fix.** Write the rule into "Scope of estimators". The SMD tables keep their current reach. The
  new interval columns, the Bonferroni family and the inverse-weight test run on TMLE fits only. On
  `AdaptiveIPTW`, `SequentialIPW` and the SNMM they refuse with `API_REDIRECTION` to a TMLE method,
  and the table says why its interval is absent. If Eric meant the tables themselves to stop on
  those fits, that is a separate removal to ask him about. It is not implied by the decision.

### M2. X131 Part C: the `longitudinal` estimator list does not match which fits have a hazard

- **Location.** `rows/X131/scope.md`, Part C, bullet 1 ("`longitudinal` survival and hazard fits
  (LTMLE and SDR)"), and "Scope of estimators".
- **Defect.**
  - `SDR` fits no hazard. Refusal H12 (`scope-and-refusals.md:661`) says so, in the words "The
    {method} estimator fits no hazard", and `IPSI` and `LTMLE(survival_model="iterated_mean")` fit
    none either. On those fits a discrete-hazard PIT of the event model has nothing to read. What
    remains is the per-node censoring mechanism.
  - `SurvivalCTMLE` (`longitudinal/collaborative.py:1608`) and `SurvivalDRTMLE`
    (`longitudinal/drift.py:1515`) are TMLE subclasses of `LTMLE` that fit hazards. The decision
    line covers both, through `CTMLE` and `DRTMLE`, yet the scope does not mention either one.
  - The scope does not say that `SequentialGComputation` and `SequentialIPW` survival fits refuse
    with `API_REDIRECTION`, which the decision requires.
- **Fix.**
  - Event model: `LTMLE(survival_model="hazard")`, `SurvivalCTMLE` and `SurvivalDRTMLE`.
  - Censoring model: every TMLE in the family (`LTMLE` under either survival model, `SDR`, `IPSI`
    and the two survival variants).
  - `SequentialGComputation` and `SequentialIPW`: refused with `API_REDIRECTION`.
  - Part C's plan settles the conditioning set, because a hazard fit can condition on covariates
    measured after baseline (`scope-and-refusals.md:151`), and then a PIT given baseline `x` does
    not apply. X132 Part B's list (`LTMLE`, `SDR`, `IPSI`) should name the two survival variants
    too.

### m1. X133: no "Scope of estimators" section, and the one-step exit sits awkwardly with the decision

- **Location.** `rows/X133/scope.md`, "What ships" and gate 2 "Exit".
- **Defect.**
  - X131 and X132 cite the TMLE-only decision. X133 does not.
  - `AdaptiveIPTW` is a cross-fitted `point` fit by default, and it fits no outcome regression
    (`adaptive-iptw.md:312`, "The outcome row reads 'not fitted'"). It is not named as refused.
  - The exit "ships for the one-step form only if Eric asks" would print a bias statement about
    a DML one-step estimator. The fit did not report that estimator, and it is not a TMLE.
- **Fix.**
  - Add a "Scope of estimators" section that cites the 2026-11-30 line and lists the covered fits
    (`TMLE` and its presets, `CTMLE` and `DRTMLE`, where gate 2 extends to them). It refuses
    `AdaptiveIPTW` with `API_REDIRECTION`.
  - Have the exit say that the one-step form describes an estimator the library does not report
    on that fit, so that Eric's ask is made with that known.

### m2. X133: at the boundary the correct test rejects about `alpha/2`, not `alpha`

- **Location.** `rows/X133/scope.md`, "Validation study", bullet 1 and the mutation bullet.
- **Defect.** (3.7) rejects when `|IF22->33,k| / se_hat[psi_1] - z_{alpha/2} *
  se_hat[IF22->33,k] / se_hat[psi_1] >= delta`.
  - Where `Bias_k = delta * SE`, only the upper tail is reachable, so the correct test rejects
    about `alpha/2`. The lower tail needs `IF <= -delta * SE - z * se_IF`.
  - Thm. 3.2 (3.8) bounds the rejection rate by `alpha`.
  - A level cell that is read as "within Monte Carlo error of 5%" would therefore fail a correct
    implementation. The mutation's "about half" is right.
- **Fix.** State the level verdict as a rejection rate at most `alpha`, with `alpha/2` as the
  expected value at the boundary. State the mutation's cell as a rejection rate near 1/2,
  distinguishable from `alpha/2`.

### m3. X131 Part A: the tie clause under the role swap reads ambiguously

- **Location.** `rows/X131/scope.md`, Part A, bullet 1 ("such a row counts as uncensored for
  censoring").
- **Defect.**
  - The phrase "uncensored for censoring" means that the row's censoring time is not observed. It
    is right-censored by the event. That is the event-before-censoring rule, and it is right. In
    the swapped problem, though, "uncensored" more naturally reads as "the event, censoring,
    was observed", which is the opposite.
  - On a step curve the theorem's step `d <= c ⇔ S(d) >= S(c)` fails inside a flat step. So the
    indicator must read the observed status, not a comparison of curve values.
- **Fix.** Write: "in the swapped run a tied row is right-censored (its censoring time is not
  observed), by the event-before-censoring rule; the indicators read the observed status, not
  `S(d) >= S(c)`, which a step curve does not preserve".

### m4. TRACKER rows 112 to 114 carry the decision unevenly

- **Location.** TRACKER rows 112 and 113, "what": "TMLE estimators; Eric 2026-11-30: TMLE
  estimators only". Row 114 has no such text.
- **Defect.**
  - Rows 112 and 113 say the same thing twice.
  - The question that review 2 m6 asked to relay is now answered, so the next step no longer needs
    it. That is correctly absent.
  - Row 114 does not name the decision.
- **Fix.** In all three rows, write "TMLE estimators only (Eric 2026-11-30)" once.

### N1. X131 Frame cites the 2026-11-14 line for the TMLE-only scope

`rows/X131/scope.md`, Frame, last sentence. It should cite the 2026-11-30 TMLE-only line, which is
the one that applies to tools. "Scope of estimators" also cites `guide/decisions.md` without a date.

### N2. Survey header lists withdrawn claims without pointers

`guide/learner-assessment/survey.md`, header. The note resolves review 2 m4. Naming the review finding next to
each withdrawn claim (for example, "competing risks: review 1 M2") would save a reader the search.

## Status of review 2's findings

| finding | status | evidence |
| --- | --- | --- |
| M1 | resolved | X133 "Validation study": the mutation drops the `z * se_hat` term. Checked against (3.7), where rejection of the mutated test is about 1/2 at `Bias_k = delta * SE`. The `Sigma_hat` swap (Remark 5.1) and the third-order drop are descriptive. The expected level is in m2 |
| m1 | resolved | The boundary law is built with errors in the span of `z_k` and proportional (1.5). Multiplying by `p^{-1/2}` (or `lambda^{1/2}`) is linear, so "in the span of `z_k`" is equivalent to the weighted form |
| m2 | resolved | "approximately"; ties and steps in the plan; false-alarm cell on the correct law. The flat tail counts as a step |
| m3 | resolved (wording in m3) | Haider's `N_k` uses `S_d >= S_c`, that is `d <= c` (proof of Thm. B.2), matching "`d = c` counts as an event" |
| m4 | resolved (nit N2) | Survey header note |
| m5 | resolved | X132 pilot before declaration |
| m6 | overtaken | Eric decided on 2026-11-30. The decision line and `progress.md` record it, and the TRACKER rows name it (m4) |
| N1 | resolved | X131 Part A states the conditional-independence extension as the row's own |
| N2 | resolved | X131 Part C leaves the visit intensity to the plan |

## Commands run

```text
git -C /home/user/cleverly-beta-plans log --oneline c2e2864a..dc6069f7
git diff --stat c2e2864a dc6069f7 -- rows/X131 rows/X132 rows/X133 TRACKER.md guide/learner-assessment/survey.md rows/X130/progress.md guide/decisions.md
git diff c2e2864a dc6069f7 -- (same paths)
grep -n "2026-11-30\|2026-11-14" guide/decisions.md; sed -n 112,118p TRACKER.md
cat rows/X131/scope.md rows/X132/scope.md rows/X133/scope.md guide/learner-assessment/split-review-2.md
curl -sSL https://arxiv.org/pdf/{2306.10590v4,1811.11347v1} -> /tmp/claude-0/x130-split-review3/dl/
pdftotext -layout -> /tmp/claude-0/x130-split-review3/txt/
sed -n 255,300p 2306.10590v4.txt     # (1.4), (1.5)
sed -n 1215,1290p 2306.10590v4.txt   # (3.7), Thm. 3.2 (3.8)
sed -n 1945,1970p, 2070,2160p 1811.11347v1.txt   # c ⊥ d, Lemma 1, Thm. B.2 and proof (S_d >= S_c)
cleverly-tmle @ 69f2ff1e:
  sed -n 640,700p src/cleverly/sensitivity/balance.py     # _refuse_sequential
  grep assessment.py:1416 (adaptive_iptw in point family); adaptive-iptw.md:312
  scope-and-refusals.md:151, :661 (H12: SDR, IPSI fit no hazard)
  grep "class SurvivalCTMLE\|class SurvivalDRTMLE" src   # both subclass LTMLE
  continuous-time-survival.md:40, 93-106; continuous-time-longitudinal.md:224
```

## Remediation (2026-11-30)

| finding | outcome |
| --- | --- |
| M1 | X132: SMD tables keep their reach; the new intervals, family and inverse-weight test are TMLE-only and refuse `AdaptiveIPTW`, `SequentialIPW`, sequential g-computation and the SNMM |
| M2 | X131 Part C: event model on hazard `LTMLE`, `SurvivalCTMLE`, `SurvivalDRTMLE`; censoring model on every TMLE in the family; baselines refuse; conditioning set settled in the plan; X132 Part B names the variants |
| m1 | X133: TMLE-only section; `AdaptiveIPTW` refused; the one-step exit removed |
| m2 | X133: level verdict at most `alpha`, `alpha/2` expected at the boundary; mutation near 1/2 |
| m3 | X131: indicators read the observed status on step curves |
| m4 | TRACKER rows 112 to 114 state the decision once each |
| N1 | X131 cites the 2026-11-30 TMLE-only line, dated |
| N2 | not taken: the header names each withdrawn claim, and the reviews hold the detail |
