# X123 part (f) plan review (plan-f.md rev 1)

**Verdict: amend then implement.** Counts: blocker 0, major 2, minor 5, nit 2.

The decision to refuse is right on the merits. Knowing the trial's randomization probability does
not change the nonparametric bound of the trial effect. It could narrow only the working-model
projection's interval, and only when the external rows are biased. That interval is already
experimental, and a known-`e` version would need the data-adaptive selection theory of Theorem 1
re-derived in a smaller model. Two things need fixing first. The refusal text should not make a
negative claim about the paper, and the field should follow the refuse-only pattern that X124 is
adding for `weights=`, `cluster=` and `strata=`.

Reviewed at cleverly-tmle `d30703e` (`git log --oneline -1` → `d30703e Merge pull request #750 ...`)
and plans `390763d2`.

## Verified plan claims

| plan claim | where checked | result |
| --- | --- | --- |
| `TRIAL_BINARY_TREATMENT_REFUSAL` 894-900, `implementation_gap`, F40 | `study.py:894-900` | yes |
| `TrialWithExternalData` 904; fields 960-966; `__post_init__` 968-990; `_check_prepared` | `study.py:904`, `:960-966`, `:968`, `:1052` | yes. `_check_prepared` is at 1052, not 1031 (immaterial) |
| `PointTreatment.treatment_probabilities` docstring 540-548 | `study.py:536-544` | yes, 4 lines off |
| `g` fitted on all training rows, trial and external | `atmle.py:1641-1643` | yes: `_fit(learners.treatment, w[train], a[train], ...)` |
| `Π` from the `S` regression; `π` from `S` on `W` | `atmle.py:1644-1656` | yes. With controls only, `source1` is 1 and `Π(W,0)` is fitted on control rows (1645-1648) |
| no nuisance is `P(A=1 \| W, S=1)` | `Nuisances`, `atmle.py:770-816` | yes |
| `g = πe`, `Π(W,0) = π(1−e)/(1−πe)` with external controls only | algebra | yes |
| `_trial_family.py` is 138 lines | `wc -l` → `138` | yes |
| A1/A2 at adaptive-tmle.md:49-50; "D_w is a gradient there and not that model's efficient influence function" 271-273; remainder products 291-296; status 298-312; refusals 325-341 | adaptive-tmle.md | yes (status starts at 297) |
| scope-and-refusals.md:312 "not a field of the design" | file | yes. adaptive-tmle.md:340 says "not accepted by the design" |
| "the ATE bound is the same for both" | point-treatment-tmle.md:1299-1300 | yes, under "Known treatment mechanism" (1226) |
| ATT `known_score` precedent backed by Chen, Hong and Tarozzi (2008) | point-treatment-tmle.md:1261, 1293-1300 | yes |
| F40 table 2678-2682 | roadmap.md:2668-2682 | yes. The kind `efficiency` exists in the roadmap's kind table (roadmap.md:197) |
| UG "Compare with the trial alone" 116-138 | trial-with-external-data.md:116-138 | yes |
| overlap upper panel shows pooled `g` at trial rows (X124 side note) | `plotting/_overlap_time.py:616-648` plots `fit.treatment_probability[trial]`, which is `raw_g` (`atmle.py:2605`, `:1642`) | **confirmed**. File it with X124 |
| TR-U2 text | `rows/X113/reviews/ug-effects.md:300-311` | yes |
| the nonparametric EIF of `Ψ` is orthogonal to `T_e = {S(A−e)h(W)}` | exact computation below | **yes** |
| `D_w` is not orthogonal to `T_e` | exact computation below | **yes when the external bias is nonzero; zero projection at no bias** (finding 4) |
| "a known probability does not narrow the trial-alone ATE interval" | point-treatment-tmle.md:1272-1273, 1299-1300 | **yes** (see finding 7 for wording) |

Exact check on a finite law (W, S, A, Y binary; both external arms; `e` known; script
`/tmp/claude-0/x123/scratch-f/proj.py`). It computes `E[D · S(A − e(W)) · 1{W = w}]` for the
nonparametric EIF of `Ψ` (the X90 source's Lemma 1 form) and for the `(S − Π)C` term of `D_w`
(Lemma 8, `C = A/g τ_S(W,1) − (1−A)/(1−g) τ_S(W,0)`):

```text
$ .venv/bin/python /tmp/claude-0/x123/scratch-f/proj.py
bias=0.0 D_Psi nonparametric: E[D*S*(A-e)*1(W=w)] = [0. 0.]
bias=0.0 D_Pi term of D_w: E[D*S*(A-e)*1(W=w)] = [0. 0.]
bias=0.15 D_Psi nonparametric: E[D*S*(A-e)*1(W=w)] = [0. 0.]
bias=0.15 D_Pi term of D_w: E[D*S*(A-e)*1(W=w)] = [-0.019345 -0.023597]
```

Analytically, the `(S − Π)C` projection is
`π e(1−e)[(1−Π(W,1)) τ_S(W,1)/g + (1−Π(W,0)) τ_S(W,0)/(1−g)]`. It vanishes when `τ_S = 0`. The
`U_A` and `U_S` terms also vanish when the working models contain `τ_A` and `τ_S`.

## Check results

1. Code claims: verified (table). No finding.
2. Theory: estimand, identification, nuisances, remainder and refusal decision are right.
   Findings 3 and 4 correct two side claims. Linear-remainder verdict for the shipped path is
   unchanged and correct (adaptive-tmle.md:291-296; no estimator change).
3. Sources: finding 2.
4. Scope: refusal is explicit and typed, and no quality-for-time trade appears. Finding 1 covers
   the X124 pattern.
5. Tests: a guard has no term that vanishes at the truth. W-f2's ordering check is the right
   control. Finding 6 covers W-f4.
6. Studies: none needed, since a refusal makes no inference claim. Agreed. No finding.
7. Plots and assessment: the refusal fires at construction, so no result reaches any plot or
   refutation, validation or sensitivity operation, and no `KINDS` or plot-matrix entry is needed.
   No finding.
8. Docs: finding 5.
9. Open questions: answered at the end.

## Findings

### 1. major: the field must follow X124's refuse-only pattern, not the "not a field" convention

Evidence: `rows/X124/scope.md:19-20` gives `TrialWithExternalData(weights=, cluster=, strata=)` a
typed refusal in place of the bare `TypeError` (TR-S2). Plan section 1 "Out of scope" and open
question 2 assume those siblings stay absent ("Their refusal convention is unchanged"). Both rows
edit the same lines. They add fields after `outcome_family` (`study.py:966`), put the first
statement in `__post_init__` (`:968`), and change the rows at scope-and-refusals.md:312 and
adaptive-tmle.md:340 and the parametrized `TypeError` test (`test_atmle_refusals.py:108-113`).
Without one pattern the design will refuse in two styles, and a call that passes both `weights=`
and `treatment_probabilities=` gets an order that depends on whichever PR merged last.

Remediation: adopt X124's shape exactly. Use the same annotation and `None` default, the same
docstring form (`name : None` plus a refusal sentence), and one ordered check at the top of
`__post_init__`. Put that check before the `tuple(self.adjustment)` conversion, ideally as a
shared table of field → `Refusal` that both rows extend. Use the same test layout: a parametrized
refusal test over all refuse-only fields with the spy, and the residual `TypeError` test for
`intermediate=` and `treatment_missingness=`. Rewrite rows 312 and 340 together: split the
refuse-only fields out of the "not a field" row. Agree a merge order with the X124 thread and
rebase the second PR onto the first. Delete the stale premise from out-of-scope and open
question 2.

### 2. major: the refusal text makes a negative claim about the paper and misstates the gradient

Evidence: the drafted text says "Its influence function is a gradient in the model that leaves
randomization unknown, and no estimator for the model that knows it is derived
(arXiv:2405.07186v2; ...)". The F40 row adds "the source gives no projection". Section 0 admits
the paper was not read for this claim, so attributing an absence to it breaks guide/science.md
("Never cite unread material"). In the model that leaves randomization unknown, `D_w` is not
just "a gradient". It is the only gradient there, the canonical one. The point is that in the
model that knows randomization it remains a gradient but is no longer the efficient one
(adaptive-tmle.md:271-273).

The recorded first-hand read already supplies positive locators. It is X90-sources.md, removed
from the tree at `7a9f639d`; read it with `git show 7a9f639d^:X90-sources.md`. Line 33: Sec 2.2's
model M uses knowledge of `p_A`, the randomization probability in `S = 1`, and no other
knowledge. Line 44: Lemma 1 gives the EIF of `Ψ` "in a model restricting at most g(A | S, W)",
the same with or without known `p_A`. Lines 74-76, 262 and 288-289: Algorithm 1 and Lemma 8 use the pooled
`g(a | W)`. So the plan's "derived here" orthogonality of `Ψ`'s EIF is Lemma 1. The read records
no known-`p_A` estimator of `Ψ_w`, but a summary cannot certify an absence.

Remediation: state only positive facts with locators, and make the gap package-level, so the text
no longer waits on open question 1. For example: "Adaptive TMLE estimates the pooled treatment
mechanism P(A = 1 | W) and the trial-membership mechanism P(S = 1 | W, A), and the trial's
probability P(A = 1 | W, S = 1) fixes neither. Its influence function is efficient when that
probability is unknown. When it is known, a smaller influence function exists for the
working-model parameter, and no estimator that attains it is derived here
(docs/technical-reference/adaptive-tmle.md, Influence functions)." Cite the paper as the package
already does (`doi:10.1515/jci-2024-0025; read as arXiv:2405.07186v2`) for Lemma 1 and Algorithm
1 only. In the F40 row, replace "the source gives no projection" with "no projection or estimator
is derived here". Asking the research thread whether Sections 2-4 or Appendix C give a known-`p_A`
variant becomes optional and non-blocking. If it does, open an F40 part.

### 3. minor: route 2's linear-remainder claim is unsupported

Evidence: plan section 2 says estimating `h*(W) = E[D_w(A − e) | W, S = 1]/(e(1−e))` is "a
regression on an estimated index, the pattern the linear-remainder check exists for". In that
expression the outcome enters `E[D_w(A−e) | W, S=1]` only through `Q(1, W, A)`, so `h*` is an
analytic function of fitted nuisances. Even a pseudo-outcome regression on `W` conditions on the
fixed `W`, not on `g_n(W)` or `Q̄_n`. The audit pattern (linear-remainder-audit.md, "The pattern")
needs an estimated index as the conditioning variable.

Remediation: delete the sentence and the "would fall into the family" clause in the verdict
paragraph. The refusal stands on the missing derivation and the data-adaptive selection argument,
which guide/science.md "Natural extensions" bars.

### 4. minor: non-orthogonality holds only when the external rows are biased

Evidence: the exact check above. The projection of `D_w` on `T_e` is zero at `τ_S = 0` with
working models that contain the truth, and nonzero at bias 0.15. So any gain from a known `e`
vanishes in the case where pooling helps most.

Remediation: in the F40 row and the new sentence after adaptive-tmle.md:273, say "is not
orthogonal to its scores when the external rows' bias is nonzero". Keep the refusal free of any
suggestion of a large lost gain. The existing unqualified sentence at 271-273 can take the same
qualifier in this PR.

### 5. minor: the docs list misses three places

Evidence:

- `docs/user-guide/trial-with-external-data.md:155-163`, "What the method refuses", lists the
  design's refusals and would omit this one.
- `docs/roadmap.md:220`, the investigation summary row for F40, lists the kept claims and kinds
  and needs the new claim with `efficiency`.
- The plan does not cite the existing deliberate-mutation witness
  `tests/unit/test_atmle_exact.py:538-555`
  (`test_a_trial_treatment_mechanism_in_the_clever_covariate_leaves_a_first_order_remainder`). It
  shows that putting the trial's `g(a | S=1, W)` in place of the pooled `g` leaves a first-order
  remainder (slope 0.85-1.15). That is direct evidence for "the trial's probability fixes
  neither", and it guards the refusal's premise.

Remediation: add one clause and a scope-and-refusals link to "What the method refuses". Update
roadmap line 220. Cite the mutation test in section 2 and in the new adaptive-tmle.md sentence.

### 6. minor: W-f4 names a test that does not exist

Evidence: `ls tests/unit | grep -i refus` lists no `test_refusal_texts`. Two existing tests
already cover the claim for any module-level record: `tests/unit/test_refusal_codes.py:553`
(`test_every_roadmap_id_is_a_literal_with_a_heading`) and `:617`
(`test_every_module_level_gap_record_names_a_roadmap_id`).

Remediation: drop W-f4 or point to those tests. In W-f1, keep the assertions on the code, the
roadmap id and the alternative.

### 7. nit: the trial-alone wording should carry its condition and owner

The claim is right: the ATE bound is unchanged (point-treatment-tmle.md:1299-1300), and a known
mechanism gives an interval that is not conservative, with no gain in width (1272). With a wrong
outcome model, estimating the probability by maximum likelihood in a correct model gives a smaller
true variance, and the reported SE is then conservative (1273). Keep "rests on no model of who got
treated" together with its condition: the outcome model is cross-fitted or fixed parametric, as
the page's `LinearRegression` is (1272). Link the "Known treatment mechanism" section, not only the
ATT paragraph.

### 8. nit: W-f3 "unchanged bit for bit" has no reference value

Compare the default against an explicit `None` within the test. The existing workflow tests and
canonical studies already guard the estimator path.

## Open questions

1. Finding 2 answers it. The recorded read already gives Lemma 1 (same EIF for `Ψ` with or
   without known `p_A`) and Algorithm 1 (pooled `g`). Rewrite the text so it does not depend on
   a paper's silence. A research read is then optional.
2. Use a refusing field, in X124's pattern (finding 1). The premise that the siblings stay absent
   no longer holds.
3. Agree: `implementation_gap` with F40. It matches the sibling at `study.py:894-900`, and
   `_refusal.py:41-43` reserves `inference_gap` for an estimate whose interval is incomplete.
