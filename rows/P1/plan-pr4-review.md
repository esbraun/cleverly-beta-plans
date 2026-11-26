# Review of `plan-pr4.md` (rev 1): P1 leaves the roadmap, and the hte3 comparator

Reviewer read: `plan-pr4.md`, `plan.md` 1.3, 1.4 and 6, `plan-pr3.md` 11 and Revision 2,
`progress.md`, `TRACKER.md`, `guide/process.md` ("Closing a row"), `guide/studies.md`,
`guide/decisions.md`; at cleverly-tmle `84c3d521` (worktree `/home/user/p1-pr4`): `CLAUDE.md`,
`docs/architecture-invariants.md` "Theory and comparators", `docs/development/method-benchmarking.md`,
`docs/roadmap.md` (header, `:205-245`, Eligibility, X50, X51, X62, X63, X82, P1, F5), the cited
`src/` sites and tests; hte3 cloned at `eac64673` (no clone existed at the paths I searched, so I
cloned it into the session scratchpad and read `R/Lrnr_cate_EP.R`, `R/Lrnr_crr_EP.R`,
`R/Lrnr_hte.R`, `R/hte3_Task_tx.R` and `R/utils.R`).

## Verdict: APPROVE WITH CHANGES

The split is sound and consistent with the process. The X91 row 40 precedent, `guide/studies.md`
("an R comparator item reads `pending (not blocking)`") and the invariant ("a planned comparator
study has not run" blocks nothing) all support it. The P1 inventory is complete for `roadmap=` and
`reopened_by=`. Open question 1 is right in principle, because an `IMPLEMENTATION_GAP` that a
natural extension closes does not belong in a future-investigation row. Before implementation,
4a needs B1 to B4: one code-path defect in the non-TMLE recode, two redirection texts that would be
false, and three owner assignments that contradict the records' own text. Before its design
review, 4b needs a decision on what "registration" means, because the plan's doc edits as written
would fail `test_method_evidence.py`. The rest are should-fix and minor items. None needs another
plan review if applied as stated.

## Inventory check (task a)

`grep` of `src/` for `roadmap="P1"` gives 21 literals, and every one is in 2.1 or 2.2:
`effect_modification.py:101, 115, 177, 213, 241, 253`; `assessment.py:412, 903, 5820`;
`drtmle.py:369, 379, 392, 401, 411`; `ctmle.py:1196, 1206`; `omitted_variable.py:694`;
`study.py:6410`; `learned.py:2808`. There is one `reopened_by="P1"` (`_inference_status.py:681`), with
its two prose mentions at `:667` and `:674`. The docs links to `#p1-ep-learner` are only
`roadmap.md:132`, `inference.md:316` and `validation-methods.md:951`. The `roadmap P1` cells are
in `conditional-effects.md:803-828` and `scope-and-refusals.md:93`. No notebook, user-guide page or
README names P1. The roadmap's red-cell owners table names no P1 row. Gaps are listed in B3, S6
and M1 to M3.

## Blocking for 4a (apply before implementation)

**B1. The non-TMLE `else` branch also catches `riesz_tmle`, and `drtmle` and `collaborative_tmle`
when `model=None`.** In `study.py:6383-6413` the loop sends every record other than `tmle` and `ep`
to the `else` branch. The same happens to `collaborative_tmle` and `drtmle` when `tmle_refusal is not
None`, that is, `model=None` or a CV-sized sieve. Today `riesz_tmle` therefore reads the P1 gap,
not its R1 record. 2.1 says it "keeps its own R1 record", but no branch keeps it. With the new
text, the `drtmle` record at `model=None` would read "drtmle has no projection target ... The
package fits a conditional contrast by ... method='drtmle'", which contradicts itself. Change:
add explicit branches. `riesz_tmle` keeps the record built at `:6234-6243`. Note that R1's catalog
(`roadmap.md` R1 table) lists `MSMProjection` but no `ConditionalContrast`, so check that the R1
text still applies, or redirect it like the others. `collaborative_tmle` and `drtmle` with
`tmle_refusal is not None` carry `tmle_refusal` itself (`TMLE_WITHOUT_MODEL_REFUSAL` or
`TMLE_CV_SIEVE_REFUSAL`, both `INVALID_DECLARATION`). Only the seven names in 2.1 get the
`API_REDIRECTION`. Extend the 2.5 test to `model=None` and to a CV sieve: `drtmle` and
`collaborative_tmle` read the TMLE refusal, `riesz_tmle` reads its own record, and the seven read
the redirection. Optional: `gcomp`, `ipw`, `parametric_gformula` and `atmle` already arrive with
true non-gap records (`BASELINE_POINT_REFUSAL` and `IPW_POINT_REFUSAL`, both `API_REDIRECTION`;
`ATMLE_POINT_REFUSAL`, `INVALID_DECLARATION`). Keeping those records is simpler and equally true.

**B2. R-curve-ep and the projection-curve redirection would point to calls that refuse.**
`API_REDIRECTION` means "the feature exists through another argument ... a working call"
(`_refusal.py:44-46`, `scope-and-refusals.md:33`). The curve sensitivity rows cover every operation
in `_STRUCTURAL_SENSITIVITY`: `omitted_confounding`, `robustness_value`, `elements`, `benchmark`,
`simulated_confounding`, `contour`, `evalue`, `missingness`, `tipping_gamma` and `marginal_bounds`.
On the producing projection fit, `missingness`, `tipping_gamma`, `simulated_confounding` and
`marginal_bounds` refuse (R9, which this PR sends to X82). `evalue` refuses except for the
log-ratio constant (R-evalue-slope). The omitted-variable rows refuse on the log ratio
(R-ovb-ratio, X82) and with strata (R-ovb-strata). So:

- the EP text "The projection on the same basis is the estimand these analyses are defined for" is
  false for six of the ten operations, and conditionally false for four;
- the projection-curve text ("Run {operation} on the fit that produced the curve") redirects to a
  refusal for the same operations;
- "An EP curve carries no influence curve, so it has no truncation curve" states as a consequence
  what is a design choice. A point-only truncation curve of the EP debiasing is computable. What
  the package's truncation curve needs is an interval at each bound.

Change: resolve each curve row per operation. Where the producing fit's row for that operation is
available (for a projection curve), or the same-basis projection's row is available (for an EP
curve), emit the redirection. Otherwise carry that fit's own refusal record: its code, roadmap and
text, prefixed for an EP curve by one sentence that the EP curve itself has no influence curve.
Reword the EP truncation text to: "The truncation curve reports an estimate and its interval at
each bound, and an EP curve has no interval. The projection on the same basis has both." The
redirection to the projection is honest only as "a related estimand". On the difference scale
with a fixed sieve and the least-squares final stage, the EP curve and the projection target the
same best approximation in that basis. With a CV size or a declared learner they do not. Say so
in `conditional-effects.md`, not in the refusal. Add to the split witness (2.5) one row per
outcome: a redirected operation, and one that carries the producing fit's X82 record.

**B3. Three records go to a main item although their own text says a derivation is missing.**
The roadmap's test for a future-investigation claim is an argument of a new kind
(`roadmap.md:207-211`). F5 already holds the DR-TMLE and C-TMLE claims of exactly this form ("No
read source derives them"; "each candidate g of the collaborative search defines a different
parameter"). Three of the 2.2 records state the same:

- R-dr-ratio (`drtmle.py:362-370`): "would regress on a target the fit changes, and no derivation
  here covers that". The weight $\mathrm{expit}(\varphi^\top\beta)$ is not known, so BCLG
  Theorem 1 with a known weight (`plan.md` 1.4 (c)) does not carry it.
- R-dr-bivariate (`:373-380`): "no derivation here says what it must condition on".
- R-ct-strategy (`ctmle.py:1188-1197`): "a selector path chooses its treatment model by the loss
  of the arm means, and the shared design's vector mechanism has no derivation for a weighted
  target". X51's own scope says a path that needs its own derivation is out of scope.

Change: move these three to F5, as kept claims of kind asymptotic (the two DR-TMLE records) and
regularity (the C-TMLE selector and shared design). If the plan holds that they are natural
extensions, it must write the Eligibility record for each part (base locator, steps, standard
results) and reword the refusal texts, because the texts would then be false. The other 2.2
assignments are consistent with the definition, and I agree with them: R-dr-missing, R-dr-strata,
R-dr-one-step and R-dr-tools to X62 (h); R-ct-data to X51 (f); R9 and R-ovb-strata to X82;
R-int-strata, R-ep-int and the CDE tools to X63 (e); `reduced_regression_plugin` to F5;
EP theory to F42. A weaker point: `CTMLE_CURVE_TOOLS_REFUSAL` is a diagnostic tool, not a further
C-TMLE target. It fits X62 (h), beside R-dr-tools, better than X51. My answer to open question 1
is therefore yes, with B3 applied. The alternative (everything to F42) would make F42 hold
implementation gaps that a natural extension closes, which the roadmap's definition excludes, and
it would label them theory-blocked.

**B4. The F42 grid row misstates the optimal-value fit.** "the optimal value with a declared final
learner refuses its interval" is false. `ep_rule_condition` (`learned.py:2756-2809`) is a support
*condition*, appended in `tmle.py:4162-4166`, and the fit runs with its interval labelled
experimental (`test_learned_rule_ep.py:602-610`). Change it to "reads experimental". The same
error does not appear in the F42 contract row, which is correct.

## Should-fix

**S1. Add the X82 row for R-ovb-ratio.** PR 3 shipped `IMPLEMENTATION_GAP` X82 for the
omitted-variable bound of a log-ratio coefficient (`plan-pr3.md` 11.4), but X82's "Remaining linear
functionals" table (`roadmap.md:1932-1941`) has no projection row. "An MSM with a link other than
`identity`" is the precedent. Add "a log-ratio projection coefficient" beside the R-ovb-strata row
in 2.4, so that each refusal naming X82 has a row.

**S2. The "generic backstop" already exists.** `test_inference_status_registry.py:171-179` already
requires every `reopened_by` to have a roadmap heading, `"{id} in docs/roadmap.md"` in the reason
and `"{id} in the roadmap"` in the assessment note. `:196-208` requires `[id](` in the
`inference.md` row. Delete the bullet, or reword it as "existing check; it will fail until
`_inference_status.py`, `inference.md` and F5 move together".

**S3. Strengthen the guard test patterns.** As specified, the guard misses:
`roadmap ``P1``` in docstrings (`assessment.py:404`, `:5814`, `effect_modification.py:95`, the
"Returns" sections of the helpers being recoded); "`implementation_gap` naming P1"
(`conditional-effects.md:664`); and "outside P1" (`study.py:4632`, `effect_modification.py:70`,
`:85`). Better: for docs, flag every `\bP1\b` except an allow-list of provenance and family uses
(`P1 plan`, `P1 PR \d`, `family P1`/`families P1 and P2`, `Probe P1`, `P1 primary`). For `src/`,
add the backticked form and `outside P1`, and list the stale-claim sites explicitly in 2.3.
Optionally generalize it: any `\b[XFRP]\d+[a-z]? in (docs/roadmap\.md|the roadmap)` and
`roadmap ``ID``` must resolve to a heading. That catches every future removal without a
hand-kept `REMOVED` tuple.

**S4. State the comment policy and complete the 2.3 list.** `src/` holds 86 "P1 plan / P1 PR /
P1 part / (P1)" mentions. `roadmap-delivered.md` lets code comments name delivered items by ID, so
provenance citations ("R6 of the P1 plan", "P1 part (a)") may stay. Say so, so the implementer
neither sweeps 86 lines nor leaves stale claims. The stale claims, which assert that P1 *owns a
current refusal*, must change. 2.3 lists some of them. Add `study.py:4632` ("compositions outside
P1"), the "Returns ... roadmap ``P1``" docstrings (S3), and `_simulated_confounding_request.py:254`.
Do not touch `_support_rows.py:874` ("the ATE (P1)" is the support family).

**S5. The R8 sentence in "The EP learner" is false as drafted.** "The average of an EP curve over
a subgroup is the subgroup's ATE" holds for the true CATE, not for the estimated curve.
`plan.md` 1.4 (f) states the condition: the averaging function lies in every candidate span, at a
declared size. Write: "The average effect in a subgroup, which an average of the curve would
estimate, is fitted directly: `PointTreatment(..., strata=[s])` with `ATE()` gives one estimate per
level of a declared baseline column, and a projection whose basis holds the subgroup indicator
gives it as a coefficient." Note that a subgroup of a continuous modifier needs a derived column.

**S6. Tests the recode list misses.** `test_learned_rule_ep.py:607` asserts `"P1" in
estimate.support.evidence`, so it fails when `learned.py:2808` moves to F42. `test_cde_projection.py:372`
is listed. `test_simulated_confounding_attributable.py:331-338` holds test-local prose "(P1)" and
no assertion of `src` text, so update the wording but expect no failure. Grep for `"P1" in` as
well as `roadmap == "P1"`.

**S7. The `roadmap-delivered.md` row omits shipped parts.** Add the score check under weights,
clusters, missing outcomes, a pair of three arms and an in-sample ATE fit
(`score-assessment-compositions`), the pooled outcome regression and the Rademacher projection band
(`projection-evidence`). Link the roadmap at the last main commit before 4a merges, which still holds
the P1 section.

## 4b: settle before its design review

**C1. Decide what "registration" is. The doc edits as written would fail the fast tier.**
`test_method_evidence.py:3477-3500` ties each grid row's "canonical implementation compared" cell
to its own `StudyRecord`. `ep-cate` and `ep-crr` have `reference=None` and no `pending_reference`, so
their cells must say "none claimed", and `:3861` requires their pages to keep "no canonical
implementation is compared". 4.3's edits to `validation-grid.md:94-95` and to `ep-cate.md:18-22`
would fail both tests. Two coherent forms:

- (a) A new registered study `ep-hte3` with its own `StudyRecord`, grid row and evidence page,
  `reference="hte3"`, and `publication_policy` stated. A `gated` study with a red row fails
  `test_red_cell_ledger.py`, while `reporting` needs a red-cell owner, and no roadmap item can own a
  comparator red (P1 is gone; an F row cannot hold one). The `StudyRecord` needs `seed=`: decide
  whether it reuses the parent's (and check that nothing asserts unique record seeds), and how the
  harness's primary-row machinery, which pairs interval rows, treats a study with no interval.
- (b) A comparison artifact on the econml precedent (`test_structural_econml_parity.py`), with no
  `StudyRecord`. The parents' grid cells and pages keep "none claimed", and a sentence plus link
  reports the comparison. The fast tier gates the Dockerfile and runner hashes, and recomputes the
  readings.

(b) matches "a comparator never blocks" with the least machinery. (a) is what
`method-benchmarking.md` ("a second comparator needs a second registered study") implies. Either
way, state where a red reading is recorded and who owns it: a fix row is the only owner the
roadmap allows.

**C2. Sizing.**
- "Worst case correlation 0, so $\mathrm{SD}(D) \le \sqrt2 s$" is mislabelled. $D$ is the
  difference of the two oracle comparisons, so the worst case is correlation $-1$, giving $2s$,
  and $\sqrt2 s$ also assumes that hte3's spread equals `cleverly`'s. Call it a planning
  assumption, or use $2s$.
- Use each cell's own committed SD, not the 0.437 of an ungated code-law diagnostic row
  (`d3_complex_limited_4k__ep_misspecified`). The rescue cells read 0.367 and 0.365 (E7, E8),
  0.130 (C5) and 0.343 (C6) (`ep_cate`/`ep_crr` `properties.csv`). With $2s$ and $R = 150$ at
  $D = 0$, the pass probability is 0.915 for E7/E8 and 0.948 for C6, so $R = 150$ still clears
  0.90 under the true worst case.
- The planning value is $D = \log 1.1$ for ensemble cells but $D = 0$ for rescue cells, which is
  the regime where linear (Method 2) and logistic (Method 1) debiasing differ most, because the
  correction is large. Either justify $D = 0$ there, or size at $\log 1.1$ with a measured paired
  SD (C3).
- State the family pass probability over the 14 gated cells. Under the plan's own assumptions it
  is about 0.92, driven by the four rescue cells.

**C3. Add a cheap cloud pilot of $D$, with no R.** hte3's two debiasing steps are a few lines of
numpy on the exported nuisances: weighted least squares of $Y$ on $(2A-1)\varphi$ with offset
$\mu_n(A, W)$ and weights $1/\pi_n$, with ridge $10^{-8}$ (the CATE case), and per-arm weighted
logistic regression (the CRR case). Run them on a sample-min/max-normalized cosine basis. Thirty
replicates per cell give a paired SD and a planning mean for C2, and a planning number for M1.
The same code is an independent check of the R runner at the smoke: the R output and the Python
emulation should agree to about $10^{-6}$ per point.

**C4. M1 has no planning number.** M2 rests on the committed unit-weight reading (1.72, SD 0.34).
`ep-cate` has no committed unit-weight mutation, and two smoke replicates cannot show that M1
fails with high probability. Size M1 from C3, or demote it to reported and rely on M2 and the
targeting witness.

**C5. hte3 API details the runner and the brief must fix.**
- `cross_fit_and_cv` and `folds` are arguments of `make_hte3_Task_tx`, not of the learner
  (`hte3_Task_tx.R:65-70`). Supplied `pi.hat` and `mu.hat` become `LF_known` factors (`:173-188`).
- Column order is `sort(unique(A))`, so for $A \in \{0, 1\}$ the columns are $(\pi(0), \pi(1))$
  and $(\mu(0), \mu(1))$. Pin the order and pass `treatment_level = 1, control_level = 0`. Add an
  R-side smoke check that `task$get_nuisance_estimates("mu")` and `("pi")` equal the inputs.
- CRR: `Lrnr_hte` applies `transform_function = bounded_qlogis` to the base learner's predictions
  (`Lrnr_crr_EP.R:40-44`). So `Lrnr_sieve_ls` must predict on the probability scale for CRR, or the
  log CRR is transformed twice. It also receives `pseudo_weights` = $\mu_1^* + \mu_0^*$ from the
  task. That matches `cleverly`'s `logistic_newton(design, share, w * total)` (`ep.py:606-608`).
- `Sieve::sieve_preprocess` normalizes by the training sample's range. `Lrnr_sieve_ls` must keep
  that normalization (or the preprocess object) and apply it to the 20,000 prediction points.
  Prediction also needs a `for_prediction = TRUE` task, whose data carries placeholder
  `A`/`Y` columns.
- Check the column *set*, not only the count. At `interaction_order = 1` with `basisN = kd + 1`,
  verify from Sieve's index matrix that the columns are the constant plus the first $k$ cosines
  of each modifier. At d = 20, an uneven ordering would give a different basis with the same
  count. Write the index matrix at the smoke.
- `C1 to C4 | 100 each (C4 reuses 150 fits from C5, C6)` is self-contradictory. State C4's R.

**C6. Readings.** State that a red comparator reading is published red and that no test asserts
a pass. Consider giving the curve distance (reported) a declared diagnostic threshold. With
identical nuisances and near-identical bases, a large distance with both ISEs near the oracle is
the signature of a runner defect that the ISE readings cannot see.

## Minor

- **M1.** 2.2 line references drift slightly: `COMPOSITION_GAPS` is at `effect_modification.py:70-103`,
  CTMLE tools at `:228-237`, DRTMLE tools at `:240-250`, and the curve sensitivity helper at
  `assessment.py:5802-5824`. They are harmless, but the implementer should work from names, not
  lines.
- **M2.** `docs/technical-reference/conditional-effects.md:664` ("refuses each one as an
  `implementation_gap` naming P1") must be rewritten with B2's per-operation outcome, not only
  repointed.
- **M3.** The retired roadmap text "Other losses and contrasts need their own derivations" has no
  home in 2.4 or 3. Either add it as an F42 kept claim or say why it is dropped (no refusal names it).
- **M4.** R7-ct as `INVALID_DECLARATION` is consistent with the precedent
  `TMLE_WITHOUT_MODEL_REFUSAL`, and the text leads with the declaration problem (no arms to
  contrast), which fits `scope-and-refusals.md:29`. `plan.md` 1.4 (b) calls this "missing
  fundamental theory". The roadmap header puts such claims in Future investigations, and F39 holds
  the analogous fixed-dose curve. Add one sentence to the plan on why no F row is opened: the
  request as declared names arms that do not exist, and a smoothed conditional dose contrast would
  be a different estimand. Otherwise a later reader will see a contradiction.
- **M5.** `tests/prose-report.md` is edited by both 4a and 4b, as well as
  `conditional-effects.md`, so expect a ledger conflict if they run in parallel.
- **M6.** 4b commits per-replicate reductions, not hte3's 20,000-point predictions. Record a digest
  of each prediction file, or of their concatenation per cell, in `manifest.json`, so the reduction is
  auditable.
- **M7.** The `ep-assessment` drop (open question 3) is fine. Its page and grid already say "none
  claimed" (`validation-grid.md`, `ep-assessment.md:11-12`), so no doc change is needed beyond the
  roadmap text that goes with P1.

## Answers to the open questions

1. Yes, with B3: the three "no derivation" records go to F5, and `CTMLE_CURVE_TOOLS_REFUSAL` is
   better in X62 (h).
2. Yes. It matches the X91 row 40 precedent and `guide/studies.md`, provided the TRACKER status
   reads "pending (not blocking)" and nothing in 4a waits on 4b.
3. Yes.
4. Matched nuisances: yes. This is what `method-benchmarking.md` asks for, and hte3's `LF_known`
   path makes it exact.
5. Yes, with C5 (probability-scale CRR predictions, training normalization reused).
6. $\log 1.25$ is acceptable as fixed before the smoke, but size it per C2 and C3.
7. Yes. `data/causal_data.py:109-112` defines `vector` as having a continuous component.
8. Yes, with S5's corrected sentence.
9. Yes in principle, with B2: redirect only where the producing fit's row runs.

## Re-check of rev 2

I re-read only what rev 2 changed (the Revision 2 table and sections 1, 2, 3, 4.1 to 4.7, 5
and 7) and checked it against the code at `84c3d521`.

**Verdict: APPROVE.** Every blocking and should-fix finding is resolved. The items below are
minor. The implementer and the 4b design review can handle them without another plan review.

| finding | status |
| --- | --- |
| B1 | resolved. The explicit cases match the loop in `study.py:6383-6413`. `drtmle` and `collaborative_tmle` carry `tmle_refusal`, and the incoming non-gap records are kept. Redirecting `riesz_tmle` is a sound choice, because R1's catalog has no `ConditionalContrast`. The test covers a fixed basis, `model=None` and a CV sieve |
| B2 | resolved. Per-operation resolution redirects only where the target fit's row runs and otherwise carries that fit's record. The EP truncation text is true, and the witness covers both outcomes with two mutations |
| B3 | resolved. R-dr-ratio and R-dr-bivariate go to F5 (asymptotic), R-ct-strategy to F5 (regularity), and the C-TMLE curve tools to X62 (h) |
| B4 | resolved. "Keeps its interval, labelled experimental" matches `ep_rule_condition` and its use at `tmle.py:4162-4166` |
| S1, S2, S5, S6, S7 | resolved as proposed |
| S3 | resolved. The generic ID-must-resolve patterns, the P1 allow-list for docs, the backticked and "outside P1" forms for `src/`, and the self-test both ways cover the gaps I found |
| S4 | resolved, with one deviation, which I accept. `_simulated_confounding_request.py:254` ("R9 of the P1 plan") cites a record key and claims no ownership, so it falls under the provenance policy rev 2 states |
| C1 | resolved: a comparison artifact on the econml precedent. The parents keep `reference=None`, "none claimed" and "No canonical implementation is compared.", which `test_method_evidence.py:3477-3500` and `:3861` require. A red reading is routed to a fix row or to a recorded explanation |
| C2 | resolved. I recomputed the table: 2s worst case, $R = 100$, ensemble cells 0.987 to 1.000 at $\log 1.1$; E7/E8 0.915 to 0.918 and 0.42 at $R = 150$, and 0.998 and 0.75 at $R = 300$; C6 0.949 at $R = 150$. The family probabilities (0.996 at $D_0 = 0$; 0.45 at $\log 1.1$) follow from them |
| C3, C4 | resolved as a declared rule. The pilot has **not run yet**: rev 2 fixes the sizing rule (`design_numbers()`, steps 1 to 5), and R comes from the pilot before the design review. Each cell is either sized or declared reported before the declared run, with no margin move, so this is not post-run gaming. The fallback (E7, E8 and C6 reported) is stated. I checked the cost: 23,970 s, so 6.7 CPU-h |
| C5, C6 | resolved. The hte3 API facts match `R/hte3_Task_tx.R`, `R/Lrnr_crr_EP.R` and `R/utils.R` at `eac64673`. C4's R is stated as 300 |
| M1 to M7 | resolved |

Remaining minor items:

1. **The redirection from a CV-sized EP curve.** An EP curve with `model=None` may have a sieve size
   chosen by cross-validation. Its alternative "Fit ConditionalContrast(..., model=basis) with
   method='tmle'" would then meet `TMLE_CV_SIEVE_REFUSAL`, unless "basis" is the fixed basis at
   the chosen size. Have the resolver and the text name the fixed chosen basis (for example the
   sieve truncated to `fit.sieve.chosen`). Add one witness on a CV-sized EP curve. Also, "and
   {operation} reads one" is loose for `simulated_confounding`, which refits rather than reading an
   influence curve. Today that row takes the prefixed-record path (R9), but if X82 later ships it
   the text would be false. "and {operation} is defined for a fit that has one" is safe.
2. **The comparison page.** The econml precedent documents its parity inside the parent's evidence
   page (`structural-nested-mean.md`), not on its own page. A new
   `method-evidence/ep-hte3-comparison.md` needs a toctree entry (`nox -s docs` runs with `-W`).
   Check that no evidence-index or grid test expects every page under `method-evidence/` to belong to
   a `StudyRecord`, or put the readings in a section of `ep-cate.md` and `ep-crr.md`. On the parents,
   word the linking sentence so that it does not read as a contradiction of "No canonical
   implementation is compared." For example: "A comparison with hte3 on the same nuisances, which
   is not a registered comparator, is reported at ...".
3. **The pilot's basis.** The numpy emulation assumes the 4.2 column set before the smoke has written
   Sieve's index matrix. If the smoke shows a different set, rerun the emulation-against-R agreement
   on the corrected basis. The pilot SDs remain planning numbers and need no rerun unless the
   design review asks for one. State this in 4.7.
4. **Arithmetic** (harmless, both conservative). The upper 95% chi-square SD factor at 29 df is
   $\sqrt{29/17.71} = 1.28$, not 1.30. "About 3,100 R fits" exceeds the cell total of about 2,400 plus
   40 mutations.
