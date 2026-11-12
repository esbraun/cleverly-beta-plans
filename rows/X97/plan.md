# X97 part B: plan for the paired risk comparison of two external CATE scores

Status: **rev 2.2**, 2026-11-12 (decisions on `rows/X97/design-review.md`, the design review of
the `score-assessment` declaration; section "Rev 2.2"). Rev 2 remediated `rows/X97/plan-review.md`;
rev 1 was commit `8b38e84`. Code base cleverly-tmle main `f22208d8`; every `file:line` below is at
that commit unless it names the X97 branch (`claude/project-thread-guuuq5`, at `8fb90bd` when rev
2.2 was written).
X97 is part B only: Eric dropped part C on 2026-11-11 at 23:48Z (section 9).

Decisions taken before this plan, not reopened: Eric chose option C of the causaltune review
(2026-11-11), and after the source read dropped its part C, so X97 is (B), the paired risk
comparison of two external scores. No causaltune metric (energy distance, CODEC, Frobenius, BITE,
policy_risk) is adopted. TMLE first (`guide/science.md`), with the one-step only as an auxiliary.
B ships as one cleverly-tmle PR.

## Rev 2.2

The design review of the declared `score-assessment` study (`rows/X97/design-review.md`, at
`8fb90bd`; verdict "queue after fixes": 2 blockers, 4 should-fix, 2 nits) found one thing the
design left out. Both blockers come from it. Section 2.6 names the second-order term
$O((c_n-c_0)^2)$ that estimating the log-ratio best constant adds, but the design never priced it.
The reviewer's probes (`p2`, `p4`, `p5`, `p6`) measure it two ways, with the law's own nuisances
and no learner:

- a positive bias of the single-score log-ratio risk differences, 0.160 SD at $n=2{,}000$ and
  0.119 SD at $n=4{,}000$ (analytic 0.167 and 0.123);
- an SE ratio above 1 for the same rows: 1.027 (S) and 1.013 (SB) at $n=2{,}000$, from 40,000
  oracle draws, $\pm0.004$.

The paired log-ratio row does not have the term, because $c$ cancels (bias 0.002 SD, SE ratio
1.0007). The difference scale has the analogous $(\widehat{\mathrm{ATE}}-\mathrm{ATE})^2$ term, but
it is small: 0.04 to 0.05 SD. The term is large on these rows because S is close to the best
constant, so the row's first-order spread is small (SD $1.6\times10^{-3}$) next to an $O(1/n)$
term that does not depend on the score ($2.6\times10^{-4}$ at $n=2{,}000$).

The implementer applies these decisions in a new declaration commit. This plan does not edit
cleverly-tmle.

### Point 1: keep the estimator, and price the term

**Decision: keep the TMLE substitution estimator and the target $R_L(s)-R_L(c)$. Price the
predicted bias and SE ratio before the run.** I weighed two other options.

- *Target the constant jointly.* The constant is already targeted: the arm-mean columns $(1,0)$
  and $(0,1)$ are in the span (2.4), so $c_n=\log(P_n\bar Q^*_t/P_n\bar Q^*_r)$ is the TMLE of
  $c_0$. The term is not a nuisance remainder. It is the curvature of the target in $c$: the
  plug-in of a minimum, $R_n(c_n)\le R_n(c_0)$, sits below the true minimum by about
  $\operatorname{Var}(R_n'(c_0))/(2R''(c_0))$. The reviewer's oracle draws show it at the true
  $\bar Q$ and $g$, where no targeting is needed. No choice of fluctuation removes it.
- *Report the log-ratio comparison without the best-constant term.* For two scores, that report
  already exists: the paired row, $R_L(s_1)-R_L(s_2)$, which is unaffected. The single-score
  risk difference against the best constant is the shipped parameter. It is the one number that
  says whether a score beats having no heterogeneity at all, and the KL reading of 2.1 rests on
  it. Removing it, or removing its gated rows, because the theory predicts a finite-sample term
  would drop cells to avoid a red. `guide/studies.md` ("Red cells") counts that as gaming.
- *A second-order correction*, subtracting a plug-in estimate of
  $R''(c_n)\widehat{\operatorname{Var}}(c_n)/2$, is also rejected. The corrected value is no
  longer a functional of $\bar Q^*$, which loses merits 1 and 3 of 2.4. Coverage is already
  nominal at the oracle (0.955 and 0.952 in `p4`), so the correction would buy about 3% of MSE
  and nothing in coverage. And for coherence the difference scale's $\widehat{\mathrm{ATE}}^2$
  would need the same correction.

An SE ratio above 1 means the reported SE is conservative, not too small. The interval keeps its
coverage. So the term is a finite-sample property of a sound estimator. It is not a defect, and
it is priced as one would price any known finite-sample property.

### Point 2: one n per study record

The rule "a study record holds one n for all rows" (`guide/studies.md`, "Sizing", line 89) does
not match the harness. `StudyRecord.n` is "the sample size of every scenario that `scenario_n`
does not name" (`tests/studies/evidence/registry.py:135-136, 149`), and nine study modules
set `scenario_n` (for example `tests/studies/canonical_long_horizon_ltmle.py:335`). Property
groups declare their own `n` in every gated study: this study already runs its DR groups at
4,000 beside groups at 2,000, and `conditional-projection` runs 1,000 and 4,000.
`docs/development/method-benchmarking.md` asks a record to register "the sample size"
(`:449`, `:684`) and does not forbid per-group sizes. So the rule can only bind the record's own
`n`, the primary's size. The primary stays `paired_2k` at 2,000. A property group at another n
is allowed. I recommend rewording the guide line to "A study record's `n` is its primary's size;
`scenario_n` and property groups declare their own." The plans owner decides; this plan does not
edit the guide.

### Point 3: pricing, not buying

Each remedy below is fixed before any run, from theory and from pilot draws on their own stream.
None moves a margin, the law, a learner, a seed or a band after a verdict. Each one makes a gated
cell test the claim it states, at the design point where the theory places it. A design that
expects a predicted, non-defect term to fail its gate is the badly sized design, and pricing it
corrects that. Buying a pass would mean changing replications, margins or cells after seeing a
red, or choosing them to hide an excess the theory does not explain. Two rules below guard
against that:

- the pilot's excess must agree with the theory before any n changes (B2, step 3);
- the red-cell route of S4 needs the excess to match an independent prediction in both sign and
  size.

### Decisions by finding

| id | finding | decision | changes the declaration | sections |
| --- | --- | --- | --- | --- |
| B1 | the log-ratio DR bias rows are priced at zero bias; the predicted bias is about 0.12 SD | **adopted.** Every positive bias row, on both scales, is priced at its theory bias: the analytic second-order term at the design's nuisance limits (the formula of `p2_bias.py`, with the $g$ projection of `p6`). A first-principles oracle simulation checks it (below). The design test asserts a pass probability of at least 0.99 per row. $R_{\mathrm{BIAS}}$ for both DR groups becomes the smallest multiple of 400 that meets this, about 1,600 by my arithmetic: 0.996 and 0.998 for the two log-ratio rows, where 1,000 gives 0.941 and 0.963. The reviewer's 2,000 also passes; the rule, not a copied number, sets R | yes | 5.1 |
| B2 | the calibration sizing pools the log-ratio rd rows with cells they are not exchangeable with | **adopted, with a declared n rule.** (1) The pilot of every calibration group goes to 2,400 draws, not only the log-ratio groups (S3). (2) The three log-ratio rd rows (`single_crr_2k` S, `paired_crr_2k` S and SB) form their own pool group in `calibration_groups`. (3) $R_{\mathrm{CAL}}$ is recomputed by the arm-pooled rule: family pass at least 0.95, and each of the three rows at least 0.90. (4) A committed oracle reference is the declared finite-sample prediction (below). (5) The n rule, decided by the design test before the run: if the pilot's pooled S-rd ratio exceeds the oracle reference by more than its 99% interval, the excess is not the theory term, so the work stops and a paired oracle-against-fitted diagnosis runs on fresh seeds; n does not change to absorb it. If the pilot agrees with the reference but no R up to the cap meets the declared calibration rule (each row at least 0.90 and family at least 0.95; design re-review, deviation 1), `single_crr_2k` and `paired_crr_2k` move to $n=4{,}000$ in full, with a fresh 2,400-draw pilot and the oracle reference at 4,000, and $R_{\mathrm{CAL}}$ is recomputed. That roughly halves the oracle's predicted SE-ratio excess; the pilot's excess over the oracle (about 0.02) does not halve (design re-review R1), and the sizing prices it. Otherwise both stay at 2,000. Never widen the band | yes | 5.1, 3.4 |
| S1 | the declaration commit does not contain the retry its pilot used | **adopted.** The new declaration commit, made after every change in this table, is the declared commit. Its message and the `regenerate.py` docstring list what changed since `3c00484` and why: the retry (`8fb90bd`), the score test of S2, the 2,400-draw pilots, the separate pool group, $R_{\mathrm{CAL}}$ and $R_{\mathrm{BIAS}}$, the oracle reference, the n decision, and the red-cell route. `progress.md`, the runner brief and the method-evidence page name that commit | yes | 5.1, 7 |
| S2 | the retry is a data-adaptive submodel whose score equations hold only to a fixed tolerance | **adopted, with a different fix.** The scope is recorded in 2.4 and 2.6. The acceptance test becomes n-aware by judging the scores themselves, not by the reviewer's `min(1e-3, 0.05/sqrt(n))`. A reduced-span fit is accepted only if `out_of_span` is at most $10^{-3}$ **and** every original numerator's score equation, the dropped ones included, meets the library's `scaled_var` threshold, $\widehat{sd}_j/(\sqrt n\min(\log n,\dots))$ (`src/cleverly/fluctuation/_score.py:406-418`, through `rule_ratio_at(..., "scaled_var") <= 1`). Otherwise the fit refuses with the 2.4 `DataError`. Reason: the residual score of a dropped equation is exactly what enters the estimate's remainder. A threshold of order $\widehat{sd}/(\sqrt n\log n)$ makes it $o_P(n^{-1/2})$ in SE units at every n, so 2.6 holds for every reported fit. A geometric bound controls only a proxy, whose link to the SE runs through the law-dependent $\lVert\text{column}\rVert\lVert\text{residual}\rVert$. At $n=2{,}000$ the $10^{-3}$ bound already implies about 0.045 SE, under the score test's 0.13 SE, so no pilot fit should change. The implementer checks this and reruns the log-ratio pilot from replicate 0 if any fit changes. A reduced-span fit is stamped in the span record (`reduced`, the number of directions dropped) and reads `experimental` (3.4). `comparison.csv` publishes, ungated, each group's count of reduced-span fits and their coverage | yes (bytes of the log-ratio path; `score_assessment_properties.py`) | 2.4, 2.6, 3.4, 4, 5.1 |
| S3 | the committed pilot does not hold the `paired_2k` extension that progress cites | **adopted, wider.** The pilot CSV holds 2,400 draws (replicates 0 to 2,399 on `se_ratio_pilot`) for **every** calibration group. Extending only the groups that read high, as `paired_2k` was after its 1.059, pulls the pooled estimate toward 1 by regression to the mean and understates the heterogeneity. One pilot length removes that selection. Cost: about 1,600 more fits for each of the five groups not yet extended, roughly 0.3 CPU-h | yes | 5.1 |
| S4 | the red-cell reading has no route for a theory-predicted finite-sample term | **adopted, narrowly.** It is declared in the `regenerate.py` docstring before the run, and it applies only to single-score risk-difference rows (either scale), the rows that carry the term. A red bias row, or a red calibration row whose SE-ratio interval excludes 1, is finite-sample, not a defect suspect, only when all three hold: (a) the excess has the predicted sign (bias above 0, SE ratio above 1); (b) its 99% interval contains the declared prediction (the analytic bias, or the oracle SE ratio); (c) the diagnosis finds no defect. It then goes to `reporting` with an owner in the Red-cell owners table. Any other red is a defect suspect. The route extends the finite-sample rule of `guide/studies.md`, which requires the SE-ratio interval to contain 1. I recommend the guide adopt it in general; Eric decides | yes (`regenerate.py` docstring) | 5.1 |
| N1 | calibration rows on law H whose S is linear in $W_1$ cannot see the plug-in term | **adopted.** The method-evidence page says that the binary groups cover the plug-in term | no | 6 |
| N2 | the power cell is robust | no change | no | — |

**The oracle reference** (B1, B2, S4). A new script, `tests/studies/score_assessment_oracle.py`,
writes `tests/studies/score_assessment_oracle.csv` from its own named stream. For each
single-score log-ratio rd row (and, at $n=4{,}000$, the DR rows) it records the standardized
bias, the SE ratio and the coverage of the one-step at the law's own $\bar Q$ and $g$, from
40,000 draws. It is written from first principles, as `p4_oracle.py` is. It must not call the
library's `_one_step_estimates`, so that the prediction does not share code with the estimator it
judges. The design test reads the CSV, checks that the analytic bias lies inside its simulation
interval, and uses the reference in the n rule of B2 and in the route of S4. A 75-second
simulation does not belong in the fast tier, hence the committed CSV.

**Budget.** The declaration's measured cost was about 1.9 CPU-h. Rev 2.2 adds:

- the pilot extensions, about 0.3 CPU-h;
- the oracle reference, a few CPU-minutes;
- $R_{\mathrm{BIAS}}=1{,}600$, about +0.04 CPU-h;
- if the n rule moves the two log-ratio calibration groups to 4,000, roughly +1.5 CPU-h.

That makes about 2.3 to 3.8 CPU-h, inside the 8 CPU-h budget. Cost decided none of these points.

**What the implementer does beyond the reviewer's smallest fixes:**

- the pilot extension covers every calibration group, not only the log-ratio groups and
  `paired_2k` (S3);
- the retry's acceptance uses the `scaled_var` score test, not `min(1e-3, 0.05/sqrt(n))`, and
  reduced-span fits read `experimental` (S2);
- the oracle reference is first-principles code in a committed CSV, not a reuse of
  `_one_step_estimates` (B1, B2);
- $R_{\mathrm{BIAS}}$ comes from the 0.99 rule, not from the reviewer's 2,000 (B1);
- a pilot excess beyond the theory stops the work for a diagnosis instead of moving n (B2);
- the S4 route requires the predicted sign and size, and covers single-score rd rows only.

## Rev 2

Each finding of `rows/X97/plan-review.md` (0 blockers, 4 majors, 6 minors, 4 nits) and each
coordinator change, with its outcome and the sections it changed. The numbers new in rev 2 come
from an exact-law computation of the pooled fluctuation (cell sums, no sampling; the script was
scratch and is deleted, and T2, T7 and T8 recompute every number in the test).

| id | finding | outcome | sections changed |
| --- | --- | --- | --- |
| 1 (major) | T7 mutation (c), and every paired T7 check, are blind on the saturated 3-cell law | **adopted.** T2, T7 and T8 move to a six-cell witness law, where the log-ratio spans have rank 8 and 5 of 12 and the difference span rank 3 of 6. Each test asserts the rank before it reads a mutation. Every mutation misses by at least 1.5e-3 (computed), and the floor stays 1e-3 | 4 |
| 2 (major) | the few-cluster rule of defect 2 and T12 is wrong | **adopted.** Defect 2 restated in three cases from `cluster.py:568-697` and `_inference_status.py:85-98`. T12 checks 20, 5 and 2 clusters against the normal half-width | 1, 3.2, 4 |
| 3 (major) | the targeted rerun of `assess_score_2k` rests on conditions that do not hold | **adopted.** The full declared run of `conditional-projection` is the planned route, as a local Study queue item. The route weighs the alternative of keeping the single-score path a one-step and rejects it on statistical grounds (2.4) | 1, 2.4, 3.2, 5.2, 7, 8 |
| 4 (major) | no fresh declaration for the `conditional-projection` rerun | **adopted.** A declaration commit: the TMLE pilot of `assess_score_2k` replaces the three one-step pilot rows, the design test recomputes the family pass probability at $R_{\mathrm{GLM}}=4{,}800$, and `regenerate.py`'s docstring records the change and its reason. Then the design review. The pilot runs at 2,400 replications, not the review's 800, because `test_conditional_projection_design.py:234-243` requires every GLM pilot row to hold `REPLICATES = 2_400` | 5.2, 7 |
| 5 (minor) | the log-ratio alternation has no failure path | **adopted.** A `DataError` when the last relative $\beta$ shift exceeds `targeting._UNSOLVED` (`targeting.py:158`), and a unit test (T17) that forces the cap | 2.4, 3.2, 4 |
| 6 (minor) | T15 cannot show a result-neutral refactor as written | **adopted.** Pre-refactor arrays are captured at `f22208d8` on a non-oracle fixture and on one `targeting-curves` cell-H replicate, compared with `np.array_equal` at the branch head, and recorded in `rows/X97/progress.md` | 3.1, 4, 7 |
| 7 (minor) | the docs and test list is incomplete | **adopted.** The six files added, and the new dataclass fields documented under `Parameters` | 3.2, 5.1, 6 |
| 8 (minor) | the rerun's sizing reads the wrong pilot | **adopted** through finding 4 | 5.2 |
| 9 (minor) | the `-0.09` SD justification mixes units | **adopted.** The sentence now gives own-SD units (-0.70 against -7.2) and drops the false independence claim | 5.1 |
| 10 (minor) | refusals point at a roadmap item that will not list them | **adopted.** No B refusal carries `roadmap=`. `roadmap=None` is allowed (`exceptions.py:109`, and tests such as `test_causal_study.py:1156` assert it), and X97 ends shipped with part C dropped | 1, 3.3, 6 |
| 11 (nit) | "identically 0 with a known mechanism" needs the truncation not to bind | **adopted** | 2.6 |
| 12 (nit) | the 32-row bound at 4,000 is 0.9927 | **adopted** | 5.1 |
| 13 (nit) | seed `20261112` is already used | **adopted.** Seeds `20261297` and `20261298` (a grep of `tests`, `src` and `docs` finds neither) | 5.1 |
| 14 (nit) | single-score estimates depend on whether `compare=` is passed; name both EconML versions | **adopted** | 2.4, 6, 8 |
| coordinator | part C dropped: nothing in sections 1 or 8 points to "after the part C sources", the multi-score refusal names no follow-up row, and open question 1 is rechecked. Section 9 is kept as the coordinator wrote it | **adopted** | header, 1, 6, 8 |

No finding is rejected.

## 0. Sources read

| source | locator | what it gives this plan |
| --- | --- | --- |
| van der Laan, Carone and Luedtke, arXiv:2402.01972**v2** (preprint, no journal version found), read first-hand in `git show 329f5d8:P1-sources.md` | Sec 2.2 Examples 1 and 2, eqs (2), (3); Theorem 1; Sec 3.1; Sec 3.2; Sec 4 Example 1; Lemma 16 | the CATE risk $R^-(\theta)=E[\theta^2-2\theta\tau]$ and the log-CRR risk; the EIF of the risk **at a fixed function** (Thm 1), $D=L_\mu(\theta)+\Delta_{\pi,\mu}(\theta)-R$; for the CATE the one-step risk is the DR-learner risk (Sec 3.1); the one-step log-CRR loss has negative weights and is nonconvex (Sec 3.2); the fixed-dimension debiasing regression is a TMLE of a linear projection (Sec 4 Ex 1); strict convexity of the log-CRR risk (Lemma 16). The paper gives no paired comparison; it follows by linearity |
| Yadlowsky, Fleming, Shah, Brunskill and Wager, arXiv:2111.07966v2, as read for X92 in `git show 329f5d8:X92-sources.md` | Sec 2 p.5 (score "fixed and deterministic", results "conditional on S"); Sec 7 and Sec 8; section 1.6 of the notes (grf) | the fixed-score setting this plan's inference is conditional on; the paired comparison of two rules (on a ranking functional, with a paired half-sample bootstrap) as the precedent for comparing two scores on the same rows and draws |
| EconML `DRTester` v0.17.0, as read for X92 (`X92-sources.md` section 5) | `econml/validate` | single-model calibration, BLP and uplift readings; no paired risk |
| EconML 0.16.0 wheel, read in this session (PyPI download into scratch, deleted) | `econml/score/rscorer.py:11-222`; `econml/validate/drtester.py` method list (`evaluate_cal`, `evaluate_blp`, `evaluate_uplift`) | `RScorer` reports an R-loss "R-square" point score per model and a `best_model` argmax, with no interval and no paired difference. No DR-risk comparison of two models with an interval |
| cleverly-tmle code and docs at `f22208d8` | cited inline | the shipped one-step `score_assessment`, the pooled fluctuation of the targeting curves, the support tables, the conditional-projection study |

R `grf` could not be run or re-read here (no R on this machine). The X92 reading of
`rank_average_treatment.R` (master `5bee99b5`) shows a paired comparison of two priorities on a
ranking functional (RATE), not a squared-error risk. Nothing else was read; nothing else is cited.

## 1. Scope

### What ships

1. **`IdentifiedEffect.assess_score(..., compare=, compare_computed_from=)`.** For two external
   scores $s_1$ (the `column`) and $s_2$ (`compare`) of the same `ConditionalContrast`, on the
   estimand's scale or a declared `scale=`, the result reports both scores' single-score
   parameters (risk difference against the best constant, calibration intercept and slope) and the
   paired risk difference $R(s_1)-R(s_2)$, each with a Wald interval, all from **one** TMLE
   fluctuation of one ATE fit. The API mirrors `targeting_curve(compare=, compare_computed_from=)`
   (`src/cleverly/study.py:5225-5370`, the compare branch at `:5337-5341`).
2. **The single-score path becomes a TMLE.** `assess_score` without `compare=` is converted from
   the shipped one-step (`src/cleverly/effect_curves.py:757-866`) to the same TMLE substitution
   estimator. The one-step stays only as an auxiliary (section 2.5).
3. **Support labels.** Every `ParameterEstimate` of a `ScoreAssessment` carries a `Support` from a
   measured-configuration table, as `targeting_curve` and `DoseResponseTMLE` do, so an assessment
   in a measured configuration reads `supported`. Today every estimate is built with the default
   `UNCLASSIFIED` support (`src/cleverly/_support.py:115-118`;
   `src/cleverly/inference/influence.py:1362`), which is why
   `docs/technical-reference/method-evidence/conditional-projection.md:216` says the estimates
   "still read experimental because they are built outside a classified fit".
4. **A registered study**, `score-assessment` (section 5), and a full declared rerun of
   `conditional-projection` under a fresh declaration, because this PR changes the estimator its
   `assess_score_2k` group measures (section 5.2).
5. **Two defects fixed along the way** (`guide/science.md`, "Defects found along the way"):
   - `assess_score` passes `repeats=` through to the ATE fit and then reads `fit.nuisance`
     (`study.py:5212-5223`), which on a repeated fit is draw 0 only
     (`src/cleverly/estimators/base.py:615-625`: "the wrong thing to compute a reported number
     from"). B refuses `repeats > 1`.
   - `score_assessment` hands `make_estimate` the cluster codes but no inference status or
     reference degrees of freedom (`effect_curves.py:858-865`). Every clustered assessment
     therefore reports a normal-reference interval with status `influence_curve`, whatever its
     cluster count (the reviewer's run at 20 clusters: half-width $1.96\times$SE). The library's
     rule, which B applies through `cluster_inference_status` (`src/cleverly/inference/cluster.py:568-636`)
     and `cluster_reference_df` (`:639-697`), has three cases by the count $J$ of clusters with
     positive weight mass (`src/cleverly/_inference_status.py:85-98`):
     - below `FEW_CLUSTER_THRESHOLD = 40`, the interval takes a $t$ reference on $J-2$ degrees of
       freedom; from 10 to 39 clusters the status stays `influence_curve`;
     - from `MINIMUM_T_REFERENCE_CLUSTERS = 3` to `MINIMUM_INTERVAL_CLUSTERS - 1 = 9`, the status
       is `few_cluster_plugin`, a labelled interval on $t(J-2)$;
     - below 3, the status is `no_cluster_variance_plugin`: the point estimate only, no interval,
       and no call to `cluster_reference_df`, which raises `ValueError` there.

### What is refused, with the text

Every refusal is raised before any learner is fitted and pinned by a test (section 4, T13). None
carries `roadmap=`: X97 ends shipped, with part C dropped, so no roadmap item will list these
gaps (finding 10). `roadmap=None` is allowed (`src/cleverly/exceptions.py:109`).

| request | type | text |
| --- | --- | --- |
| `compare=` names the score column | `DataError` (as `study.py:5340`) | "compare= names the same column as the score" |
| `compare=` holds the same value as the score on every row | `DataError` | "the score column {column!r} and the compare= column {compare!r} hold the same value on every row, so their risk difference is 0 with no spread" |
| `compare=` not declared external, `compare_computed_from` outside the adjustment set, or an in-sample curve | the shipped R13 refusals, read through `_external_score` (`study.py:5090-5124`) | unchanged `SCORE_KIND_REFUSAL`, `SCORE_INPUTS_REFUSAL`, `SCORE_IN_SAMPLE_REFUSAL` (`study.py:4122-4151`) |
| `compare=` a sequence of columns | `CapabilityError`, `IMPLEMENTATION_GAP`, no roadmap item | "assess_score compares one score with one other; a simultaneous comparison of three or more scores, with a joint interval over every pair, is not built." Alternative: "Pass one column as compare=. Intervals from separate calls do not hold jointly." |
| `repeats` above 1 | `INFERENCE_GAP` | "The assessment targets one cross-fitting split's outcome regression; a median over repeated splits of jointly targeted risks has no reviewed joint covariance, and no study measures it." Alternative: "Fit with repeats=1." (the wording of the P1 projection refusal, `src/cleverly/effect_modification.py:81-84`) |
| `n_bootstrap` above 0 | `IMPLEMENTATION_GAP` | "The refit bootstrap of the score assessment is not built; its intervals come from the influence curves." Alternative: "Fit with n_bootstrap=0; the Wald intervals are reported." |
| `target_weights=True` | `IMPLEMENTATION_GAP` | "The assessment fluctuates along several score columns at once, and every row loads several of them, which the weighted form of the fluctuation cannot carry." Alternative: "Fit with target_weights=False." (as `targeting_curves.py:1063-1070`) |
| a declared stopping rule | `IMPLEMENTATION_GAP` | "The assessment solves its fluctuation under the shipped relative stopping test; a declared stopping rule needs a stopping context the assessment does not build." Alternative: "Fit with stopping='relative'." |
| `targeting_scheme` other than `"pooled"`, or `cv_evaluation=True` | `IMPLEMENTATION_GAP` | "The assessment fits one pooled fluctuation over every row from the cross-fitted nuisances, so fold-wise targeting or fold evaluation of the ATE fit would be ignored." Alternative: "Fit with targeting_scheme='pooled' and cv_evaluation=False." |

### Out of scope

- Cross-validated selection of a CATE learner (part C, dropped by Eric; section 9).
- Any statement about the risk of whichever score wins. The interval covers $R(s_1)-R(s_2)$ for
  the pair named before the fit. Trying many pairs and reporting the best is a selection that the
  interval does not cover; the docs say so.
- A score built from out-of-fold predictions of a model trained on **these** rows. Each value
  comes from a model that did not see its row, but the function changes with the fold and depends
  on these rows' outcomes, so it is not one fixed function and Theorem 1 does not apply. No code
  can detect it; the docs say it is not an external score.
- `curve.diagnostics.risk_comparison()` (`src/cleverly/_curve_assessment.py:509-568`) stays a
  descriptive out-of-fold point reading with no interval.
- No causaltune metric.

## 2. Theory

### 2.1 Data, scores and estimands

$O=(W,A,\Delta,\Delta Y)$ with observation weights $w$ (the weighted law, as every point target),
a binary treatment or a declared pair $(t,r)$, $\bar Q_a(W)=E[Y\mid A=a,\Delta=1,W]$,
$\tau=\bar Q_t-\bar Q_r$. The scores $s_1,s_2$ are bounded functions of the adjustment columns,
fitted on independent rows; inference is conditional on them (the setting of Yadlowsky et al.,
Sec 2 p.5, and of Theorem 1 of van der Laan, Carone and Luedtke). $E$ is under the weighted law.

**Difference scale.** $R(s)=E[s^2-2s\tau]=E[(s-\tau)^2]-E[\tau^2]$, and

$$\psi_{12}=R(s_1)-R(s_2)=E[s_1^2-s_2^2]-2E[(s_1-s_2)\tau]=E[(s_1-\tau)^2]-E[(s_2-\tau)^2],$$

the difference of the two scores' mean squared errors for the conditional effect. If both scores
read only $V\subseteq W$, the $E[\operatorname{Var}(\tau\mid V)]$ terms cancel and $\psi_{12}$ is the
MSE difference for $E[\tau\mid V]$. The single-score parameter stays as shipped:
$R(s)-R(\mathrm{ATE})=E[s^2]-2E[s\tau]+\mathrm{ATE}^2$, and the calibration
$\beta=M^{-1}E[\varphi\tau]$ with $\varphi=(1,s)$.

**Log-ratio scale.** With $\ell_t(\theta)=\log(1+e^{-\theta})$ and $\ell_r(\theta)=\log(1+e^{\theta})$,
the shipped loss $L(\theta)=(\bar Q_t+\bar Q_r)\log(1+e^\theta)-\bar Q_t\theta$ equals
$\bar Q_t\ell_t(\theta)+\bar Q_r\ell_r(\theta)$, so

$$R_L(s)=E[\bar Q_t\ell_t(s)+\bar Q_r\ell_r(s)],\qquad \psi^L_{12}=R_L(s_1)-R_L(s_2).$$

$R_L(s)-R_L(\theta^*)=E[(\bar Q_t+\bar Q_r)\,\mathrm{KL}(\pi_t\,\|\,\operatorname{expit}s)]$ with
$\pi_t=\bar Q_t/(\bar Q_t+\bar Q_r)$ and $\theta^*=\log(\bar Q_t/\bar Q_r)$ **[derivation]**, so
$\psi^L_{12}$ is a difference of weighted Bernoulli divergences from the true log-CRR. The
single-score parameter and calibration stay as shipped (`effect_curves.py:830-857`), with
$c=\log(E\bar Q_t/E\bar Q_r)$.

Both risks have the form $R=E[k(W)+c_t(W)\bar Q_t+c_r(W)\bar Q_r]$ with known $(k,c_t,c_r)$:

| parameter | $k$ | $c_t$ | $c_r$ |
| --- | --- | --- | --- |
| $R(s)$, difference | $s^2$ | $-2s$ | $2s$ |
| $\psi_{12}$, difference | $s_1^2-s_2^2$ | $-2(s_1-s_2)$ | $2(s_1-s_2)$ |
| $R_L(s)$ | 0 | $\ell_t(s)$ | $\ell_r(s)$ |
| $\psi^L_{12}$ | 0 | $\ell_t(s_1)-\ell_t(s_2)$ | $\ell_r(s_1)-\ell_r(s_2)$ |

On the log-ratio scale $c_t\neq -c_r$: $c_t+c_r=-(s_1-s_2)$ for the paired risk. A contrast
weight (one function with opposite signs) is wrong there, and the clever covariate needs
arm-specific numerators.

### 2.2 Identification

The shipped point-treatment conditions (consistency, no interference, no unmeasured confounding
given $W$, positivity for the pair; with missing outcomes, MAR given $(A,W)$ and $\Pi>0$),
`docs/technical-reference/conditional-effects.md` "Identification". The scores must be known
functions of adjustment columns (R13 (ii), `SCORE_INPUTS_REFUSAL`), so $E[s\,\tau(W)]$ is
identified from $\bar Q$ given $W$.

### 2.3 Influence curves

For fixed $s$, Theorem 1 gives the EIF of $R$ as
$k+c_t\bar Q_t+c_r\bar Q_r-R+\sum_{a\in\{t,r\}}\frac{1\{A=a\}\Delta}{g(a\mid W)\Pi(a,W)}c_a(W)(Y-\bar Q_a)$.
The paired EIF is the difference of the two single-score EIFs (**linearity**). Each single-score
curve carries the comparator term ($+2\,\mathrm{ATE}(\tilde D-\mathrm{ATE})$ on the difference
scale, $-[L(c)+\Delta_L(c)-R(c)]$ on the log-ratio scale, `effect_curves.py:827`, `:841-843`), and these
terms cancel exactly in the difference. So

$$\mathrm{IC}_{12}=w\big[(s_1^2-s_2^2)-2(s_1-s_2)\tilde D-\psi_{12}\big],\qquad
\mathrm{IC}^L_{12}=w\big[\{L(s_1)+\Delta_L(s_1)\}-\{L(s_2)+\Delta_L(s_2)\}-\psi^L_{12}\big],$$

evaluated at the targeted $\bar Q^*$ (section 2.4). Two consequences drive the tests: at
$s_1=s_2$ every term is identically 0, so an exact-law check there is blind; and nothing in
$\mathrm{IC}_{12}$ reads the ATE, so a check that the ATE term is right cannot see a paired error.
The joint vector (two single-score blocks and the paired row) is a **fixed-dimension stack** on the
same rows.

### 2.4 The estimator: one pooled TMLE fluctuation

The ATE fit supplies cross-fitted $\bar Q^0$, $g$ and $\Pi$, as now (`study.py:5205-5212`). Then:

- **Difference scale.** Columns $\{1,s_1,s_2\}$ (or $\{1,s\}$ without `compare=`), reduced to an
  orthonormal basis $B$ of their span by the thin SVD of the targeting curves
  (`src/cleverly/targeting_curves.py:907-919`), numerators $B$ at arm $t$ and $-B$ at arm $r$. One
  logistic fluctuation of $\bar Q^0$ on the scaled outcome along
  $H=\sum_a 1\{A=a\}B_a(W)/(g_a\Pi_a)$, solved by `solve_submodel` with the observation weights as
  mass and $\Delta$ in the observed mask, exactly as `targeting_curves._target` does
  (`targeting_curves.py:952-1038`, the numerators at `:978-980`, the solve at `:991-999`).
  Every estimand on this scale is linear in $\tau$ with features in the span, so one solve
  targets all of them.
- **Log-ratio scale.** Arm-specific numerator pairs $(c_t,c_r)$: $(1,0)$ and $(0,1)$ for the two
  arm means (which fix $c$), $(\ell_t(s_k),\ell_r(s_k))$ for each score's risk, and
  $(\varphi_k\{e_k-1\},\varphi_k e_k)$ with $\varphi_k=(1,s_k)$, $e_k=\operatorname{expit}(\varphi_k^\top\beta_k)$
  for each score's calibration (the covariate of the shipped log-CRR projection,
  `src/cleverly/fluctuation/submodel.py:1294-1335`). The span basis is the thin SVD of the stacked
  $2n\times p$ matrix $[c_t;c_r]$. The calibration columns read $\beta_k$, so the fluctuation and
  the projection alternate as `solve_with_projection` does (`src/cleverly/estimators/targeting.py:737-827`):
  $\beta_k$ from $\bar Q^0$; then repeat {numerators at $\beta$, fluctuate **from $\bar Q^0$**,
  $\beta_k\leftarrow$ projection of $\bar Q^*$} until the relative shift in $\beta$ is at most the
  spec's `tol`, with `DEFAULT_MAX_OUTER` (`targeting.py:195`) and the stall rule
  (`targeting.py:152`). The paired column is in the span of the two risk columns.
  **Failure path** (finding 5): `solve_with_projection` reports a `"max_iter_reached"` exit and
  does not raise (`targeting.py:843-847`). The assessment raises a `DataError` instead when the
  last relative shift in $\beta$ exceeds `_UNSOLVED = 1e-6` (`targeting.py:158`): "the score
  assessment's log-ratio fluctuation and its calibration projection did not settle: the
  calibration coefficients still moved by {shift:.1e} (relative) after {rounds} rounds", worded
  as the targeting curve's unsolved-fluctuation `DataError` (`targeting_curves.py:1000-1013`).
  On success it reports the $\beta$ the last covariate used, as the shipped loop does.
  **Reduced-span retry** (branch `8fb90bd`; rev 2.2, S2). Near two calibration slopes, about 0.5
  and 0 (where $e'=\operatorname{expit}'(\text{centre})/2$ and where $e'=0$), a score's numerators
  are collinear to second order. The thinnest span direction flips as $\beta$ crosses the slope,
  and the rounds cycle. A fit whose full-span rounds do not settle therefore reruns from its best
  round along the span without its thinnest direction, then without its two thinnest, at most one
  per score. It reports the first that settles **and** passes two tests: every numerator within
  `_REDUCED_SPAN_BOUND = 1e-3` of the reduced span, and every original numerator's score equation,
  the dropped ones included, inside the `scaled_var` threshold
  $\widehat{sd}_j/(\sqrt n\min(\log n,\dots))$ at the accepted $\bar Q^*$. Otherwise it refuses
  with the `DataError` above. The span is then chosen from the data. The second test is what keeps
  the expansion of 2.6 valid at every n. A fixed $10^{-3}$ alone would leave each dropped equation
  unsolved by about $10^{-3}\lVert\text{column}\rVert\lVert\text{residual}\rVert$, which is
  0.045 SE at $n=2{,}000$ but not $o_P(n^{-1/2})$ as n grows. The span record carries `reduced`,
  and such a fit reads `experimental` (3.4).

Every reported value is the **substitution** estimate from $\bar Q^*$, for example
$\hat\psi_{12}=P_n[w(s_1^2-s_2^2)]-2P_n[w(s_1-s_2)(\bar Q^*_t-\bar Q^*_r)]$ and
$\hat\psi^L_{12}=P_n[w\{\bar Q^*_t(\ell_t(s_1)-\ell_t(s_2))+\bar Q^*_r(\ell_r(s_1)-\ell_r(s_2))\}]$; the
log-ratio calibration is the projection of $\bar Q^*$, whose loss has positive weights
$\bar Q^*_t+\bar Q^*_r$. The curves are those of 2.3 at $(\bar Q^*,g)$, with $\tilde D^*$ the AIPW
score built from $\bar Q^*$ and the fit's truncated $g$, as `targeting_curves.py:1018-1030` builds
$\Gamma^*$.

**Why a TMLE, on statistical merits.** Both forms have the same influence curve and the same
product remainder, so neither gains first-order efficiency. The TMLE is chosen for three exact
properties the one-step lacks:

1. *A coherent comparison.* $\hat\psi_{12}=P_n w(s_1-\tau^*)^2-P_n w(s_2-\tau^*)^2$ is a difference
   of two nonnegative mean squared errors against one bounded function
   ($\tau^*\in[-(b-a),b-a]$, because $\bar Q^*$ stays inside the declared bounds). Likewise the
   single-score risk difference is $P_nw(s-\tau^*)^2-\operatorname{Var}_n(\tau^*)\geq-\operatorname{Var}_n(\tau^*)$:
   it never says a score beats the constant by more than the estimated total heterogeneity. The
   one-step, $P_n[s^2-2s\tilde D]$, reads pseudo-outcomes that leave the outcome range under
   large inverse weights and has neither property.
2. *A well-posed log-ratio calibration.* The one-step calibration solves an estimating equation
   whose weights $D_t+D_r$ can be negative, so its loss can be nonconvex and its root need not be
   unique (van der Laan, Carone and Luedtke, Sec 3.2; the package's own one-step helper says so,
   `_curve_assessment.py:899-904`). The shipped code solves it with a Jacobian built from
   $\bar Q_t+\bar Q_r$ in place of the equation's own weights (`effect_curves.py:845-853`). The
   TMLE projects $\bar Q^*$, whose loss is strictly convex (Lemma 16), so $\hat\beta$ is unique.
   The same holds for the constant: $c=\log(P_n\bar Q^*_t/P_n\bar Q^*_r)$ always exists, while
   the one-step $\log(P_nD_t/P_nD_r)$ is undefined when an AIPW mean is not positive.
3. *One law for the whole report.* Every estimate, single or paired, is a functional of one
   $\bar Q^*$, as in the targeting curves of the same API family.

**The alternative weighed: keep the single-score path a one-step and make only the paired form a
TMLE.** It would leave `conditional-projection` untouched. It is rejected on three grounds.

- *It splits one parameter between two estimators.* With `compare=`, the single-score rows must
  come from the paired fit's $\bar Q^*$. Otherwise the paired row is not the difference of the
  singles shown beside it, and T2 cannot hold. Without `compare=`, the same parameter would then
  come from the one-step. The two agree to first order, but they differ in every finite sample
  and on different terms: one is a substitution into a bounded $\bar Q^*$, the other an average
  of unbounded pseudo-outcomes.
- *It keeps a known weakness in the shipped log-ratio calibration.* The one-step's estimating
  equation has weights $D_t+D_r$ that can be negative. Its root need not be unique, and the
  shipped Newton step solves it with a Jacobian built from other weights (merit 2 above). The
  conversion removes that weakness. Keeping it to avoid a rerun would trade estimator quality
  for study time.
- *It keeps the difference-scale risk difference unbounded below.* The one-step can report a
  score beating the best constant by more than the total heterogeneity. The TMLE cannot (merit 1).

So both paths become the TMLE. The conversion moves the registered `assess_score_2k` cells, so
the PR reruns `conditional-projection` in full under a fresh declaration (section 5.2).

**The single-score rows depend on whether `compare=` is passed** (finding 14). With `compare=`,
the span grows from $\{1,s_1\}$ to $\{1,s_1,s_2\}$, so $\bar Q^*$ and the column's own risk
difference and calibration differ in finite samples from a call without it. Both are valid TMLEs
with the same influence curve and remainder. The docstring and the user guide say so.

### 2.5 The one-step's role

The one-step enters only as an auxiliary, in two places:

- **identity check** (unit tests): the one-step formula evaluated at $(\bar Q^*,\tilde D^*)$
  equals the substitution estimate to the solver's tolerance, because the score equations hold
  for every span column (the targeting curves' check, `docs/technical-reference/conditional-effects.md`
  "The TMLE");
- **study comparison column**: the one-step at the initial fit is computed on the study's fits and
  published ungated beside the TMLE, so a reader sees the difference the conversion makes.

The shipped arithmetic moves into a pure private helper, `_one_step_estimates(q_t, q_r, d_t, d_r,
scores, *, scale, weights)`, that both callers use. It is not on the result object.

### 2.6 Remainder and the linear-remainder verdict

With cross-fitted nuisances and the pooled fluctuation (the shipped stacked argument of the
CATE projection), for each parameter of the table in 2.1

$$\hat\psi-\psi_0=(P_n-P_0)D^*+\sum_{a\in\{t,r\}}P_0\Big[w\,c_a(W)\,\frac{(g_0\Pi_0-g_n\Pi_n)(a,W)}{(g_n\Pi_n)(a,W)}\,(\bar Q_{0,a}-\bar Q^*_{n,a})\Big]+o_P(n^{-1/2}),$$

plus $(\widehat{\mathrm{ATE}}-\mathrm{ATE})^2$ for the single-score difference-scale risk,
$O((c_n-c_0)^2)$ for the log-ratio constant (the derivative of $R_L(c)$ in $c$ vanishes at $c_0$),
and $O(\lVert\beta_n-\beta_0\rVert^2)$ for the log-ratio calibration (a Z-estimator, as
`conditional-effects.md` "Remainders" states for the log-CRR projection).

**The best-constant term in finite samples** (rev 2.2). $c_n$ minimizes the estimated risk among
constants, so $R_n(c_n)\le R_n(c_0)$. The single-score log-ratio risk difference is therefore
biased upward by about $\operatorname{Var}(R_n'(c_0))/(2R''(c_0))=O(1/n)$, and the curve
evaluated at $c_n$ overstates the SE slightly. These are $O(n^{-1/2})$ in SD units and vanish
asymptotically. They are large only when the row's own spread is small, that is when the score
is close to the best constant. The study's rows measure 0.16 SD of bias and an SE ratio of 1.027
at $n=2{,}000$ with oracle nuisances, with coverage at 0.955. The paired row has no such term,
because $c$ cancels. The difference scale's $(\widehat{\mathrm{ATE}}-\mathrm{ATE})^2$ is the
same kind of term, at 0.04 to 0.05 SD. The study prices both (5.1), and the docs state the
log-ratio one.

**The reduced-span retry** (2.4). For a fit that the retry accepts, every original score equation
holds to $o_P(n^{-1/2})$ in SE units by the `scaled_var` test, so the expansion above holds. At a
true calibration slope at a collinear point the retry fires with a probability that does not
vanish, and its acceptance or refusal depends on the data. Slope 0, a score that carries no
information about the effect, is a realistic case. No cell measures coverage there: the study's
true slopes are 0.734, 0.835 and 0.259, so there the retry's probability goes to 0 and the limit
law is unchanged. A reduced-span fit therefore reads `experimental`, and the docs say that
coverage at a true slope near 0 or 0.5 is not measured.

**Verdict: not of the linear-remainder form**, by the test of `guide/linear-remainder-audit.md`.
The estimator fits no reduced regression on an estimated index: the fluctuation features are
known functions of the fixed scores and constants, and the only estimated quantity inside them,
$\beta_k$ on the log-ratio scale, is a finite-dimensional parameter whose error enters
quadratically. The remainder is a product of the two nuisance errors. It is identically 0 with a
known treatment mechanism and complete outcomes, provided the truncation `g_bounds` does not bind:
the clever covariate reads the fit's truncated $g$ (`targeting_curves.py:922-924`), so where the
bound binds the factor $g_0-g_n$ is not 0.

So the intervals ship wherever both nuisances converge at the product rate
($\lVert g_n\Pi_n-g_0\Pi_0\rVert\,\lVert\bar Q_n-\bar Q_0\rVert=o_P(n^{-1/2})$), with strong
positivity, a bounded outcome and bounded scores, and with any outcome regression under a known
mechanism and complete outcomes. One consistent nuisance gives a consistent point, not a valid
interval, as for the projection. No withholding status is needed; configurations no cell measures
read `experimental` (section 3.4).

**When a score is an in-sample curve.** Then $s=s_n$ depends on these rows. The target becomes the
random $R(s_n)$; the term $(P_n-P_0)(D_{s_n}-D_{s_0})$ is not $o_P(n^{-1/2})$ when $s_n$ was fitted
on the same outcomes (own-observation bias); and the calibration onto $(1,s_n)$ is a regression on
an estimated index, the linear-remainder pattern exactly. The interval does not hold. The shipped
R13 checks stay and the paired form applies them to both columns through `_external_score`
(`study.py:5090-5124`): the declaration `score_kind="external"`, `computed_from` inside the
adjustment set, and the best-effort refusal of a column that matches a curve registered under the
study's fingerprint (`study.py:5000-5003`, `:5063-5088`) or carries the `effect_curve:` prefix.
Detection stays best effort, and the docs say so.

### 2.7 Natural-extension record

Base: Theorem 1 of arXiv:2402.01972v2 (EIF of the risk at a fixed function), already the base of
the shipped `assess_score`. Steps: linearity (the paired difference), a fixed-dimension stack (the
joint report), and the shipped log-CRR alternation for the calibration. No step needs a new
argument and no read source records an objection, so B qualifies (roadmap "Eligibility"). The
TMLE conversion is the standard TMLE of a linear functional with known weight functions (Sec 4
Example 1 is the projection case). A new row (au) of `natural-extension-verdicts.md` records it.

## 3. Code

### 3.1 New module `src/cleverly/_pooled_targeting.py`

Shared by the targeting curves and the score assessment.

- `span_basis(columns)`: moved from `targeting_curves.py:907-919` (callers renamed; no alias).
- `arm_span_basis(c_t, c_r) -> (B_t, B_r, out_of_span)`: thin SVD of the stacked $[c_t;c_r]$,
  the same singular-value cut `TARGETING_SPAN_RTOL` (`targeting_curves.py:113`).
- `solve_pooled(fit, data, numerators_t, numerators_r, pair, *, what) -> PooledFit`: the body of
  `_target` (`targeting_curves.py:952-1038`) with the numerator blocks passed in. It reads the
  fit's truncated $g$ (`:922-924`), the bounded missingness, builds
  `effect_modification_submodel(..., msm=numerators)` (`submodel.py:1214-1291`), calls
  `solve_submodel` (`targeting.py:541`), raises the two `DataError`s of `:1000-1013` with `what`
  ("the targeting curve" or "the score assessment") in the text, and returns
  $(\bar Q^*_t,\bar Q^*_r,\tilde D^*_t,\tilde D^*_r)$ on the outcome scale, the initial
  $(\bar Q^0,D)$ from `_pseudo_outcomes`, and the span record (columns, rank, out-of-span,
  score norm, Hessian condition).
- `targeting_curves._target` calls `solve_pooled` with the same `(basis, -basis)` arrays it builds
  today, so its inputs to the solver are unchanged and the refactor should be bit-neutral. The
  `targeting-curves` artifacts stay valid either way under the provenance rules
  (`study_module_sha256` lists only `tests/` modules, and no `targeting-curves` module changes),
  but their validity rests on the refactor being bit-neutral. So, before the refactor, a scratch
  script run in a worktree at `f22208d8` fits `targeting_fit` on two inputs: a non-oracle fixture
  (the `_misspecified()` fit of `tests/unit/test_targeting_curves.py`, a wrong outcome
  regression, so $\epsilon\neq0$), and one replicate of `targeting-curves` cell H at its first
  property seed, through the study's own fit function. It saves `tau`, `targeted`, `one_step`,
  `span` and the half-sample draws to an `.npz` outside the repository. The same script at the
  branch head requires `np.array_equal` on every array. Both commands and their results go in
  `rows/X97/progress.md` (T15).

### 3.2 `src/cleverly/effect_curves.py`

- `_pseudo_outcomes` (`:711-755`) stays byte for byte: the `conditional-projection` controls read
  it (`tests/studies/conditional_projection.py:850-852`), and the initial one-step of section 2.5
  is built from it.
- `score_assessment` (`:757-866`) is replaced by
  `score_assessment(fit, data, scores: Mapping[str, ndarray], *, scale, pair, alpha) -> ScoreAssessment`,
  taking the fit as `targeting_fit` does (`targeting_curves.py:1081`). Difference scale: one
  `solve_pooled`. Log-ratio scale: `_alternate_log_ratio`, the loop of 2.4; the projection of
  $\bar Q^*$ reuses the Newton block of `:845-857` with $\bar Q^*$ in place of $D$ (positive
  weights, convex), and the `DataError` of the failure path in 2.4. Estimates and curves by the
  formulas of 2.3 and 2.4.
- `_one_step_estimates(...)`: the shipped arithmetic of `:822-857` as a pure function of arrays
  (section 2.5).
- `ScoreAssessment` (`:650-708`) gains `compare: str | None`, `compared: ScoreAssessment | None`
  (the compare column's three estimates, from the same fluctuation), `status`, `status_reason` and
  `span`. The primary score keeps its keys (`risk_difference`, `calibration[(intercept)]`,
  `calibration[<column>]`), so `tests/studies/conditional_projection.py:889-890, 914-915` reads the
  new path unchanged; the paired row is `risk_difference[<column> - <compare>]`, the label
  `targeting_curves.py:1571` uses. `to_frame()` adds a `score` column (`column`, `compare`,
  `"column - compare"`) and the status columns. `__repr__` shows the paired value when present.
  The new fields of the frozen dataclass are documented under `Parameters` (`CLAUDE.md`,
  "Docstrings").
- Support (section 3.4): `SCORE_ASSESSMENT_MEASURED`, `SCORE_PAIRED_MEASURED`,
  `score_assessment_support(...)`. Every `make_estimate` call (`influence.py:1349`) passes
  `support=` and, on a clustered fit, `inference=cluster_inference_status(cluster, weights=w)`.
  It passes `reference_df=cluster_reference_df(cluster, w)` only when that status is not
  `no_cluster_variance_plugin`, and then withholds the interval (the three cases of defect 2,
  section 1).
- The module docstring (`:11-14`) says "TMLE substitution estimates".

### 3.3 `src/cleverly/study.py`

- `assess_score` (`:5126-5223`) gains `compare` and `compare_computed_from` (after `score_kind`,
  as `targeting_curve` orders them). Order: the estimand check; `_external_score` for the column
  and the compare column; the same-column, sequence and identical-value refusals; the scale and
  `log_ratio_scale_refusal` as now; `_check_score_settings(kwargs)` for repeats, `n_bootstrap`,
  `target_weights`, stopping, `targeting_scheme` and `cv_evaluation` (the table of section 1);
  then the ATE fit and `score_assessment(fit, data, scores, ...)`. The docstring describes the
  TMLE, the paired row and its sign (negative: `column` predicts better), and gains an Examples
  block on the pattern of `targeting_curve`'s (`:5289-5321`), with explicit learners so it runs in
  the fast tier.
- New refusal constants next to `SCORE_*` (`:4122-4151`).

### 3.4 Support

Modelled on `TARGETING_MEASURED` and `targeting_status` (`targeting_curves.py:118-132`,
`:561-619`) and on how `dose_response_support` builds a `Support` per estimate
(`src/cleverly/estimators/dose_response.py:329-437`).

```python
#: (scale, outcome, mechanism) -> "<study>: <cells>" for the single-score parameters.
SCORE_ASSESSMENT_MEASURED = {
    ("difference", "binary", "estimated"): "conditional-projection: assess_score_2k; score-assessment: paired_2k",
    ("difference", "binary", "known"): "score-assessment: paired_trial_2k",
    ("difference", "continuous", "estimated"): "score-assessment: paired_cont_2k",
    ("log_ratio", "binary", "estimated"): "score-assessment: single_crr_2k, paired_crr_2k",
}
#: The configurations whose paired row a cell measures.
SCORE_PAIRED_MEASURED = frozenset({
    ("difference", "binary", "estimated"),       # paired_2k
    ("difference", "binary", "known"),           # paired_trial_2k
    ("difference", "continuous", "estimated"),   # paired_cont_2k, equal_cont_2k, power_cont_2k
    ("log_ratio", "binary", "estimated"),        # paired_crr_2k
})
```

A single-score estimate reads `supported` when its key is in the first table and the fit has a
binary treatment, iid unweighted rows, complete outcomes and cross-fitted nuisances; the paired row
needs its key in the second set as well. Each departure adds its reason, worded as
`targeting_curves.REASONS` (`:139-162`): unmeasured configuration, weights, clusters, missing
outcomes, a pair of a multi-arm treatment, not cross-fitted, and (rev 2.2) a log-ratio fit that
settled only on a reduced span ("the log-ratio fluctuation settled only after dropping a
collinear direction; no study measures coverage there"). If the n rule of rev 2.2 moves the
log-ratio calibration groups to $n=4{,}000$, the table's cell names change with them, and the
docs state the size at which the log-ratio rows were measured. The key ignores whether `compare=`
was passed for the single-score rows: the estimator is the same TMLE along a span that contains
the row's features, and `single_crr_2k` measures the no-compare fit on the scale where the
fluctuation alternates. `_support_rows.EXEMPT_STUDIES` (`src/cleverly/_support_rows.py:5296`)
gains `score-assessment`, worded as the `targeting-curves` entry (`:5323-5327`): it measures no
`Target` and no point-row fit, and `SCORE_ASSESSMENT_MEASURED` records what it licenses.

### 3.5 Summary

`score_assessment_summary` (`src/cleverly/_summary/_effect_curve.py:247-306`): the METHOD line
becomes "TMLE: one pooled fluctuation of an ATE fit's outcome regression"; the table gains a
`score` column and a status column; a note gives the paired row's sign and the selection caveat;
`detail="full"` adds p-values and the span record (rank, score norm). New strings go in the
summary vocabulary beside `score_external`.

## 4. Tests

Witness law: `tests/discrete_law.py` (empirical law equals the law; oracle nuisances give
$\epsilon=0$), with the shipped `SCORE = (0.10, 0.40, 0.20)`
(`tests/unit/test_conditional_contrast.py:39`) and a second score `SCORE_B = (1.00, 0.00, 1.00)`.
On that law (my quadrature, which the test recomputes): $E[S^2-S_B^2]=-0.639$,
$E[(S-S_B)\tau]=-0.131$, $\psi_{12}=-0.377$, $\psi^L_{12}=-0.028$, and $S_B$ is not affine in $S$
on the three cells (largest residual 0.214), so it adds a span direction. A first candidate,
$(0.40,0.30,0.50)$, gave $\psi_{12}=0.000$ by coincidence; the test asserts each witness
magnitude so such a choice cannot pass silently.

**Six-cell witness law** (finding 1). On the 3-cell law the pooled fluctuation saturates: the
log-ratio paired span has rank 6 of the 6 pair dimensions, and the difference span rank 3 of 3.
The targeted $\bar Q^*$ then equals the truth whatever numerators it used, so a mutation of the
numerators moves nothing. T2, T7 and T8 therefore run on a second exact law, built in the test
module as the targeting-curve tests build theirs (`tests/unit/test_targeting_curves.py:66-105`):
$W\in\{0,\dots,5\}$, 80 rows per cell ($N=480$), treated share and outcome shares exact within
every cell, with the saturated learners `CellMeans` and `SaturatedCategorical` as the oracle and
`cross_fit=False`.

| $w$ | 0 | 1 | 2 | 3 | 4 | 5 |
| --- | --- | --- | --- | --- | --- | --- |
| $g(w)$ | 0.25 | 0.50 | 0.75 | 0.50 | 0.25 | 0.75 |
| $\bar Q_0(0,w),\ \bar Q_0(1,w)$ | 0.30, 0.55 | 0.20, 0.60 | 0.45, 0.70 | 0.35, 0.40 | 0.60, 0.85 | 0.25, 0.50 |
| declared wrong $\bar Q_I(0,w),\ \bar Q_I(1,w)$ | 0.65, 0.15 | 0.65, 0.20 | 0.70, 0.20 | 0.75, 0.25 | 0.80, 0.25 | 0.80, 0.25 |
| $S_6=0.1+0.1w$ | 0.1 | 0.2 | 0.3 | 0.4 | 0.5 | 0.6 |
| $S_{6B}$ | 0.9 | 0.0 | 0.8 | 0.1 | 1.0 | 0.2 |

Every cell count is an integer (treated counts 20, 40 or 60, and every $\bar Q_0$ a multiple of
0.05). The wrong regression is a test learner, `TableOutcome`, that returns $\bar Q_I$ by
$(A,W)$. Exact-law values, which the tests recompute and assert before reading any mutation:

- witnesses: $\psi_{12}=-0.180$, $\psi^L_{12}=-0.0189$, and $S_{6B}$ is not affine in $S_6$
  (largest residual 0.551);
- ranks: the log-ratio paired span 8 of 12, the log-ratio single span 5 of 12, the difference
  paired span 3 of 6. Each test asserts rank $<2\times$cells on the log-ratio scale and
  $<$ cells on the difference scale;
- T7, oracle $g$: the TMLE equals the functional to $10^{-15}$. The untargeted plug-in misses by
  0.963 (difference) and 2.115 (log ratio). Mutation (a) misses the paired row by 0.0316
  (difference) and 0.0084 (log ratio), (b) by 0.224, and (c) by 0.076 on the paired fit and 0.087
  on the single fit;
- T2 and T8, at `g_bounds=(0.45, 0.55)`, which binds at every cell with $g\neq0.5$, so both
  nuisances are wrong. A paired row built from two separate single-score fits misses the joint
  paired row by 0.0015 (difference) and 0.0024 (log ratio). At $(\bar Q^*,\tilde D^*)$ the
  one-step identity holds to $10^{-15}$. The initial one-step differs from the TMLE by 0.060, and
  the untruncated-covariate mutation breaks the identity by 0.212.

At the looser `g_bounds=(0.3, 0.7)` the difference-scale T2 miss is only 3e-4, below the floor,
so the tighter bounds are part of the design.

New file `tests/unit/test_score_assessment_tmle.py` unless noted; refusals stay in
`TestScoreRefusalsBeforeAnyLearner` (`test_conditional_contrast.py:680-750`).

| id | check | what fails it (mutation or blind spot it closes) |
| --- | --- | --- |
| T1 | paired point equals the functional and the paired curve equals `law.gateaux_eif` of it, both scales, `atol=1e-11` | a wrong paired formula; the test first asserts $\lvert\psi_{12}\rvert>0.3$, $\lvert\psi^L_{12}\rvert>0.02$ |
| T2 | identity, on the six-cell law at `g_bounds=(0.45, 0.55)`: paired $\hat\psi$ and curve equal single($S_6$) minus single($S_{6B}$) from the same fit, to $10^{-12}$, both scales | a paired row built from two separate single-score fluctuations (monkeypatched): misses by 0.0015 (difference) and 0.0024 (log ratio), above the $10^{-3}$ floor |
| T3 | **sign swap**: `(S, compare=S_B)` and `(S_B, compare=S)` give negated $\hat\psi_{12}$ and curve; the label follows the order | a builder that reports $R(\text{compare})-R(\text{column})$ (monkeypatched) fails T1 by 0.754 |
| T4 | mutation: the point without $E[s_1^2-s_2^2]$ | fails T1 by 0.639 |
| T5 | mutation: the paired curve without the residual term | fails the curve check by more than 0.05 at the cells |
| T6 | mutation: the paired curve with one comparator term left in ($+2\mathrm{ATE}(\tilde D-\mathrm{ATE})$; on the log-ratio scale $-[L(c)+\Delta_L(c)-R(c)]$) | fails the curve check; the test asserts the term exceeds 0.1 at some cell, since it vanishes at $s_1=s_2$ |
| T7 | **targeting witness**, on the six-cell law with `TableOutcome` and the oracle $g$: the test first asserts the span ranks above; every TMLE estimate (single risks, calibrations, paired, both scales) then equals the exact functional to $10^{-8}$ under `tol=1e-12`, while the untargeted plug-in misses by more than $10^{-2}$ | (a) the $S_{6B}$ column dropped from the span; (b) the log-ratio fluctuation with contrast numerators $(c_t,-c_t)$ in place of $(c_t,c_r)$; (c) the log-ratio calibration columns frozen at the initial $\beta$ (no alternation), on the paired and on the single fit. Each is applied by `monkeypatch` and must miss by at least $10^{-3}$; the computed misses are 0.0084 or more |
| T8 | **one-step identity**, on the six-cell law with `TableOutcome` and `g_bounds=(0.45, 0.55)` (both nuisances wrong): the substitution equals `_one_step_estimates` at $(\bar Q^*,\tilde D^*)$ to $10^{-8}$, and differs from the initial one-step by more than $10^{-2}$ (computed 0.060) | a clever covariate with untruncated $g$ while $\tilde D^*$ reads the truncated one (as the targeting-curve check): breaks the identity by 0.212 |
| T9 | **bounds**: on a binary law with a near-positivity cell, $\tau^*\in[-1,1]$ and $\bar Q^*_t+\bar Q^*_r>0$, while the initial $D_t+D_r<0$ on some row (the witness that the one-step loss is nonconvex there); the TMLE calibration's gradient is 0 and its Hessian positive definite | a one-step calibration in place of the projection of $\bar Q^*$ |
| T10 | missing outcomes: on `tests/discrete_law_mar.py`, the paired curve equals `law.contamination_eif`, both scales (extends `test_conditional_contrast.py:599-634`) | dropping $1/\Pi$ fails by more than 0.05 |
| T11 | weights: integer weights equal the duplicated frame, paired, both scales | weights dropped from the mass or the curve |
| T12 | clusters: the paired SE is the cluster-summed curve with $G/(G-1)$. 20 clusters: status `influence_curve`, `reference_df` 18, half-width $t_{0.975,18}\times$SE. 5 clusters: status `few_cluster_plugin`, df 3. 2 clusters: status `no_cluster_variance_plugin`, no interval, and no `ValueError` from `cluster_reference_df`. Each case with an interval asserts its half-width exceeds $1.96\times$SE | the row-level SE; the shipped normal reference; a status from the wrong threshold |
| T13 | every refusal of section 1, before any learner (`NeverFit` spy, `test_conditional_contrast.py:62-65`), with its text | — |
| T14 | support: each measured key reads `supported` with its study slug; each departure (weights, clusters, missing, three arms, `cross_fit=False`, a continuous log ratio, a known-mechanism log ratio) reads `experimental` with its reason; a paired row in a single-only configuration reads `experimental` while its singles read `supported`. A registry test asserts that each cell named in `SCORE_ASSESSMENT_MEASURED` exists in its study's `PROPERTY_CELLS` and passed in the committed `properties.csv` | a table that names a cell no study ran |
| T15 | the refactor is bit-neutral: the pre-refactor arrays captured at `f22208d8` (section 3.1) equal the branch head's under `np.array_equal`, on the non-oracle fixture and one cell-H replicate, recorded in `rows/X97/progress.md`. The committed suite keeps `tests/unit/test_targeting_curves.py` green, including its non-oracle identity tests (`:424-475`), where $\epsilon\neq0$ | a refactor that moves the curve. Committed arrays are not used: a test must tolerate rounding changes from floating library versions (`CLAUDE.md`, "Tests and tooling"), so the bit-equality check is a one-time record |
| T16 | `summary()`, `to_frame()` and `__repr__` structure, single and paired | — |
| T17 | failure path: with the outer-round cap monkeypatched to 1 on the six-cell law, where $\beta$ moves between rounds, the log-ratio assessment raises the `DataError` of 2.4 | a loop that returns an unsettled $\beta$ |
| T18 | reduced-span acceptance (rev 2.2, S2): on the witness draw of T7a, the accepted fit's every original score equation meets `scaled_var`, its span record reads `reduced >= 1`, and its estimates read `experimental` with the reduced-span reason. A monkeypatched acceptance that skips the score test, with the bound loosened so that a dropped equation's score exceeds its threshold, must be refused | a retry that accepts on the geometric bound alone; a reduced fit that reads `supported` |

The existing Gâteaux, mutation and calibration tests of the single path
(`test_conditional_contrast.py:585-679`) keep passing unchanged: with oracle nuisances on the
exact law $\epsilon=0$, so TMLE and one-step coincide there. That is why T2, T7 and T8 exist,
and why they run on the unsaturated six-cell law.

## 5. Studies

### 5.1 The `score-assessment` study (new, gated)

Files: `tests/studies/score_assessment.py` (declaration and driver),
`tests/studies/score_assessment_properties.py`, `tests/studies/score_assessment_pilot.py`,
`tests/canonical/score_assessment/regenerate.py` (declared run; red-cell reading in its
docstring), `tests/unit/test_score_assessment_design.py` (design numbers), the method-evidence
page, the cell descriptions in `tests/studies/evidence/descriptions.py` (beside `:1184` and
`:7469`), and the study's registration in `tests/studies/evidence/registry.py` (`:727`). Seeds
`20261297` and `20261298`, which no file under `tests`, `src` or `docs` holds; each group draws
from its own labelled stream, the pilot from its own.

**Laws** (reused):

- `assess`/`crr` and `trial`: the `conditional-projection` laws
  (`tests/studies/conditional_projection.py:109-121, 199-256`): $W\sim U(-1,1)^3$, binary $Y$,
  $\operatorname{logit}\mu(a,W)=-0.3+0.6W_1-0.4W_2+a(0.3+0.5W_1+0.4\sin\pi W_3)$,
  $\operatorname{logit}g=0.4W_1-0.5W_2+0.3W_3$, or $g=0.5$ declared known (`trial`). Learners: its
  `spline` set (spline GLM per arm, logistic $g$).
- `noweight_law` with the `declared_noweight` learner (`conditional_projection.py:124-126,
  177-191`): $\operatorname{logit}g=2.5W_1$, outcome logit error $1.5(W_1^2-1/3)$ in arm 1 and
  $-W_1$ in arm 0, a correct-family logistic $g$.
- `H`: the `targeting-curves` continuous law (`tests/studies/targeting_curves.py:98-182`):
  $\tau=1+W_1$, $Y=0.5W_1-0.5W_2+W_3+A\tau+0.25\varepsilon$, $\operatorname{logit}g=0.5W_1-0.5W_2+0.25W_3$,
  spline-per-arm linear outcome learner, logistic $g$, `q_bounds=(-12, 12)`.

Truths: closed form on law H; Gauss-Legendre quadrature (48 nodes per axis, as
`conditional_projection.py:277-283`) on the binary laws, with its quadrature-error check.

**Groups and cells.** $R_{\mathrm{cal}}$ is the calibration replication count of the sizing below
(provisionally 4,000). Provisional numbers come from my quadrature of the stated formulas; the
design test recomputes every one.

| group | law, $n$ | R | scale | scores | gated cells | controls (must fail) |
| --- | --- | --- | --- | --- | --- | --- |
| `paired_2k` | `assess`, 2,000 | $R_{\mathrm{cal}}$ | difference | $S=0.2+0.3W_1$, $S_B=S+0.15\sin\pi W_3$; $\psi_{12}=0.0022$ | 7 calibration rows: both scores' three parameters and the paired row | `unpaired_se` on the paired row: SE $\sqrt{V_1+V_2}$ ignoring the covariance; SE ratio 3.03 must lie above the band |
| `paired_trial_2k` | `trial`, 2,000, $g$ known | $R_{\mathrm{cal}}$ | difference | as `paired_2k` | 7 calibration rows | — |
| `paired_cont_2k` | H, 2,000 | $R_{\mathrm{cal}}$ | difference | $S=1+0.8W_1$, $S_B=S+0.3W_3$; $\psi_{12}=-0.03$ exactly | 7 calibration rows | `unpaired_se`: ratio 4.40 |
| `equal_cont_2k` | H, 2,000 | $R_{\mathrm{cal}}$ | difference | $S=1+1.5W_1$, $S_B=1+W_1+0.5W_3$: $S-\tau$ and $S_B-\tau$ are $0.5W_1$ and $0.5W_3$, so $\psi_{12}=0$ exactly with both curve terms nonzero | the paired calibration row, and `type_i_error` of the Wald test of 0 (**size**) | `no_residual_se`: the curve without its residual term; SE ratio 0.246 must lie below the band |
| `power_cont_2k` | H, 2,000 | 1,000 | difference | $S=\tau+cW_3$, $S_B=\tau$; $\psi_{12}=c^2/3$; $c=0.13$ gives exact-law power 0.904 | `power` of the Wald test of 0 | — |
| `single_crr_2k` | `crr`, 2,000 | $R_{\mathrm{cal}}$ | log ratio | $S=0.15+0.25W_1$, no compare | 3 calibration rows | — |
| `paired_crr_2k` | `crr`, 2,000 | $R_{\mathrm{cal}}$ | log ratio | $S$ as above, $S_B=S+0.2\sin\pi W_3$; $\psi^L_{12}=0.0019$ | 7 calibration rows | — |
| `paired_dr_4k` | `noweight_law`, declared wrong $\bar Q$, 4,000 | 1,000 | difference | $S=0.2+0.3W_1$, $S_C=0.1+0.1W_1+0.4W_1^2$ | `bias` (positive): the paired row and both single risk differences | `untargeted`: the plug-in at $\bar Q^0$; displacement $-7.2$ of its own SD |
| `paired_crr_dr_4k` | as above | 1,000 | log ratio | $S=0.15+0.25W_1$, $S_C=0.05+0.1W_1+0.4W_1^2$ | `bias` (positive), as above | `untargeted`: displacement $-4.1$ of its own SD |

Each control targets one failure: `unpaired_se`, an interval that treats the two scores as
independent (the reason a paired row exists); `no_residual_se`, a paired curve without its
augmentation term, on the one law whose paired curve is half augmentation; `untargeted`, an
estimator without the fluctuation, on a law where only targeting removes the outcome
regression's error. The DR groups claim bias and not calibration: with a wrong $\bar Q$ and a
parametric $g$, the $g$-estimation term is first order and mean zero, so the plug-in variance can
be conservative (the projection effect of `guide/linear-remainder-audit.md`). Their coverage is
published ungated, as `conditional-projection` does for its ladder. The scores of the DR groups
differ from `paired_2k`'s on purpose: $S_C$ loads on $W_1^2$, the shape of the declared outcome
error, so the untargeted displacement is $-7.2$ of its own SD. With `paired_2k`'s scores on the
same law it would be $-0.70$ of its own SD. Both clear the 0.33 threshold, and the chosen
scores leave a margin that survives the pilot's uncertainty. The one-step at the initial fit is published ungated on every calibration
group (section 2.5).

**Primary phase.** `paired_2k`'s paired row, 2,000 replications on the primary stream, with the
framework's primary verdicts.

**Sizing** (`guide/studies.md` "Sizing"):

- Calibration: `tests/studies/repeated_sizing.calibration_replicates` (`:725`), the arm-pooled
  predictive rule, at the pilot's SE ratios: the smallest multiple of 400 with family-wise pass
  probability at least 0.95 over the 32 gated calibration rows. Under perfect calibration the
  per-row probability of `calibration_pass` (`repeated_sizing.py:281`) is 0.9767 at 2,400, 0.9992
  at 3,600 and 0.9998 at 4,000, and the independent-rows lower bound for 32 rows is 0.976 at
  3,600 and 0.9927 at 4,000 ($0.99977^{32}$). Hence the provisional $R_{\mathrm{cal}}=4{,}000$; the pilot can raise
  it. It is computed here, not copied (`conditional-projection` uses 4,800).
- Power: true power 0.904 at $n=2{,}000$, $R=1{,}000$; the probability that the 99%
  Clopper-Pearson lower end reaches 0.80 is $>0.9999$ (0.94 even at a true power of 0.85).
- Size: at $R_{\mathrm{cal}}=4{,}000$ the 99% upper end stays at or below 0.10 with probability
  $\approx1$ for a true size up to 0.07.
- Controls: `calibration_control_probability` (`repeated_sizing.py:352`) is $\approx1$ at ratio
  0.246; the mirror computation for ratios 3.03 and 4.40 above the band is $\approx1$; the
  untargeted displacements need 0.33 own-SD units (0.25 plus the 99% half-width $2.576/\sqrt{1000}$)
  and read 7.2 and 4.1.
- Bias rows: the half-width 0.081 leaves the positive rows a pass probability $\approx1$ at zero
  bias. **Superseded by rev 2.2 (B1):** each positive bias row is priced at its theory bias, not at
  zero, with at least 0.99 per row, and $R_{\mathrm{BIAS}}$ is the smallest multiple of 400 that
  achieves it (about 1,600).
- **Rev 2.2 (B2).** The three single-score log-ratio rd rows form their own pool group, with the
  committed oracle reference as their declared finite-sample prediction, and the n rule of the
  Rev 2.2 section decides before the run whether the two log-ratio calibration groups stay at
  2,000 or move to 4,000. The declaration's $R_{\mathrm{CAL}}=7{,}600$ (`progress.md`) is
  recomputed from the 2,400-draw pilots.

**Pilot.** 2,400 fits of **every** calibration group on the pilot stream (rev 2.2, S3; the
first declaration used 800, then extended `paired_2k` alone), committed as
`tests/studies/score_assessment_pilot.csv` (SE ratios, kurtosis, seconds per fit, failures), at
the code of the declaration commit, before it. Beside it is the oracle reference,
`tests/studies/score_assessment_oracle.csv` (Rev 2.2). Then the design review of the new
declaration, then a smoke of two replicates per group that also runs the driver's verdict path.

**Comparator.** None. EconML 0.16.0's `RScorer` and `DRTester` (section 0) score one model at a
time with no interval and no paired risk; grf's paired comparison is of a ranking functional
(X92 reading). No R was available to check further. A zero-row equivalence artifact records the
absence, and the evidence reads "no comparator".

**Red-cell reading** (declared in the regenerate docstring before any run): the
`guide/studies.md` rule. A red calibration row is finite-sample only when its 99% SE-ratio
interval contains 1, its coverage interval contains 0.95 and the diagnosis finds no defect; it
then goes to `reporting` with an owner. A red `type_i_error` or `power` cell, or a red positive
bias row, is a defect suspect: the power and the truths are exact-law numbers. A control that
does not fail is a red of the study, and the claim of the cell it guards is withheld until the
control is repaired under a fresh declaration. No replicate count, law, learner, margin or seed
moves after a verdict. **Rev 2.2 (S4):** one declared exception to "defect suspect". A red on a
single-score risk-difference row, bias or SE ratio, is finite-sample when its excess has the
predicted sign, its 99% interval contains the declared prediction (the analytic bias, or the
oracle SE ratio of `score_assessment_oracle.csv`), and the diagnosis finds no defect. It then goes
to `reporting` with an owner.

**Budget** (single-thread seconds per fit are provisional, from the shipped 0.30 s of
`assess_score_2k` plus the fluctuation; the pilot measures them):

| item | fits | s/fit | CPU-h |
| --- | --- | --- | --- |
| `paired_2k`, `paired_trial_2k`, `paired_cont_2k`, `equal_cont_2k` | 16,000 | 0.30 to 0.35 | 1.5 |
| `single_crr_2k`, `paired_crr_2k` | 8,000 | 0.45 to 0.50 | 1.1 |
| `power_cont_2k` | 1,000 | 0.35 | 0.1 |
| `paired_dr_4k`, `paired_crr_dr_4k` | 2,000 | 0.55 to 0.75 | 0.4 |
| primary | 2,000 | 0.35 | 0.2 |
| pilot | 4,800 | 0.4 | 0.5 |
| **total** | | | **3.8** |

About 1 hour of wall time on the 4-core cloud runner; budget 8 CPU-hours (twice the estimate).
The pilot measured 0.06 to 0.167 s per fit, and the declaration's total was about 1.9 CPU-h at
$R_{\mathrm{CAL}}=7{,}600$. Rev 2.2 puts it at about 2.3 to 3.8 CPU-h (section "Rev 2.2").

### 5.2 Rerunning `conditional-projection` under a fresh declaration

The group `assess_score_2k` calls `assess_score` (`tests/studies/conditional_projection.py:889-890,
914-915`), and its three cells (`docs/technical-reference/method-evidence/conditional-projection.md:89-91`)
measure the one-step, which this PR replaces. That is a result-determining change
(`docs/development/method-benchmarking.md:579-600`, "What makes a study stale"), so the study
must be rerun before the PR registers.

**Route: the full declared run of `conditional-projection`**, about 51 CPU-hours, of which
`weighted_sl_2k` is 3,600 × 43.8 s = 43.8 CPU-hours. It goes to the local Study queue (16 cores,
about 3.5 hours of wall time; on the 4-core cloud runner it would take about 13 hours). The
targeted rerun of rev 1 is withdrawn, because none of its three conditions holds:

- *Unchanged path.* The artifacts were written at `00a9c839` (`manifest.json`
  `cleverly_commit`), 543 commits before `f22208d8`. The projection's own path has changed since:
  969 insertions and 392 deletions, including `super_learner.py`, which `weighted_sl_2k` uses.
  Rev 1 argued only from this PR's diff.
- *Stack.* The run recorded numpy 2.5.3 and pandas 3.0.5. A fresh install resolves 2.5.4 and
  3.1.1.
- *Tooling.* `declared_run.py` takes only `--output`, `--jobs` and `--fresh` (`:159-161`). Its
  cache key hashes the tree, and no committed manifest carries an inherited-phase record, so a
  targeted rerun would need new harness code and its own review.

The full run also refreshes every group computed 543 commits ago. Cost does not decide the route
(Eric's rule). The full run is the sound route on its merits.

**Fresh declaration** (findings 4 and 8), one commit before any run:

1. *Pilot.* `python -m tests.studies.conditional_projection_pilot --raw <scratch> --jobs <nproc>
   --groups assess_score_2k`, then `--summarize`. It runs the TMLE `assess_score` without
   `compare=` on the `assess` law at 2,400 replications, which `test_conditional_projection_design.py:234-243`
   requires of every GLM pilot row (`REPLICATES = 2_400`): about 2,400 × 0.35 s ≈ 0.25 CPU-hours.
   `--summarize` writes only the groups found in the raw directory
   (`tests/studies/conditional_projection_pilot.py:127-131, 184-185`), so it writes to a scratch
   CSV, and its three rows are spliced over lines 32 to 34 of the committed
   `tests/studies/conditional_projection_pilot.csv`, which hold one-step ratios; every other row
   stays byte-identical (re-review N1). The `score-assessment` pilot's `paired_2k` rows cannot stand in
   for them: they come from a different fluctuation, along span $\{1,S,S_B\}$ instead of
   $\{1,S\}$.
2. *Design test.* `tests/unit/test_conditional_projection_design.py` recomputes the arm-pooled
   family pass probability at $R_{\mathrm{GLM}}=4{,}800$ (`conditional_projection.py:452`) from
   the new rows, and updates its asserted values (`calibration_family_pooled`, now 0.962, and the
   per-pilot family). If the pooled family falls below 0.95, the declaration raises
   $R_{\mathrm{GLM}}$ to the smallest multiple of 400 that restores it (`guide/studies.md`,
   "Sizing"), and the budget rises with it. Nothing is copied from rev 1's numbers.
3. *Reading.* `tests/canonical/conditional_projection/regenerate.py`'s docstring keeps its
   red-cell reading. It gains a paragraph that names the change (`assess_score_2k` now measures
   the TMLE of X97, replacing the one-step), gives its reason (section 2.4), and states that the
   three pilot rows were re-read on the TMLE.
4. *Design review.* The review of `guide/studies.md` step 2 (`guide/step-prompts.md` section 7)
   reads the declaration before any run; its findings are fixed first. Then a smoke run with two
   replicates per group (`--replicates 2`, scratch output).

**Queue item.** The row thread files a `TRACKER.md` "Study queue" row (the next free queue
number):

- row and study: X97 / `conditional-projection` full declared run;
- branch and commit: the X97 implementation branch at the pushed declaration-plus-code commit;
- command: `OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
  NUMEXPR_NUM_THREADS=1 python -m tests.canonical.conditional_projection.regenerate --output
  <empty scratch dir outside the repo> --jobs 16`. The study has no comparator, so
  `--reference-jobs` does not apply, and the declared run refuses any flag other than
  `--output`, `--jobs` and `--fresh`; it resumes from its own checkpoints after a stop;
- budget: 60 CPU-hours (the module's estimate is about 51, plus the slower TMLE fits of
  `assess_score_2k`), or more if the declaration raises $R_{\mathrm{GLM}}$;
- reading: the `regenerate.py` docstring at that commit;
- status: `queued`.

The local queue runs fix studies first (TRACKER "Fixes first", Eric 2026-11-11), so this item, and
X97's merge, wait behind every queued fix study. Following `guide/studies.md` ("Run a long
regeneration once, last"), the item is filed only after every change that could move the study's
inputs has landed on the branch. The stack is not pinned: a full run records the stack it ran on
in its manifest.

## 6. Docs

| page | change |
| --- | --- |
| `docs/technical-reference/conditional-effects.md` | "What this solves" table row of the external score (`:17`): TMLE, paired row. "Remainders" (`:108-123`): the score paragraph of 2.6. "External scores" (`:205-230`): rewritten for the TMLE, the paired risk and its two scales, the arm-specific log-ratio weights, the KL reading, the one-step's role, the in-sample and out-of-fold limits, the selection caveat. "Weights, clusters and missing outcomes" (`:358-364`): the assessment inherits them, with the few-cluster rule. "Refusals" (`:394-420`): the new rows. "Status and evidence" (`:422-476`): the `score-assessment` study, the measured-configuration table, and the sentence that the external-score check reads experimental (`:440`) |
| `docs/technical-reference/method-evidence/score-assessment.md` | new, from the registered results; it names the declared commit (rev 2.2, S1), states the best-constant term and its measured size, the reduced-span counts and their coverage, the n of the log-ratio rows, and that the law-H rows whose S is linear in $W_1$ cannot see the plug-in part of the calibration curve, which the binary groups cover (N1); and added to the toctree of `docs/technical-reference/method-evidence/index.md` (`:90`), without which `nox -s docs -W` fails |
| `docs/api/results-assessment.md` | `:41` and `:57`: the `ScoreAssessment` entry and `assess_score`, with the paired row and the new fields |
| `docs/technical-reference/method-evidence/conditional-projection.md` | every row from the full rerun's artifacts (rows `:89-91` now measure the TMLE); the limitation at `:216`; the manifest and run-log links |
| `docs/technical-reference/method-evidence/validation-grid.md` | a `score-assessment` row; the conditional-projection row's "the score check on one scale" (`:82`) |
| `docs/technical-reference/index.md` | row `:35` (external-score check), and a row for the paired comparison |
| `docs/technical-reference/evidence.md` | a section "Assessment and comparison of external scores", on the pattern of "Targeting curves of a priority score" (`:552-564`), listing T1 to T17 and the study |
| `docs/technical-reference/natural-extension-verdicts.md` | row (au), section 2.7, verdict "shipped", owning row the "External scores" section |
| `docs/user-guide/conditional-effects.md` | "Check a score fitted elsewhere" (`:192-215`): a `compare=` example and paragraph (what the paired number means, its sign, that both scores must come from other data, that the interval is for one pair named in advance), the status label, and one sentence that the column's own numbers can differ slightly with and without `compare=`, both valid (2.4) |
| `docs/references.md` | the arXiv:2402.01972v2 entry (`:2652-2662`): `assess_score` estimates the risk at a fixed function and the paired difference by TMLE; no new source |
| `docs/roadmap.md` | a new section `### X97. Paired risk comparison of two external CATE scores` under "Detailed implementation contracts", after X92: the TMLE conversion and the paired comparison, state "shipped" with the study result, and one sentence that cross-validated selection of a CATE learner by a DR or EP risk was considered and dropped (`guide/decisions.md`, 2026-11-11). It lists no open gaps, since no B refusal names X97 (finding 10). A milestone-table row: "after beta \| paired risk comparison of external CATE scores \| preprint support read first-hand (Theorem 1) and linearity \| the shipped `assess_score` and pooled fluctuation \| X97". A Red-cell owners row only if a cell ends red |
| red-cell ledger | only if a cell ends red |

Then the documentation procedure: `python -m tests.prose`, judge every finding,
`python -m tests.prose --update`, record `accepted: <reason>` for each retained finding in
`tests/prose-report.md`, and `nox -s docs` before handoff. Grep `docs/` and `tests/` for
`assess_score`, `one-step`, `ScoreAssessment` and "external score" and update every hit the change
makes false. `ep-assessment.md:154` and `ep-cate.md:306` stay true. Where a page cites EconML,
it names the version read: 0.16.0 for `RScorer`, and v0.17.0 for `DRTester` (the X92 reading).

Tests outside the new module that the change reaches (finding 7):

- `tests/unit/summary_fixtures/conditional.py:127-252`: `read_score_assessment` reads the new
  METHOD line, the `score` column and the status column;
- `tests/unit/test_estimator_contract.py:537`: the `"ScoreAssessment": "field"` entry meets the
  new fields;
- `tests/studies/evidence/descriptions.py` and `tests/studies/evidence/registry.py`: section 5.1.

## 7. Order of work

0. Capture the pre-refactor arrays at `f22208d8` (section 3.1).
1. `_pooled_targeting.py` and the `targeting_curves` refactor; the T15 equality record in
   `rows/X97/progress.md`.
2. The TMLE `score_assessment`, `compare=`, the refusals, the two defect fixes, the support
   table pointing at the planned cells, the summary.
3. Tests T1 to T17; fast suite (`pytest -q -n auto --dist loadgroup`).
4. Study declaration, pilot, design test with computed numbers; design review
   (`guide/step-prompts.md` section 7); fix findings; smoke with two replicates per group.
   Rev 2.2: the first declaration (`3c00484`, then `8fb90bd`) was reviewed. Next, in order: the
   S2 acceptance test and T18; the 2,400-draw pilots of every calibration group; the oracle
   reference; the design-test changes for B1, B2 and the n rule (applied, and a new pilot if
   it moves n); the S4 route in the `regenerate.py` docstring. Then one new declaration commit,
   named in `progress.md`, and a short design review of the changes before the runner brief.
5. Push the branch; a runner brief for the `score-assessment` declared run (cloud), read and
   register it.
6. The `conditional-projection` declaration of 5.2: pilot, design test, `regenerate.py` docstring,
   design review, smoke. Once nothing else on the branch can move the study's inputs, file the
   local Study queue item. It runs after the queued fix studies.
7. Read both studies' gates, route any red cell, register, commit artifacts, finalize T14 against
   the committed `properties.csv`.
8. Docs, roadmap, prose ledger, `nox -s docs`, fast suite; PR. The PR merges only after the
   `conditional-projection` rerun registers.

Steps 4 to 6 need step 2 merged into the PR branch at a pushed commit (the run guard needs a
clean tree at a pushed HEAD). The `score-assessment` run does not wait for the queue. The
`conditional-projection` run goes last, so it runs once.

## 8. Open questions

1. **More than two scores (a fixed-dimension stack with a simultaneous band) in B?** Rechecked
   now that part C is dropped. Rev 1 deferred it to part C's sources, and that reason is gone.
   The extension qualifies on theory: the stack of $K(K-1)/2$ paired curves is fixed-dimensional,
   and a max-$t$ critical value from its covariance gives a joint band. It would be the valid way
   to choose among $K$ pre-trained scores named in advance. It is a different claim from B's,
   though: a joint statement over all pairs, which licenses picking the best score. That claim
   needs its own simultaneous critical value, which the assessment does not build, and a study
   of simultaneous coverage. Recommendation: **not in B.** Refuse a sequence with the text of
   section 1, naming no follow-up row. Eric decides whether a $K$-score comparison should become
   a row of its own.
2. **Targeted rerun or full rerun of `conditional-projection`?** Resolved by finding 3: the full
   declared run under a fresh declaration, on the local queue (5.2). The alternative of keeping the
   single-score path a one-step is rejected on statistical grounds (2.4).
3. **Expose the initial one-step on the result?** Recommendation: no; a private helper serves the
   identity tests and the study column.
4. **Result shape.** Recommendation: one `ScoreAssessment` with `compare`, `compared` and the
   paired row in `estimates`, as `TargetingCurve` holds both scores; `to_frame()` gains a `score`
   column. The column's own rows can differ slightly with and without `compare=` (2.4), and the
   docstring says so.
5. **Should `targeting_curve` also refuse a fold targeting scheme and `cv_evaluation`?**
   `targeting_fit` reads only `fit.nuisance`, the bounds, the targeting spec and `cross_fit`
   (`targeting_curves.py:964-967, 1138, 1181-1182`), so it silently replaces those settings with its pooled
   fluctuation. Recommendation: yes, in this PR, with the same text; a refusal moves no estimate,
   so no study regenerates.
6. **One-sided test ("$s_1$ beats $s_2$")?** Recommendation: no; the two-sided Wald interval and
   p-value, as the rest of the library.
7. **Roadmap priority of X97.** Recommendation: tier 1b after X92, because it extends the same
   external-score tools; Eric decides.

## 9. Part C: dropped

Part C, cross-validated selection of the CATE final-stage learner by the one-step (DR) or EP risk,
is dropped (Eric, 2026-11-11 23:48Z, after the source read in `rows/X97/sources.md`). The only
theorem with an estimated nuisance in the loss is van der Laan and Dudoit (2003), UC Berkeley
Div. Biostat. WP 130, Theorems 1 and 2: unpublished, not worked out for the CATE pseudo-outcome
loss, benchmarked against the oracle at training size, and with no interval. Nothing covers the EP
risk. In Mahajan et al. (ICLR 2024) the best DR or TMLE selector is still about 56% above the best
candidate's PEHE on ACIC 2016. X97 ships part B alone. The multi-score refusal text in section 1
names no follow-up row.
