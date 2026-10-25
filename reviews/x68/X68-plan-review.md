# X68 plan review (rev 1)

Reviewer: Opus medium, 2026-10-25. Subject: `X68-plan.md` rev 1 against cleverly-tmle main
`fa202b44`.

**Verdict: REVISE.** The inventory is nearly right and the orphan scheme works. But three page
designs would print an `experimental` label or a refusal where the plan promises `supported`, or
would state a false failure mode. The most serious is N7: `TimeToEvent(cluster=...)` is labelled
`experimental` at every cluster count, so the roadmap's named cluster-robust longitudinal variance
is not delivered as planned. The fixes are page-design changes. None needs new theory or a study.

## How this review checked

- Inventory: extracted every code cell of the ten notebooks under `docs/examples/` and searched
  them for each family's API names (`RiskRatio`, `ATC`, `ControlledDirectEffect`, `Stochastic`,
  `IPWMethod`, `stopping=`, `cluster=` and so on). Compared with the 32 rows of
  `docs/technical-reference/index.md:20-51`.
- Feasibility: ran short fits in `.venv` for each risky configuration and printed
  `estimate.support.label` and its reason. The probe scripts are in the session scratchpad
  (`t_point.py`, `t_point2.py`, `t_point3.py`, `t_cde.py`, `t_surv.py`, `t_long.py`, `t_long2.py`,
  `t_long3.py`, `t_rep3.py`). Each result below cites the support row the library named.
- Orphan scheme: built a scratch Sphinx project with myst-nb 1.4.0 and Sphinx 8.2.3 under `-W`,
  one notebook with top-level metadata `"orphan": true` and one without.

## Support-label probe results

Each row is one fit on compact data with explicit linear or logistic learners. "in" is in sample,
"xf" is cross-fitted.

| page | configuration | in | xf | row or refusal |
| --- | --- | --- | --- | --- |
| N1 | `NaturalCourseMean`, PAR, PAF, `RiskRatio`, `OddsRatio`, binary outcome | supported | supported | T01.binary, T02.binary |
| N1 | `ControlledDirectEffect`, continuous outcome, complete (`make_cde`) | experimental | refused without `q_bounds` | nearest T01.continuous |
| N1 | `ControlledDirectEffect`, binary outcome and intermediate, complete | experimental | experimental | "differing on missing" |
| N1 | `ControlledDirectEffect`, binary, outcomes MAR with `missingness=` | supported | refused (`CapabilityError`, no stacked CDE contract) | T30 |
| N2 | `TMLEMethod`, `PointTreatment(treatment_probabilities={0: "p0", 1: "p1"})` | supported | supported | T31, T32 |
| N2 | `DRTMLEMethod`, declared mechanism, `guard=()`, `("Q",)`, `("g",)`, `("Q", "g")` | supported | experimental | D06.none, D06.q, D06.g, D06.qg |
| N2 | `DRTMLEMethod`, default guards, classifier outcome learner | refused: needs a regressor as `reduced_outcome_learner=` | same | |
| N2 | `AdaptiveIPTWMethod`, declared mechanism | experimental | supported | AI.known_arms.targeted |
| N2 | `AdaptiveIPTWMethod`, estimated mechanism | `.ci` raises `CapabilityError` | same | `estimated_mechanism_plugin` |
| N2 | `ModelSpec(outcome_by_arm=True)` | experimental | experimental | `_option_support.py:88-98` |
| N2 | `Targeting(step_bound=0.5, iterate="best")` | supported | | T01.binary |
| N3 | `LearnedRuleValue`, `CrossFitting(n_folds=5, fold_evaluation=True)` | | supported | T24 |
| N3 | `Stochastic(..., density_kind="known")` in `RegimeContrast` | supported | experimental | T20 |
| N4 | `Incremental({"high": 2, "low": 0.5})`, three levels, continuous outcome | supported | supported | T35.in_sample, T35.cross_fitted |
| N4 | the same, binary outcome | experimental | experimental | "differing on outcome" |
| N4 | `JointPolicy` over two continuous doses, `ratio="classifier"` | supported | experimental | T33.classifier |
| N5 | `LTMLE`, `Repeated`, binary nodes | supported | experimental | G27 |
| N5 | `SDR`, `Repeated`, binary nodes | supported | supported | G38.in_sample, G38.cross_fitted |
| N5 | `IPSI`, `Repeated`, binary nodes | supported | supported | G37.in_sample, G37.cross_fitted |
| N5 | `LTMLE` and `SDR`, `Repeated`, three-level nodes | experimental | experimental | "differing on treatment" |
| N5 | `IPWMethod`, `Repeated` | refused (X71) | refused | `CapabilityError` |
| N6 | `ParametricGFormula`, two binary nodes (`make_longitudinal`) | experimental | | nearest G01 |
| N6 | `ParametricGFormula`, three binary nodes, Gaussian GLM outcome, complete | supported | | G29.g2_g5 |
| N6 | `StructuralNestedMean`, binary outcome | | experimental | "differing on outcome" |
| N6 | `StructuralNestedMean`, three binary nodes, continuous complete outcome, GLM | | supported | G42.three_nodes |
| N6 | longitudinal `MSMProjection`, two nodes, censoring | supported | supported | G19, G20 |
| N7 | `TimeToEvent`, no cluster | supported | experimental | G14.continuous_time |
| N7 | `TimeToEvent(cluster="id")`, 40 or 50 clusters | experimental | experimental | "differing on dependence" |
| extra | `LongitudinalTreatment(cluster="id")`, end of study, 100 clusters | experimental | supported | G05.cross_fitted |
| extra | the same, 25 clusters | experimental | supported, `reference_df` 23 | G07 |

## Findings

### BLOCKER

**B1. N7 cannot deliver the cluster-robust longitudinal variance as planned** (plan:235,
plan:238-243). The roadmap asks for `cluster=` on `LongitudinalTreatment`
(`docs/roadmap.md:779`). N7 uses `TimeToEvent(cluster=...)`, a different design class, and every
clustered `TimeToEvent` fit reads `experimental`, in sample and cross-fitted, at 40 and 50
clusters. No registered study covers a clustered held-treatment survival fit. The plan's team-count
rule is also wrong for a time design. The point rule (3 to 9 clusters experimental) does not
transfer. For a longitudinal fit, 3 to 19 clusters take `"few_cluster_plugin"` and report no Wald
interval, 20 to 39 use a t reference with J minus 2 degrees of freedom, and bands need 40 or more
(`docs/technical-reference/longitudinal-tmle.md:1713`, `:1743`;
`docs/technical-reference/inference.md:316-322`). A plain `TimeToEvent` fit is supported only in
sample (G14).

Change: split the cluster lesson from the survival lesson. Keep N7's arm risks over a time grid
unclustered and in sample. Show `cluster=` on a `LongitudinalTreatment` end-of-study design,
cross-fitted, with at least 40 teams (normal reference, bands available) or 20 to 39 teams with
the t reference read in plain words. Two decisions with an end-of-study binary outcome match
G05.cross_fitted and G07, which my probe confirms. That design can live in N7 as a second analysis
(for example the discharge offer and a day-30 follow-up call, with readmission by day 90 as the
end-of-study outcome), or in N5 or N6 if their law is two-node end-of-study. Record the choice in
the inventory row "extra". Fix the team-count sentence to the longitudinal rule.

**B2. N1's controlled direct effect is not identified as posed, and its supported configuration
is narrower than the plan assumes** (plan:90-92, plan:98, plan:104-108). The question holds
"completed both navigator contacts" fixed. The comparison arm has no access to navigation
(`docs/examples/index.md`, design table, "comparison"), so completed contacts are impossible
without the offer. Then P(Z = 1 | A = 0, W) = 0 and the controlled direct effect at Z = 1 fails
positivity. Separately, the only supported controlled-direct-effect configuration is T30: a binary
outcome, a binary intermediate, outcomes missing at random with a declared `missingness=` column,
fitted in sample. The complete-data fit reads `experimental` and the cross-fitted fit with missing
outcomes is refused. `make_cde` has a continuous complete outcome, so it reads `experimental`.

Change: ask a question that every arm can reach. Two options keep the program: the effect of the
offer with no completed contact (Z = 0), which reads as "what the bedside plan alone does", or an
intermediate both arms can have (for example a primary-care visit within 7 days). Build the law
with unreturned surveys under missing at random, a binary top-box outcome and a binary
intermediate, and fit in sample. State positivity for the intermediate in plain words beside the
added exchangeability condition. Also fix plan:283, which says the controlled direct effect has no
study. It has one, `method-evidence/controlled-direct-effect-tmle.md`, comparator-backed against R
`tmle` 2.1.1, binary intermediate, MAR outcomes, in sample.

**B3. N2's failure mode states a false claim** (plan:132-134). "Estimating the assignment
probabilities when the pilot recorded them" is not a failure in general. The point-treatment
reference says that maximum likelihood in a parametric model that contains g0 gives a smaller true
variance when the outcome model is wrong, with a conservative reported standard error
(`docs/technical-reference/point-treatment-tmle.md:1070-1078`, Moore and van der Laan 2009). A wrong
treatment model with a correct outcome model also stays consistent. The failure the reference names
is a flexible treatment learner with an outcome regression that can be wrong. A demonstration
"fitting a wrong treatment model and comparing" would show little unless the outcome model is
wrong too, and an `AdaptiveIPTWMethod` fit with an estimated mechanism raises on `.ci`, which
would put a refusal on the page.

Change: state the failure mode as "replacing the recorded chances with a fitted model when both
the treatment model and the outcome model can be wrong". Show it with a deliberately misspecified
treatment model and a deliberately misspecified outcome model on TMLE only. State what the
declared chances buy in the reference's terms: an interval that holds for any outcome model. Do not
claim they always give a narrower interval. Rewrite the "What does knowing the chances buy?"
answer the same way.

### MAJOR

**M1. N5 parts would print a refusal or `experimental`** (plan:186-197). `IPWMethod` refuses a
`Repeated` outcome (X71), so the "weighting-only comparison" row cannot run on the weekly curve.
`LTMLE` with `Repeated` is supported in sample only (G27). Three-level offer nodes make both
`LTMLE` and `SDR` with `Repeated` read `experimental`, not only `IPSI`. A long panel takes one
outcome column (`docs/user-guide/longitudinal.md:225`), so the offers generator's `LongPanel`
layout cannot carry a weekly outcome. Change: use a binary weekly offer (sent or not) in a wide
layout for the whole page. Fit `LTMLE` in sample, `SDR` and `IPSI` cross-fitted or in sample.
Move family 18's IPW to an end-of-study fit, either on this page's final week as a separate
end-of-study design or on N6's law, after a label probe against the sequential-baselines rows
(`G28.*`, laws `D2` and `G`, `method-evidence/sequential-baselines.md`). On `make_longitudinal`
my IPW probe read `experimental`, so the law has to match a G28 row.

**M2. N5's failure mode misreads the estimator** (plan:201-202). The repeated-outcome fit is, by
construction, the end-of-study fit of the panel truncated after each week, with the earlier
outcomes in the history (`docs/technical-reference/longitudinal-tmle.md:330-341`). So "reading
each week's outcome as a separate study" describes the method itself, and summing weekly means is
a valid estimate of expected total orders. Change: name the real mistakes. One is fitting each
week while leaving earlier orders out of the history that later offers respond to. The other is
adding week-by-week intervals as if the weeks were independent, when the fit reports a joint curve
and band (`longitudinal-tmle.md:347`).

**M3. N6 is not feasible on the retailer law** (plan:204-222). The parametric g-formula is
supported only in sample with `GLM` learners at three binary nodes (G29.g1 binary outcome with
censoring, G29.g2_g5 continuous complete outcome), or continuous doses (G29.g4). The structural
nested mean model is supported only cross-fitted with `GLM` nuisances, a continuous outcome and
complete data (`_support_rows.py:3463-3532`), and it refuses censoring. The retailer law has
three-level offers, a binary outcome and dropout, so the g-formula reads `experimental` and the
SNMM refuses. A two-node law also reads `experimental` for the g-formula. Change: fix one law now:
three binary decisions, a continuous outcome, no dropout, from the health program or a synthetic
law. My probe on such a law reads `supported` for `ParametricGFormula` (G29.g2_g5, with
`GLM(family="gaussian")` for the outcome), `StructuralNestedMean` (G42.three_nodes, `n_folds=5`)
and the longitudinal `MSMProjection` (G19 and G20 on two nodes; probe the three-node version).
Remove "retailer or" from the heading.

**M4. N2's per-fit splitting is not stated, and family 31 has a supported option the plan
skips** (plan:117-138, plan:247-249, plan:385). A declared-mechanism `DRTMLEMethod` is supported in
sample only (D06), and needs a regressor as `reduced_outcome_learner=` when the outcome learner is
a classifier. A declared-mechanism `AdaptiveIPTWMethod` is supported cross-fitted only. TMLE is
supported both ways. So "the page shows that agreement" needs TMLE fitted twice, or a sentence on
why the fits differ in splitting. For family 31, all four options the plan names are
`experimental` (`src/cleverly/estimators/_option_support.py:1-23`), but `step_bound=` with
`iterate="best"` keeps the support under `stopping="relative"` and printed `supported` (T01.binary).
The matrix row names "stopping rules, step bound and best iterate" (`index.md:50`). Change: show
family 31 with `Targeting(step_bound=..., iterate="best")` where a fit needs a bounded step, and
drop `outcome_by_arm=` from the newcomer page. That resolves Q3 under the plan's own rule 3.2 that
the main estimate is supported wherever a supported configuration answers.

**M5. N3 and N4 need their splitting and outcome fixed in the plan** (plan:144-175). `Stochastic`
with a known density is supported in sample only (T20). Categorical `Incremental` is supported
only with a continuous outcome (T35); a binary top-box outcome reads `experimental`. A vector
policy is supported in sample only (T33); my density-route probe with a poorly chosen density
learner returned an interval of plus or minus 7,900, so name the route (`ratio="classifier"` was
well behaved) and its learner. N4's law can reuse the three-schedule continuous-score law of
`msm-projections` (`make_multi_arm`). For the vector part, make the law carry a nonzero
interaction, so the failure mode "adding the two one-component effects" is visible.

**M6. N3's naive-value demonstration must not print `supported` on a false declaration**
(plan:156-157). The natural way to show "a rule judged on the rows that chose it" is a `Rule` with
`rule_kind="known"` built from a full-sample fit. The library accepts that false declaration and
labels the fit by configuration (`docs/user-guide/estimands.md:155-160`). Change: compute the naive
in-sample value outside `cleverly` as a plain average of the full-sample predictions under the
learned rule, and say in one sentence why it has no valid interval. Also, the learned-rule fit
reads `unavailable` for `refute` and every sensitivity analysis (`estimands.md:238-240`). Say in
the page plan that "try to break the result" and "what if a confounder is missing" run on the
lottery fit only, with the one-sentence limit for the rule.

**M7. The conflict scheme does not prevent conflicts in shared files** (plan:292-295,
plan:301-303). Alphabetical insertion into `EXPECTED_REFIT_CELLS`
(`tests/unit/test_documentation_runtime.py:783-804`) puts `randomized-pilot` and
`schedules-and-intensity` in the same gap (after `point-treatment-tmle`), and `treatment-rules`
and `weekly-outcomes` in the same gap (after `survey-nonresponse`). Git conflicts on two insertions
at one point. That file is also on the shared-infrastructure list that page owners must not edit
(`docs/development/example-notebooks.md`, "Own one notebook"). The sorted imports and `__all__` of
`src/cleverly/datasets/__init__.py` and the table of `docs/api/datasets.md` collide the same way
when two pages add generators. Change: before the page threads start, have this thread land one
prep PR that moves each notebook's refit-cell pin into its own `tests/unit/tutorial_semantics/`
module (for example a `REFIT_CELLS` constant read by the pin test). The package docstring
already gives that reason for a module per tutorial. For datasets, require each page PR to merge
main and rerun ruff and `python -m tests.prose --update` just before it merges, as "Own one
notebook" asks. Name the order of generator PRs if two pages add one. The orphan flag itself is
sound: in a scratch `-W` build with myst-nb 1.4.0, a notebook with top-level metadata
`"orphan": true` built clean and one without it warned `toc.not_included`. No repository test
gates notebook metadata keys. Keep the local `nox -s docs` check, and drop the `:hidden:` toctree
fallback, which would itself conflict in `index.md`.

### MINOR

**m1. Inventory row 2 is wrong about ATC** (plan:39). No code cell fits `ATC`. The only hit in
`cross-fitting.ipynb` is a comment ("ATT/ATC, fluctuation, and (Levy) record settings you need not
change", notebook line 442). The family stays covered by the twins ATT under the plan's own rule.
Change the cell to "twins (ATT); ATC: none" and decide whether a page adds `ATC`. Every other row
I checked matches the code cells.

**m2. The count sentence does not add up** (plan:72). The table marks 11 rows "covered" and 5
rows partly covered (1, 3, 5, 15, 18). Under the plan's rule that one page showing a family covers
it, 16 families are covered and 16 are not (4, 7, 8, 10, 13, 14, 17, 19, 20, 22, 23, 25, 26, 28,
29, 31), plus the cluster variance. Restate it that way, and list the partial rows that pages
extend.

**m3. The learned-rule numbers are misquoted** (plan:154-155). The boundary coverages are 0.8938
and 0.8948, both from one study (`learned-rule-cvtmle-boundary`). The second study
(`learned-rule-cvtmle`) gives 0.9465 and 0.9413 at two laws that meet the conditions, with the
declared logistic outcome learner (`docs/user-guide/estimands.md:186-195`). Quote them so, and use
that learner class and n of at least 2,000 on the page.

**m4. The SDR reading needs the right study** (plan:199-201). The heavy-ratio shortfall is the
`mtp-boundaries` cell `p4_sdr` on a continuous policy, where LTMLE also reads 0.957
(`longitudinal-tmle.md:1884-1890`). The X4 diagnostic shows SDR and LTMLE equally short on the
same draws. For N5's repeated binary law, the relevant limit is in `repeated-outcome-sdr.md:406`:
the in-sample interval runs below nominal at n = 2,000, and the gated in-sample cells use
n = 32,000. Quote that, prefer cross-fitted SDR (G38.cross_fitted), and do not imply SDR is
generally worse than LTMLE. Rule 3.2's "n at or above the study's smallest rung" would otherwise
demand 32,000 rows for in-sample SDR.

**m5. The g-formula reading should say what the wrong-model fit prints** (plan:216-218). The
Monte Carlo statement is accurate (`docs/user-guide/longitudinal.md:933-937`). With common random
numbers the contrast's Monte Carlo share was about 1e-33 in my probe, so read the share on the
levels. A deliberately wrong model still prints `supported`, because labels read the
configuration, not the law. Say that in the reading.

**m6. The SNMM comparison can be direct** (plan:218-220). `StructuralNestedMean` reports
`ey_regimen` and `ate_regimen` for static plans, derived from the blips and `ey_reference`, and
`check_model()` refits LTMLE on the same rows and folds (`docs/user-guide/longitudinal.md:861-881`).
Compare those keys, and use `check_model()` as the page's check of the model. A blip feature that
reads a time-varying covariate reports blips only and refuses levels (G42.covariate_feature), so
"given the history" should mean baseline features and earlier treatments unless the page drops the
level comparison.

**m7. N1 should name both PAR references** (plan:104-108). PAR is E(Y) minus E(Y under a0)
(`point-treatment-tmle.md:85-90`). "How much better if everyone got the offer" is minus PAR at
reference 1. "What current practice already achieves" is PAR at reference 0. Fix both in the page
plan.

**m8. Runtime budget for the slow tier.** Seven pages at up to 5 minutes of refit cells join one
CI job with a 45-minute limit (`example-notebooks.md:214`). Set a per-page refit budget (about 2
minutes) or record the expected total.

**m9. The 2,600-word budget is a shared-file edit** (plan:83-85). `BUDGETS` in
`scripts/render_for_reader_review.py:32-36` names each page. A page that takes 2,600 words passes
`--budget` in its review record instead, or the prep PR of M7 adds the entries.

**m10. X89 sequencing needs two concrete steps** (plan:338-349, plan:353-357, plan:362-368). X89
T6 owns `docs/` and notebooks and re-executes "every notebook whose printed output changed"
(`X89-plan.md:374`). Its plan predates the X68 pages, and the execution stamp does not detect a
library change, so a page merged before T6 can keep a stale summary with no gate failing. Send the
X89 thread the stems of the merged X68 pages so T6 includes them, and ask T6 not to run its
hand-built-print replacement on an X68 page without telling that page's owner. Start item U after
both T6 and N1 to N7 have merged. Today's start condition lets U run before T6. With that change,
item U covers the roadmap's update task: execution, warning scan, and a claim diff from each
notebook's recorded commit.

**m11. Acceptance is missing three checks** (plan:370-377). Add: each new page's main estimate
prints `supported`, or its review record names the family with no supported configuration and the
probe that showed it; the label probe for every part of a page runs in the plan step of each page
thread, before the law is built, as section 2.4 already asks for N4 only; and the slow-tier total
of m8.

## Answers to the six questions

1. Inventory: correct except row 2 (m1) and the count sentence (m2). No family is missing from
   the 32. Family 31 has a supported option the plan does not use (M4).
2. Grouping and questions: the seven questions are sound for the reader except N1's controlled
   direct effect (B2) and N7's cluster lesson (B1). Feasible on supported configurations only after
   B1, B2, M1, M3, M4 and M5. The table above gives a supported alternative for each.
3. Statistical readings: the DR-TMLE framing in 2.2 matches `dr-tmle/index.md:97-99`. The N2
   failure mode is false (B3). The learned-rule numbers are misquoted (m3). The SDR reading cites a
   different law's cell (m4). The g-formula Monte Carlo reading is accurate (m5). The SNMM reading
   can be direct (m6). The team-count rule is wrong for a time design (B1).
4. Conflicts: the orphan flag works with myst-nb 1.4.0 under `-W`. `EXPECTED_REFIT_CELLS`, the
   datasets `__init__`, `docs/api/datasets.md` and the prose ledger conflict as planned (M7). Edits
   to shared technical-reference pages are safe if each PR edits only its family's own section and
   no shared header or footer. Say so in 3.7.
5. X89: sound in outline. It needs a message to the X89 thread and a later start for U (m10).
6. Acceptance: add the label, probe and runtime checks of m11.

## Re-review (rev 2)

Reviewer: Opus medium, 2026-10-25. Subject: `X68-plan.md` rev 2. New probes:
`r2_cde.py`, `r2_ipw.py`, `r2_msm.py` in the session scratchpad.

**Verdict: APPROVE WITH CHANGES.** Rev 2 resolves B2, B3, M1, M2, M4 to M6 and every minor
correctly. B1 and M7 are resolved in design but need one fix each (R2 and R5). M3 is resolved for
the g-formula and the SNMM only. In my probes the two parts rev 2 added to N6, `IPWMethod` and the
longitudinal `MSMProjection`, both read `experimental` on N6's law (R1). Every change below stays
inside one section and needs no new theory or study.

### Status of each first-round finding

| finding | status in rev 2 |
| --- | --- |
| B1 | resolved in design. The probe shows the two-decision fit needs declared dropout (R2) |
| B2 | resolved. T30 holds at Z = 0, and the registered study reads exactly that level. One estimator-side issue remains (R3) |
| B3 | resolved. Lines 153-158 and 168-172 match `point-treatment-tmle.md:1070-1078`. One clarification (R6) |
| M1, M2 | resolved. One wording point on the outcome (R7) |
| M3 | resolved for the g-formula and the SNMM. Not resolved for the IPW and longitudinal MSM parts (R1) |
| M4, M5, M6 | resolved |
| M7 | resolved for the refit pins. The word-budget half of P0 is unsound as written (R5). The generator merge order is too strict (R8) |
| m1 to m11 | resolved |

### New findings

**R1 (MAJOR). Two of N6's four parts read `experimental` on N6's law** (plan:272-273, plan:56,
plan:59). I probed a three-binary-decision law with a continuous outcome, and with and without
dropout.

| fit | complete data | with dropout |
| --- | --- | --- |
| `IPWMethod` (Hajek and Horvitz-Thompson), `GLM` mechanisms, no `q_bounds` | experimental, "differing on outcome, missing" | experimental, "differing on outcome" |
| `IPWMethod`, `q_bounds` declared | experimental, "differing on missing" | supported, G28.g.ipw.hajek and G28.g.ipw.horvitz_thompson |
| sequential g-computation, `GLM`, `q_bounds` | experimental | supported, G28.g.gcomp |
| `ParametricGFormula`, Gaussian `GLM` outcome | supported, G29.g2_g5 | experimental, nearest G29.g1 "differing on outcome" |
| longitudinal `MSMProjection`, three nodes, in sample or cross-fitted | experimental | not covered: the rows key on two nodes |

Complete data with censoring columns that are all 1 still reads "differing on missing". So no G28
row fits N6's law. G28.g needs three binary nodes, a bounded outcome with declared `q_bounds`, and
dropout (`_support_rows.py:2987-3016`). The parametric g-formula with a continuous outcome and the
SNMM both need complete data, and the SNMM refuses censoring. One law cannot carry all four parts.
The longitudinal MSM rows G19 and G20 key on two binary nodes, a binary outcome and dropout. My
two-node probe read `supported` (G20) without clusters and `experimental` with `cluster=`. A
`Repeated` MSM read `experimental` too.

Change, for IPW: give N6 a second analysis, "the same plans when patients leave follow-up". Use
the same three-decision process with dropout and a bounded score with `q_bounds` declared at its
known range. Fit `IPWMethod` there beside sequential g-computation (both G28.g), as the
weighting-versus-regression comparison, and take the 2,600-word budget. The other choice is to drop
IPW from X68. Family 18 is already covered by the sequential-offers g-computation, under the plan's
own rule (plan:37-38). I recommend the second analysis, because no page shows weighting over time.

Change, for the longitudinal MSM: drop it from N6 and record "longitudinal projection: none; the
family is covered by msm-projections" in inventory row 15. The alternative is a "Go deeper" cell
on a two-decision, binary-outcome law with dropout and no clusters, `make_longitudinal`-shaped,
which reads G19 and G20. N7's second analysis cannot host it, because a clustered MSM reads
`experimental`. Fix rows 15 and 18 of the inventory and the N6 table to match.

**R2 (MAJOR). N7's clustered two-decision fit needs dropout** (plan:298, plan:309-311). On a
40-team `make_longitudinal` law, the cross-fitted clustered fit read `supported` (G05.cross_fitted)
with censoring declared. The same law with `censoring=False` read `experimental`, because G05 keys
on the default missing axis, censoring. Change: the second analysis's law includes loss to
follow-up with `censoring=[...]` and a learned censoring model. That also suits the question,
because N7's first part already has patients leaving follow-up. Two design points also need fixing
in 2.7. A readmission before the day-30 call must enter the second node's history, for example as
a time-varying covariate, while every patient still has the call decision. And the page must say
how death before day 90 counts: either the law has no deaths, or a composite strategy counts death
as the bad outcome. Otherwise the second analysis repeats the mistake the longitudinal-survival page
warns about.

**R3 (MAJOR). With Z = 0 by construction in the comparison arm, the N1 fit prints a positivity
warning** (plan:113-121). T30 holds at Z = 0: three probes with P(Z = 0 | A = 1) near 0.35, 0.10
and 0.03 all read `supported` (T30). The registered study reads that level ("intervention sets the
intermediate to zero", `controlled-direct-effect-tmle.md:19-22`). Positivity for Z = 0 among the
offered is plausible for a navigation program, where many offered patients complete no contact.
The page should still say that this group is selected, so the exchangeability condition for the
intermediate carries the weight.

But a law where no comparison-arm patient can complete a contact makes every fit emit
`PositivityWarning: 50.0% of estimated P(Z = 1 | A, W) values fall below the nuisance bound 0.01`.
The warning is about the level Z = 1, which this estimand does not divide by. The bound also clips
the true P(Z = 0 | A = 0, W) = 1 to 0.99. The stored warning would fail item U's warning scan
(plan:416), and a newcomer would need it explained. The study law draws the intermediate at random
in both arms, so a law with structural zeros also lies outside what the study measured. Change:
make the intermediate both arms can reach (for example a primary-care visit within 7 days) the
default rather than the fallback. Keep the Z = 0 framing only if a probe on the page's law shows no
warning. Also add the "How we know" gap sentence: the study supplies exact nuisance predictions to
both implementations (`controlled-direct-effect-tmle.md:6`), so it does not cover learned nuisances.

**R4 (MINOR). P0's refit-pin move is sound with the current code.** `test_the_derived_refit_cells_are_the_reviewed_ones`
(`tests/unit/test_documentation_runtime.py:807-815`) derives the pins over `TUTORIALS`, and
`tests.unit.tutorial_semantics.callback_module(stem)` already resolves each module. So the test
can compare `refit_cells(path)` with `callback_module(stem).REFIT_CELLS` per stem. Twins is in
`NOT_TUTORIALS` and needs no constant. `EXPECTED_REFIT_CELLS` has no other reader. Three details
belong in P0. First, a missing `REFIT_CELLS` should fail the test rather than default to empty, so
a new page cannot skip the pin. Second, update `docs/development/example-notebooks.md:51` and `:62`,
which name `EXPECTED_REFIT_CELLS`, and refresh the prose ledger for that edit. Third, add
`REFIT_CELLS` to the convention paragraph of the package docstring.

**R5 (MAJOR). The word-budget half of P0 couples a standalone script to the test tree**
(plan:426). `scripts/render_for_reader_review.py` imports nothing from the repository (lines
17-26). It also measures Markdown pages, which have no callback module. Reading a `WORD_BUDGET`
from `tests/unit/tutorial_semantics/` would make the script depend on `tests` being importable
from `scripts/`, and would give Markdown pages no place for a budget. The script already takes
`--budget` (line 511), and `BUDGETS` has no test reader. Change: drop the budget move from P0. A
page that takes 2,600 words records `--budget 2600` and its reason in its review record. Change the
text at plan:86 to match.

**R6 (MINOR). N2's failure-mode fits must share the outcome model** (plan:168-171). Say that the
recorded-chances fit uses the same deliberately misspecified outcome model as the fitted-chances
fit. Then the comparison isolates the treatment model, and the page shows that the recorded chances
keep the interval valid with a wrong outcome model.

**R7 (MINOR). N5's weekly outcome should be binary** (plan:229-243). G27, G37 and G38 key on a
binary repeated outcome, the default of `make_longitudinal_repeated`. "Counts full-price orders"
reads as a count. A count is a continuous repeated outcome, and the SDR row for that (G38.continuous)
needs `q_bounds` and was calibrated only at n = 32,000. State the weekly outcome as "placed a
full-price order that week", and read the curve as the share of customers ordering.

**R8 (MINOR). The generator merge order should not be binding** (plan:365-366). The page threads
start N1, N2, N5 and N7 first and N6 later, so a fixed order "N1, N5, N6, N7" could hold N7
behind N6. Keep the rule that each PR brings in main and resolves its one-line additions before it
merges, and drop the fixed order.

**R9 (MINOR). Small text fixes.** Plan:89 says every configuration below printed `supported` in
the probe. After R1 that holds only once N6's table changes. Plan:272's note "the thread probes the
three-node version" is settled: it reads `experimental`. 2.4's "the page shows the support check for
the joint shifted values" should name the call. Declared `treatment_support=` refuses unsupported
values before any learner (`point-treatment-tmle.md:1478`), and the thread should confirm that
`check_policy_support` accepts a `JointPolicy` before the prose relies on it.
