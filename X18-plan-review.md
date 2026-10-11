# X18 plan review (adversarial, one pass)

Reviewer inputs: `X18-plan.md` including the binding "Orchestrator decisions" section; the
`_x18_*` extracts; the worktree at `6a55f038` (read only); and one new first-hand read made for
this review: Benkeser, Cai and van der Laan (2020), author preprint arXiv:1901.05056, Appendix D
"Cross-validated CTMLE" (saved as `_x18_bcvdl_preprint.pdf` in this folder, preprint pp. 25-26).

Overall: the ten verdicts hold under the generous rule. No source read records a step as open or
defective, and no step needs a new kind of limit theorem. The plan is not yet consistent with
orchestrator decision 2 (persistent verdict page), and the part (j) implementation has three
knock-on surfaces the checklist misses. Findings are numbered; severity is blocker, major or minor.

## A. Verdicts (a)-(k)

### 1. (k) X17(d): upgrade from "medium, Appendix D unread" to a read verdict. Major.

Evidence (preprint pp. 25-26, Appendix D, subsection "Cross-validated CTMLE"): the authors
construct the V-fold form with fold-trained $\bar Q^0_{n,v}$ and $\bar G^0_{n,v}(\cdot\mid \bar Q^0_{n,v})$,
a clever covariate $H_{n,v} = A_i/\bar G^0_n(W_i\mid \bar Q^0_{n,v})$, and **one $\epsilon_n$ pooled
over the validation samples** ("The MLE of $\epsilon$ is found by pooling over the validation
samples"). They state: "we can avoid the Donsker class condition in regularity condition (iv)",
and "The proof of the asymptotic linearity and thereby weak convergence of the estimator is
completely analogous to the general proof of asymptotic efficiency of the CV-TMLE (Zheng and van
der Laan, 2011) combined with the specific proof presented in Appendix E" (the conditions are in
Appendix F of the preprint; the letter mismatch is the one `docs/references.md` already records).

So the step the plan calls "cross-fitting replaces the empirical-process condition" is not a
package argument; the source states it, and the pooled coefficient matches the package's design.
Required change: record the verdict as **qualifies, high confidence**, with locator "preprint
pp. 25-26, Appendix D, Cross-validated CTMLE; one pooled $\epsilon_n$; replaces condition (iv)".
Delete "Appendix D was not read this session" from Section 1 and R9. X17(d)'s row text names the
locator and the pooled-coefficient match. The X17 implementer still reads the published
Supplement A for the final page numbers.

### 2. (c) The integrated estimator's step is sound but mis-named. Minor.

The plan calls the conditional-expectation step "a chain-rule step through a known design". It is
not a chain rule. The honest statement, which the contract should carry: with $\varepsilon_t$
placed in $L_t$ (Section 2, p. 849, "without loss of generality"), the recorded-randomizer
estimator is Theorem 3 verbatim. Marginalizing $\varepsilon_{t+1}$ in the recursion (2) of
Theorem 1 is an average under a known law, so $m_t$ becomes $\sum_j q_{t+1}(j\mid h)\,m_{t+1}(j,h)$
and $r_t$ becomes $q_t/g_t$. The $\varepsilon$-free curve is $E[D_{\mathrm{aug}}\mid O]$, the
projection of the augmented EIF onto the $\varepsilon$-free tangent space, and the remainder is
$E_\varepsilon[\mathrm{Rem}]$, which is second order by linearity of expectation. Use the table's
"known weight" wording: "the chain rule for influence functions, including a known weight". The
contract must state the three facts (i)-(iii) in the plan as conditions the implementation checks
by construction (no $m_t$ reads a randomizer; $q_t$ reads $h_t$ only).

Also the readiness label "F1: published support (Díaz et al. 2023, Section 2)" overstates. The
recorded-randomizer form is published support; the integrated form that ships is an extension.
Use "published support; known-weight extension".

Confirmed from `_x18_diaz.txt` line 610 and 885 and `_x18_diaz2.txt` line 175: randomizer admitted
under (i) independence and (ii) a $P$-free law; efficiency theory for $d$ not depending on $P$.
The P-dependent objection (p. 850) stays with X19. Verdict stands.

### 3. (a)+(b) X23: the "reuse the complete-data machinery" claim understates the change. Major.

Theory is fine: the composite $C_a = \Delta_A\Delta_Y 1\{A=a\}$ is the Eligibility table's own
example, the identification chain in the plan is correct, and `drtmle` at `538a3a2` uses the same
indicator (`R/fluctuate.R` 28, 98, 169-171 verified; `R/drtmle.R` 207 sets
`DeltaA = as.numeric(!is.na(A))`, so a missing `A` is coded `NA`; `R/estimate.R` 1176-1178
duplicates `trainDeltaY == 1`, effect nil as the plan says).

Implementation claim that fails: the composites of different arms do **not** partition the
sample. Rows with $\Delta_A\Delta_Y = 0$ belong to no arm, and $\sum_a P(C_a=1\mid W) < 1$. The
shipped multi-arm complete-data path fits one categorical mechanism over arms that partition the
rows (`collaborative-tmle`/`scope-and-refusals.md` line 60 area: "one shared n x K categorical
mechanism"; `armwise_mechanism_score` is one-vs-rest only at the tilt). X23's contract must say:
one **binary** mechanism regression per arm on $C_a$ (or the `drtmle` factorization
$P(\Delta_A\mid W)P(A=a\mid \Delta_A=1,W)P(\Delta_Y\mid \Delta_A=1,A=a,W)$), no multinomial, no
renormalization, outcome regression on $C_a = 1$ rows, and the reduced regressions conditioned on
the composite $g_a$. State which construction runs when `randomized=True` is also passed with
`delta=` (keep D&vdL 2017, as the plan says) and that `randomized=True` plus a missing treatment
is refused or routed, by name.

Also required in X23's contract: the two MAR conditions written out
($Y(a)\perp\Delta_A\mid A,W$ and $Y\perp\Delta_Y\mid A,\Delta_A=1,W$), the composite positivity
$P(C_a=1\mid W) > \delta$, and the data-layer rule that `W` is complete on every row.

### 4. (d) F4: say what happens at K = 2. Minor.

The armwise form at two arms uses two independent tilts ($g_1$ and $g_0$), while the shipped
binary construction may tilt $g_1$ alone and read $1 - \tilde g_1$ for arm 0. The contract must
state whether K = 2 keeps the shipped binary estimator (plan: yes, "loop the shipped binary
construction") and pin that choice with a bit-identity test, so the registered binary study
still covers K = 2.

### 5. (g) X24: state the informative-size condition and the first-hand read. Minor.

The plan's identification note is incomplete. With a row-level treatment, row-level conditional
exchangeability given `W` is inherited unchanged; cluster size $N_j$ enters only if it confounds,
in which case it must be a covariate. Write that sentence in X24. Also: Wang et al. Assumption 1(b)
and the $\mu_I$ definition were read through a WebFetch summary. X18's own acceptance is a written
verdict naming the locator, so read PMC11795269 Assumption 1 and the $\mu_I$ definition first-hand
in this PR (it is HTML), and add them to `docs/references.md` as the plan already lists.

Few clusters: the honest claim is the plan's ("asymptotically valid; source-recommended
finite-sample reference"). Add that the X24 contract also decides whether `plugin_interval`
and the simultaneous band keep the normal reference, and the minimum $J$ (the plan asks; the
contract must answer before the study is declared, per R7).

### 6. (h) X26: name the learner constraint. Minor.

The bound reads the fit's own $\hat g$. The parametric stack is valid only when the **fit's**
treatment learner is the declared unpenalized logistic or multinomial model. X26 must refuse the
plug-in limits when the fit's treatment learner is anything else, including a Super Learner
that contains that model. Say so in the contract and the F26 narrowing.

### 7. (e), (f), (i): no objection found. Verdicts stand.

(e) is a stack of two shipped asymptotically linear parents on one law; (f) is the cluster-as-unit
row with the paper's own random partition (Section 5.2, p. 852, read in `_x18_diaz2.txt` 285);
(i) is the finite-partition row. Required: each owning contract states the inherited conditions
as the plan lists them. X25's contract must say it inherits X24's unequal-size and few-cluster
rules and cannot ship before X24.

## B. Part (j) implementation

### 8. The key is precise, but three method-keyed readers are missed. Major.

The status key (strategy `discrete`, one candidate, set equality with the prepared
`data.covariate_names`, duplicates refuse) is right, and `_inference_status(data)` reads no fitted
state, so the status change is safe: a fit with two or more candidates, or one non-full candidate,
keeps `working_mechanism_plugin`. Verified at `ctmle.py` 653-682 and the stamp site
`tmle.py` 3284.

Readers keyed on `fitted_method == "collaborative_tmle"` rather than the status, which the
checklist's grep list does not name:

| reader | today | required decision |
| --- | --- | --- |
| `sensitivity/omitted_variable.py` 317, 440 (`_refuse_selected_mechanism`) | refuses every C-TMLE fit with "representer comes from a selected working g" | keep the refusal by method or lift it for the admitted fit; either way the message must not say "selected" for a fit that selected nothing (tier e). Add a test |
| `validation/nuisance.py` 808 (`collaborative = ...`) | collaborative nuisance report | check it reads correctly when the selection has one candidate; no refusal implied |
| `assessment.py` 306 | method allowlist | no change expected; verify |
| `sensitivity/_simulated_confounding_request.py` 440 | allowlist by method | no change expected; verify the capability row text |

### 9. Refutation refits break the admitted key. Major.

`validation/refute.py` 2097: `random_common_cause` refits on
`data.with_extra_covariate(noise, "_noise_i")`. `CTMLE._configured_for_refit` (`ctmle.py` 1159-1190)
extends `ordering` only. For `candidates=[full]`, the refit's candidate no longer equals the
refit data's covariate set, so under the new key every replicate flips to
`working_mechanism_plugin`, and the noise column is excluded from the mechanism (unlike the
`TMLE` refit, which adjusts for it). The test then measures a different perturbation and may
mix statuses in one report. Required: extend `_configured_for_refit` so that a `discrete` fit
appends each added covariate to every candidate (the same rule `ordering` has), with a docstring
sentence and a test that the refit on the admitted fit is bit-identical to the `TMLE` refit on
the same data. Check `placebo`, `subset` and the bootstrap replicates keep the admitted status
(they keep the covariate set, so they should).

### 10. The mutation-control alternative is wrong as written. Minor.

The checklist offers "assert that the status is computed before `_nuisances` runs". It is computed
after (`tmle.py` 3284), from declared inputs only. Replace with: call `_inference_status(data)` on
an unfitted estimator and assert it equals the stamped status; keep the monkeypatch control that
reads the fitted path and shows the two-candidate control then wrongly passes.

### 11. X20 interaction on the same fit. Minor.

X20 part (e) adds `logistic_plugin` and tests that `ci` still raises on discrete fits
(`X20-plan.md` 458). After X18 an admitted single-full-candidate fit supplies `ci`. X18 must state
what `logistic_plugin` returns on the admitted fit (a diagnostic with no inferential name is
consistent) and re-run X20's test files after the merge. If any X20 test uses a one-candidate
discrete fit, it changes in X18.

### 12. Probe scope and the unknown-name path. Minor.

Add `simultaneous=True` with two or more estimands to the probe, because `tmle.py` 1514 builds the
band from the status, so the admitted fit now builds one; compare `ci` under the band against
`TMLE`. Note, not for this PR: an unknown candidate name raises `ValueError` from
`list.index` at `ctmle.py` 1350 (a crash, not a refusal). The key must compare names before any
fit and must not depend on that path.

## C. Roadmap restructuring

### 13. Plan body contradicts orchestrator decision 2. Major.

Section 2 item 1 and R1 say "no new technical-reference page". Decision 2 requires a persistent
page. Rewrite the plan: name the page (suggest
`docs/technical-reference/natural-extension-verdicts.md`), add it to the technical-reference
index and toctree, write it in STE as a table (part, base result and locator, steps, objection
search, verdict, owning row), and word every unshipped verdict as an eligibility verdict and not
a capability ("qualifies for implementation under X23"), per the Definition of done sentence on
not presenting a proposal as a release claim. The page gets prose-ledger review and
`test_documentation_links` coverage. Delivering rows later update the "owning row" column.

### 14. Readiness labels cite a row that leaves the file. Minor.

Labels such as "published support; armwise extension (X18)" conflict with the checklist line
"`grep -n "X18" docs src tests` returns nothing". Replace "(X18)" with a link to the verdict
page of finding 13. The record sentence in the roadmap intro ("RM8 to RM33 ... commit
`4ce96cda`") should name the pre-deletion commit for X18 as well, or the verdict page carries
that pointer.

### 15. X8 dependency text collides with RM36's K3. Minor.

RM36 (checklist K3) replaces "RM36" in X8's dependency with a link to the strata study. The plan
writes "RM36 merged (strata study template)". After RM36 merges, RM36 is not in the file. Use the
study link RM36 introduces; take it from main after the merge.

### 16. Contract completeness for the moved rows. Minor.

The Section 2 table gives scope sketches; the Section 1 verdicts give base results and steps.
Each moved or new section must carry, in this order: base result with exact locator; each step
with its argument; the objection search and its result; inherited conditions; acceptance with the
nonzero witnesses and the registered study. Findings 3-6 add specific sentences. F4, F20 and F1
keep their IDs and headings (decision 1), so each narrowed source row (F5, F22, F26) must say
which part moved and to which ID, as the plan already states.

Priority renumbering (1.3-1.19, and 3.4 removed with 3.5 onward shifted) is consistent with the
roadmap rule that priorities are reassigned at re-triage and IDs never change. X23-X26 are unused
in the file's history (`git log -S` gives zero commits for each). No test pins roadmap structure
(no test reads the future-investigations heading).

### 17. Docs rows the plan does not list. Minor.

- `scope-and-refusals.md` line 403 (`DRTMLE` with `delta=` at more than two arms, "waiting on
  published theory") and the paragraph at line 406 ("A source could close two entries ... The
  second is the `DRTMLE` with `delta=` row") must be rewritten, not only the X18-linked rows.
- `dr-tmle/supported-estimands.md` "observational treatment with `delta=`" row (reason text
  "implementation provenance, not a theorem") becomes "not written yet; X23".
- `cv-tmle.md` "Grouped folds" paragraph "No source covers cross-fitted longitudinal TMLE with
  whole-cluster folds. The package refuses both." and the four-condition table ("equal cluster
  sizes and mass") need "X25" and "X24" pointers; the refusal stays until those rows ship.
- `inference.md` line 19 of `cv-tmle.md` ("Unequal cluster sizes and fewer than 40 clusters
  withhold the interval") stays true; add the reopening row ID.

## D. Merge ordering

### 18. Order is right; add two re-checks. Minor.

Merge after RM36 and X20, as R3 says, because X18 has the largest roadmap diff. After merging
main: re-run the strategy-keyed-reader grep (X20 adds `contrast`, `ratio_contrast`,
`logistic_plugin`, all of which read the status, so they follow it), re-run X20's C-TMLE tests
(finding 11), and re-read the X8 dependency (finding 15). If X20 lags behind the X18
implementation, X18 may merge first; then X20 redoes a one-row roadmap conflict and the
`collaborative-tmle.md` paragraph, which is the smaller redo.

## Summary of required plan changes

| # | severity | change |
| --- | --- | --- |
| 1 | major | (k) verdict high confidence with the Appendix D locator; drop "unread" |
| 3 | major | X23 contract: binary composite mechanisms, no partition, MAR conditions, routing rule |
| 8 | major | enumerate `fitted_method` readers; fix the omitted-variable message; tests |
| 9 | major | `_configured_for_refit` extends discrete candidates; refit identity test |
| 13 | major | add the verdict page per decision 2; STE table; eligibility wording |
| 2, 4-7, 10-12, 14-18 | minor | as stated |

No blocker. No verdict fails.
