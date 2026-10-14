# RM43 documentation review: statistical claims

Reviewer: doc-review agent, 2026-10-14. Repo `cleverly-tmle`, branch `claude/project-thread-tfriq0`
(HEAD `8d283f8`), read-only; `git diff origin/main -- docs` plus the code diff for the bootstrap
flag. Sources of truth: `RM43-verdicts.md` (rev 1), `reviews/rm43/{A..E}-*.md`,
`verdict-review-ABE.md`, `verdict-review-CD.md`, `local-references.md`. No test was run.

Line numbers are on the branch. "page" = `docs/technical-reference/hard-stop-review.md`.

## What checks out

- Every review correction named in the brief is applied: F11 hold-weights-fixed only (page:51-52,
  X47 (d)); F13a narrowed (page:56, X48); F15c intermediate axis (page:60, X47 (f)); F6 point curve
  with `plugin_*` spread (page:135, X57 (d)); F19 re-based on the fully parametric stack and F19(c)
  parametric shared design moved (page:82-83, X52); F21(d) kept (page:112, F21); F31 split
  (page:123-124); F2 rescoped and kept (page:116, 120); F27 11c kept (page:153); F3c moved with
  readiness source audit and the LIDA 2021 Section 6.2 Eq. (19) locator (page:133). Also applied:
  C2/C8 off the path, C7 open read, D9 to F21, D10/D11 "no new theory; owner scope", D12, F21(e)
  split by axis, X52 coverage/`g_bounds`/regularity rows, X53(b) split-dispersion remark, F7 kind,
  F22 clustered X52 (d), F27 10a kind, X11 (n)/(o) wording, X57 (b) MSM-score step, VanderWeele
  (2010) as context, PMC11795269 for Remark 3, Coyle via the dissertation.
- Math verified: X49 per-arm identity, product bound and inversion
  ($\{e^2/(2e-1)\}^2=RR \iff e=E(\sqrt{RR})$); X52 stack and its coverage condition; X53(b) median
  bound $|\mathrm{med}_r\hat\psi_r-(\psi_0+P_nD)|\le\max_r|\cdot|=o_P(n^{-1/2})$ and
  $(\hat\psi_r-\tilde\psi)^2=o_P(n^{-1})$; X54(i) zero-event argument; X57 stack and MSM-score
  step; F26 identity $E[\hat\alpha^2]-\nu_0^2=2E[\alpha_0(\hat\alpha-\alpha_0)]+E[(\hat\alpha-\alpha_0)^2]$;
  F12 auxiliary-variable identification $\Delta\perp Y'\mid(A',A,W)$.
- Bootstrap wording matches the code: `_bootstrap_inferential` returns
  `POINT_BOOTSTRAP_INFERENTIAL and not self.cross_fit` (`tmle.py:790`), and inference.md:409-413,
  the evidence page:103-105, roadmap F2 (1623-1627) and the F2 grid row (326) all say a cross-fitted
  point bootstrap prints as a diagnostic. `tests/unit/test_ltmle_bootstrap.py:362-397` checks it.
- No moved part is described as shipped. The status table in inference.md re-cites `reopened_by`
  (X50, X54, X54) as the ledger asks. No em dash or `--` in any added line.

## Findings

### HIGH

**H1. ADML locators carried over from the wrong paper.** `docs/roadmap.md:1705`.
The id was corrected to arXiv:2307.12544v2, but the locators "Section 5.2, Appendix C, Theorem 5
and Corollary 1" were kept. They came from the old row that cited arXiv:2501.11868v3, a different
paper. Dossier C (sources table, row 3) read 2307.12544v2 only to Section 5.1 and says "Theorem 5
and Corollary 1 were **not** reached"; CD review: "keep them only after a full read". The page
(page:81) cites Section 2.2 for the same source. This cites unread locators as read.
Fix: replace the cell's locators with "Sections 1, 2.2 and 4.3 (Theorem 4) read; Section 5 not
read" (or "Section 2.2"), and drop "Theorem 5 and Corollary 1" until a full read confirms them.

**H2. X49 inherited condition names the wrong exchangeability.** page:163.
"the controlled-direct-effect exchangeability and positivity of the fit" is exchangeability given
$W$, which is exactly what the E-value relaxes. The bound holds under exchangeability given
$(W,U)$ for both $A$ and $Z$, with $U$ a baseline latent not affected by $A$ (ABE F25(b): "correct
for a baseline $U$"; B dossier: "under assumptions 2 and 3 given $(W,U)$").
Fix: "$Y_{az}\perp A\mid W,U$ and $Y_{az}\perp Z\mid A,W,U$, with $U$ a baseline latent; positivity
given $(W,U)$. Strengths are suprema over $w$. The odds-ratio and Gaussian conversions keep their
approximation label." Add the same sentence to the X49 contract (`roadmap.md:1219-1226`).

### MEDIUM

**M1. X49 states the cell ratio for one arm only.** `docs/roadmap.md:1222, 1225`.
For $RR^{obs}/RR^{true}=B_a/B_{a'}$, the numerator arm is bounded with
$\sup_u P(u\mid a,z,W)/P(u\mid W)$ but the reference arm needs the reversed ratio
$\sup_u P(u\mid W)/P(u\mid a',z,W)$ (B dossier: "$\mu^{true}_0/\mu^{obs}_0\le
BF(\sup dF^\star_0/dF^{obs}_0, RR_{UY\mid0})$"). The "reading" row gives only the first, so an
implementer could bound $B_{a'}$ in the wrong direction. The confidence-limit rule (use the limit
nearest the null) is also absent from the contract though the page lists "point and limit".
Fix: in step 2 write "arm $a$ with the ratio $\sup_u P(u\mid a,z,W)/P(u\mid W)$; arm $a'$ with its
reciprocal direction $\sup_u P(u\mid W)/P(u\mid a',z,W)$; each has its own $RR_{UY\mid\cdot}$". Add
"the limit uses the confidence limit nearest the null, as the shipped `rr` E-value does".

**M2. X11 part (c) readiness contradicts the page.** `docs/roadmap.md:228` and `:1101` say part (c)
is "source audit"; `:1116` adds F17(d) to (c); page:140 says F17(d) "moves: natural extension" to
X11 (c). The ledger moves F17d into X11 (c) without a readiness change.
Fix: either give F17(d) its own part with readiness "natural extension", or change page:140 to
"moves: source audit (with part (c))" and say in `:1116` that the added case shares (c)'s audit.

**M3. X47 (d) witness vanishes at zero strength.** `docs/roadmap.md:1190`.
"the replay at zero strength reproduces the weighted estimate" is blind to a dropped weight in the
perturbation step (CLAUDE.md: exact-law checks are blind to terms that vanish at the truth).
Fix: add a nonzero witness: at a declared strength on a finite law, the replay cell equals
$E[w\,h(W,A',Y')]$ computed exactly, and a mutation that drops `w` from the perturbed refit fails.

**M4. X48 narrowing does not address later treatment nodes.** `docs/roadmap.md:1205-1209`, page:56.
The narrowing removes post-treatment covariates because they "depend on the latent given $A'_t$"
(F13 (b) at `:1586`; ABE HIGH-1). A later treatment $A_2$ generated under the original $A_1$ has
the same structure when the mechanism at node 2 reads $A_1$: given $A'_1$ it depends on $U$, and
the regression conditions on $A'_2$. That is the F15a objection ("latent confounds through the
misclassified $A$"). The ledger is silent; neither review raised it.
Fix (owner choice): state in X48 why a treatment node differs (e.g. the reading is a per-node
misclassification of the whole history, as on the point surface, and the induced path's strength
is read off the fitted $g_2(A_2\mid A_1,W)$), or narrow X48 to treatment mechanisms that do not
read earlier treatments, or record the question in F13.

**M5. X55 (c) conditions are incomplete.** `docs/roadmap.md:1339`, page:169.
`local-references.md` item 4 lists Theorem 9's conditions: score solved to the stated order, a
negligible remainder, a uniform Donsker class, and $L_2$ convergence of $D^*$; the $o_P(n^{-1/4})$
rates come from Lemma 2 and Corollary 1 for the treatment-specific mean only, with bounded
sectional variation. The roadmap row drops the score, remainder and $L_2$ conditions, the
target restriction and bounded sectional variation, and the page row drops "$L_2$ convergence".
Also, `references.md` and page:119 write "efficient score solved to $o_P(1/n)$". The usual
condition is $o_P(n^{-1/2})$. Confirm the order against Theorem 9 before the page cites it.
Fix: copy the full condition list into the X55 (c) conditions cell. Add "rates shown for the
treatment-specific mean (Lemma 2, Corollary 1); other targets need their own rate lemma".

**M6. F2 and the evidence page omit the in-sample data-adaptive residual.** `docs/roadmap.md:326,
1623-1627`; evidence page:103-105.
An in-sample point fit with a data-adaptive learner still publishes the percentile interval as
inference (`tmle.py:790`). The registered cell used correctly specified cell-mean nuisances
(inference.md:401-404), and F2 keeps "consistency with data-adaptive ... nuisances" as an open
asymptotic claim. CD BLOCKER-1 asked that this gap stay visible. inference.md:404 says "No result
covers a data-adaptive nuisance", but F2's "current boundary" and the evidence page read as a
complete licence for in-sample fits.
Fix: add one sentence to F2 (`:1626`) and the evidence page: "An in-sample fit with a
data-adaptive learner still publishes the interval. The registered cell used correctly specified
nuisances, and F2 holds the theory for that case." Record it as an owner decision if it stays.

**M7. The bootstrap licence reaches `DRTMLE` and selector `CTMLE` by inheritance.**
`src/cleverly/estimators/tmle.py:790`, `ctmle.py:948-968`; docs inference.md:409-413.
`DRTMLE(TMLE)` and the non-`oat` `CTMLE` strategies return the `TMLE` answer, so an in-sample fit
of either publishes its bootstrap under the inferential name. `attach_bootstrap`
(`inference/results.py:599`) does not read the parameter status. The `CTMLE` docstring
(`ctmle.py:204-206`) says "no reviewed theorem validates that bootstrap for a selector path", and
F18 keeps inference after selection. The registered point cell is `TMLE` only. This is
pre-existing, and I did not run a fit to confirm what `summary()` prints.
Fix: hand to rm43-impl or RM42. Either return `False` for selector strategies and `DRTMLE` in
`_bootstrap_inferential`, or state in inference.md:410 which estimator classes the in-sample
licence covers and why.

**M8. The F19 contract still presents the hybrid curve as complete.** `docs/roadmap.md:1796-1801`
(pre-existing text, now inconsistent with X52).
"For a parametric outcome model, the term is $c^\top\mathrm{IF}_\beta$" holds only when the design
learner converges to the projection $G$ (Appendix F (iii)). With the package's parametric
`cubic_logit_learner`, the $\epsilon$ and $\gamma$ terms are also first order (CD HIGH-1). X52 now
says the sandwich supplies them.
Fix: append "when the design learner is consistent for $G=P(A=a\mid\bar Q(a,W))$. With a
parametric design learner the $\epsilon$ and $\gamma$ terms also enter, and X52 stacks them. The
x17 ratios measure the omission on one law; they do not show it is zero."

**M9. A stale claim contradicts the page.** `docs/technical-reference/scope-and-refusals.md:47`.
"No audit read a source for these fits" now conflicts with page:113-114, which reads Díaz et al.
(2023) Theorem 3 for the shift, regime, MSM and CDE targets.
Fix: "The [hard-stop review](hard-stop-review.md) reads Díaz et al. (2023), Theorem 3, for the
shift, regime, MSM and controlled-direct-effect targets. The incremental target waits on a source
read. The package implements neither."

**M10. Page:20 says References records each read; several first-hand reads have no entry.**
No `references.md` entry for `treatSens` 3.0 (`R/genU_contY.R`, `R/treatSensMLM.R`,
`man/treatSens.Rd`), `mediationsens` 0.0.3 `sens()`, or DoubleML
`_validate_sensitivity_elements`. The Ding and VanderWeele (2016) entry (`references.md:1812-1815`)
lists Sections 2-3 and Appendix 2.5 only, not eAppendix 2.2 Proposition A.2 and Lemma A.2, which
X49 rests on. The Nugent (arXiv:2208.09508) and Benitez (arXiv:2110.09633v3) locators on page:121
use versions other than the ones `references.md:881, 920` record (PMC10898620, PMC11247188). The
Wang et al. (2025) entry gives only "the abstract names competing risks", but dossier E read
Theorems 3.1 and 3.2 and Section 5.3. The Young et al. entry (added at `:1638-1640`) omits the
Section 4.1, 6.1 (Eqs. 20-23) and 8.1 (Eqs. 36-37) locators that E lists.
Fix: add the three software entries; add Proposition A.2 to the Ding and VanderWeele entry; name
both versions for Nugent and Benitez; add the Wang and Young locators.

### LOW

- **L1.** page:71 states "Version 6 numbers that lemma Lemma 3" as part of the sources read. B could
  not read v6 ("v6 PDF returned no machine-readable text"); the number comes from the earlier
  repository citation. The same applies at `roadmap.md:1615`. Fix: "the repository's earlier
  citation of version 6, not re-read here, numbers it Lemma 3".
- **L2.** page:117 labels F2(b) "moves: published support"; the ledger gives "published support" to
  HAL only, and CD classed F2(b) as evidence-only. Fix: "moves: no new theory (Tang and Westling
  Theorem 3.4), with a registered study", or record the label change in the ledger.
- **L3.** `roadmap.md:1337` (X55 (a)): "finite-dimensional nuisances" needs the X26/X52 learner rule,
  read off the fit's own learners. Fix: add "the parametric condition is read off the fit's own
  learners, as in X26".
- **L4.** `roadmap.md:1631` and page:116: "A resample puts copies of one row in a training fold and
  its validation fold" is a possibility, not a certainty. Fix: "can put".
- **L5.** `roadmap.md:326, 1632`, page:120: "a nonparametric targeted bootstrap for learners other
  than HAL" sits beside X55 (c), which moves a model-based targeted bootstrap with Super Learner.
  Fix: say "a row-resampling (nonparametric) targeted bootstrap ... ; X55 (c) holds the model-based
  bootstrap under a uniform Donsker class".
- **L6.** `roadmap.md:1290-1291` (X52): "or the candidate mechanism equal to $g_0$" applies to part
  (a) only. For the outcome-adaptive parts (b) and (c), coverage needs the outcome GLM correct.
  Regularity for part (a) under a correct candidate is in the model where that candidate holds.
  Fix: split the coverage and regularity cells by part.
- **L7.** `roadmap.md:1302` (X53 (b)) and page:110 name no published base, which the natural-
  extension rule requires. Fix: "base: the shipped stacked contract (Zheng and van der Laan 2010,
  WP 273, Theorem 1, with the composite indicator reduction), for a fixed number of splits".
- **L8.** `roadmap.md:1327`, page:123, `:1996-1998` (X54 (i), F31): the zero-event argument also needs
  the node's risk set to grow linearly in $n$ (positive probability of being at risk under the
  regimen). A law with a true hazard of exactly 0 or 1 is neither interior nor in the local regime.
  Fix: add the risk-set condition, and say that X54 (i)'s construction must be conservative at a
  boundary-hazard law (or that F31 keeps that case).
- **L9.** `roadmap.md:1348` (X56 (a)): $1\{C_t=1,D_t=0\}$ is right only under the package's coding
  $C_t=1$ = uncensored (ABE F3(a); `test_influence_gateaux_competing.py:510-512`).
  `longitudinal-tmle.md:43` writes the recursion with $C_t=0$. Fix: add "with $C_t=1$ meaning the
  unit remains under observation".
- **L10.** `roadmap.md:1363` (X57 (d)): $E[\bar Q_\gamma(d(A,W),W)]$ fits a shift. For the incremental
  fit the point is $E[\sum_a q_\delta(a\mid W)\bar Q_\gamma(a,W)]$. Fix: give both forms.
- **L11.** `roadmap.md:1121` (X11 (i)): "The median has no defined target" is true for the
  fold-average data-adaptive target that the package reports. Under C3's fixed-limit form, which the
  part invokes, the X53 (b) argument gives the median too. Fix: "Under the fold-average target the
  package reports, the median of split estimates estimates no defined parameter, so it stays
  refused".
- **L12.** `roadmap.md:334` (F27 grid row) omits two claims that the contract (`:1963-1964`) and the
  page (148-149) keep: `CTMLE` with `learned_rule=`, and missing outcomes with `learned_rule=`.
  `scope-and-refusals.md:56` omits `DRTMLE` from F27's list. Fix: add them.
- **L13.** `roadmap.md:1944`: "the same paper" is ambiguous after a row that cites two papers. Fix:
  "Benkeser et al. (2017), Section 1, names ...".
- **L14.** `scope-and-refusals.md:141` and `point-treatment-tmle.md:345` cite X55 (a) for every
  natural-course bootstrap refusal. X55 (a) is in sample only. Fix: "X55 part (a) in sample; F2
  for the stacked fit".
- **L15.** `point-treatment-tmle.md:547`: "no published result covers one" for fold targeting is the
  same conflict with Zheng and van der Laan (2010) and X11 (h) that the ledger fixed at
  `scope-and-refusals.md:53`. Fix: reuse the new sentence of `scope-and-refusals.md:53`.
- **L16.** `scope-and-refusals.md:53` names no owner for fold targeting with strata (X53 and X11 (h)
  hold "its other compositions"). Fix: name the row, or say that none is open.
- **L17.** `validation-methods.md:1465` marks incremental targets under C-TMLE or DR-TMLE "not
  written yet", but F5 keeps them as missing theory. Fix: "not written yet for regimes and MSMs;
  waiting on published theory for incremental targets".
- **L18.** page:150 gives a "keeps" verdict whose owning row is the main-roadmap X53 (c). That is
  outside the verdict vocabulary of page:23. Fix: "waits on X53 (c)", and add "waits on" to the
  terms table, or use "not a claim of this row".
- **L19.** `roadmap.md:934-945` (X26): the known-mechanism case is added in prose, but the learner rule
  and acceptance list still admit only the unpenalized logistic or multinomial model. Fix: add "or
  a declared known mechanism" to the learner rule and a known-mechanism witness to the acceptance
  list.
- **L20.** `roadmap.md:1193` (X47 (g)): ABE LOW-6 asked that the normal-score option use
  $\hat F=\mathrm{rank}/(n+1)$, so that $\Phi^{-1}$ stays finite. The contract omits it. Fix: add
  it.

## Documentation rules (CLAUDE.md), high level

The page and the new rows use tables as the primary device. Each verdict names its source,
locator and owning row. Paragraphs stay at three to five sentences, and no added line uses an em
dash. Several table cells chain three or four sentences (page:116-121, `roadmap.md:1327`), which
is acceptable in the technical reference. The page's "sources read" column mixes read sources with
standard steps ("none beyond the standard steps"). That wording is clear. I did not run
`python -m tests.prose`, and `tests/prose-report.md` has no row for `hard-stop-review.md`. Run
`python -m tests.prose --update` after the fixes and judge any new rows.
