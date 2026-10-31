# X11 PR C implementation review: rule learners (g)

Reviewed: `git -C /home/user/x11-pr-c diff dcbf262..HEAD` (52f14ac code, harness and tests;
1f86cd5 docs), against `X11-plan.md` section 2.3 (and sections 0, 1, 5 decision 4, 7 R6 and R7),
`reviews/x11/X11-source-reads.md` part (g), `CLAUDE.md` and `docs/architecture-invariants.md`.
Reviewer: Opus, 2026-10-31.

## Verdict

APPROVE WITH CHANGES.

The construction matches section 2.3. The pseudo-outcome is the stated doubly robust blip on the
scaled outcome, with the arm sign, the arm's own truncated $g$ and the inner out-of-fold
$\bar Q$; the blip rule is $1\{\hat b_v > 0\}$ and the classification rule
$1\{\hat P_v > 1/2\}$ with sample weight $|\tilde D|\cdot w$. I found no path by which an outer
validation row's treatment or outcome reaches $d_{nv}$: the inner fit sees only
`data.subset(train)`, the outer predictions are never read, the scaler is data-free (a continuous
outcome without `q_bounds` is already refused), and $g$'s bound depends only on $n$ and the known
weights. The default `plug_in` path is bit-identical to `dcbf262` on every configuration I ran.
Seeds reproduce: the record keeps `SeedSequence([split_seed, v])`, the harness refits each fold
from it, and the repeats path is the bit-for-bit mean of single-split fits.

Two things should change before the PR opens. Four components of the pseudo-outcome survive
deliberate mutation (finding 1), which `CLAUDE.md` asks to close with a nonzero witness. And a
small or rare-arm sample that the plug-in rule fits crashes inside the inner cross-fit with a raw
scikit-learn error (finding 2). The stale C6 text the caller flagged is finding 3. The rest are
minor.

## What I ran

- `tests/unit/test_learned_rule_learners.py` (43 passed, 7 s). Every `test_learned_rule_*.py`,
  `test_documentation_api.py`, `test_study_provenance.py`, `test_serialization.py`,
  `test_capability_row_predicates.py`, `test_simulated_confounding_learned_rule.py` (1,028
  passed). `test_documentation_prose.py` and `test_documentation_links.py` (3,565 passed);
  `python -m tests.prose` runs clean against the committed ledger. The worktree is clean.
- Plug-in bit-identity: one script on `dcbf262` (from `git archive`) and on HEAD. Point and SE of
  `support.fit()`, `support.fit(repeats=2)`, a weighted fit, and a study `law.fit` at n = 1,000
  plus its rule-L4 truth are equal to the last digit.
- Mutations of `_rule_learners.py`, each in a scratch copy of the tree (`git archive HEAD`), run
  against the new test file:

  | id | mutation | caught by |
  | --- | --- | --- |
  | M1 | classification weight 1 instead of $\lvert\tilde D\rvert$ | W-g2 identity, the spy test (3 fail) |
  | M2 | drop the $2A-1$ sign | W-g4 (2 fail) |
  | M3 | inner fit on all rows, then subset (outer-leakage) | W-g3 both tests, W-g4, cluster test (4 fail) |
  | M4 | inner folds ignore clusters | cluster test |
  | M5 | blip fit drops observation weights | weights spy test |
  | M7 | inner seed ignores the fold | seed test |
  | M8 | $g$ of the other arm | W-g4 |
  | M9 | no `groups` to the rule learner | cluster test |
  | M11 | classification drops observation weights | spy test |
  | **M6** | **no truncation of $g$** | **nothing (43 pass)** |
  | **M10** | **inner nuisances fitted unweighted under `weights=`** | **nothing** (spy confirmed the inner fits then get unit weights) |
  | **M13** | **raw $Y$ in place of the scaled $Y$** | **nothing** (every test outcome is binary) |
  | **M15** | **one-class fold returns the other constant** | **nothing** |
  | M14 | tie `>=` instead of `>` | nothing (expected, see finding 11) |

- Probes: a 3-treated-unit sample at n = 60 (finding 2); a `SuperLearner` with a
  `KNeighborsClassifier` member under `weighted_classification` (finding 4); `refute` `placebo`,
  `subset` and `random_common_cause` on a blip fit (all run); 4 clusters in 2 outer folds (the inner
  partition drops to 2 folds with a `UserWarning`, finding 12); timing at n = 2,000 on the study
  learners (plug-in 0.10 s, blip 0.58 s, classification 0.59 s; the doc's 5.7 holds on this
  machine).

## Findings

### 1. MAJOR: truncation, inner weighting, the outcome scale and the one-class rule have no witness

Location: `interventions/_rule_learners.py` (`pseudo_outcome`'s `bounded_propensity(g_bounds)`,
`fit_fold_rule`'s `fit_inner(inner, ...)`, `scaler.scale(...)`, the `held.size < 2` branch);
`tests/unit/test_learned_rule_learners.py`.

Why: mutations M6, M10, M13 and M15 pass all 43 tests. Each is a component that vanishes on the
witness draws: the truncation never binds on `support.law_frame` or `misspecified_limit`, the
scaler is the identity on a binary outcome, no training fold is one-class, and
`test_weights_reach_the_inner_fits_and_the_rule_learner` checks only the rule learner's weights
despite its name. `CLAUDE.md` ("Exact-law checks are blind to terms that vanish at the truth ...
add a nonzero witness or a deliberate-mutation control") applies to each. The section 2.3
contract names all four (truncated $g$, scaled outcome, weighted inner fits), and the one-class
rule is the implementer's own deviation.

Fix:
- Truncation: in W-g4, refit with a scalar `g_bounds` that binds at the chosen row (for example
  0.45 on `support`, or pick a row whose fitted $g$ is below the bound) and assert the change is
  $(2A-1)\Delta Y/\max(g, \ell)$; assert on the draw that $g < \ell$ there, so the witness is
  nonzero.
- Inner weighting: extend the weights spy to the outcome and treatment learners (a spying
  `outcome_learner=`), and assert the 25 inner fits receive the training rows' weights up to
  scale (my probe shows they do today: 30 fits, sample-weight SD about 0.41).
- Scale: a W-g4 case on a continuous outcome in $[a, b]$ with declared `q_bounds=(a, b)`, asserting
  the change is $(2A-1)\Delta Y / \{(b-a) g\}$.
- One-class: a stub classifier test where every positive-weight row of a fold carries one label
  (a law with a large constant positive effect), asserting the constant rule and that the
  classifier was never fitted; the flipped-constant mutation must fail it.

### 2. MINOR: an inner fold without a treated row crashes with a raw scikit-learn error

Location: `fit_fold_rule` (`random_partition(inner.n, INNER_FOLDS, ...)` then `fit_inner`).

Why: the outer split has a preflight ("a learned-rule fit whose treatment arm is held by fewer
than two units, or whose drawn split leaves a training complement short", `DataError` with a
remedy, `cv-tmle.md`). The inner partition has none, and it is unstratified. On n = 60 with 3
treated rows, `TMLE(learned_rule=LearnedRule())` fits, and the same fit with
`loss="blip", learner=LinearRegression()` raises `ValueError: This solver needs samples of at
least 2 classes` from deep in an inner treatment fit. `CLAUDE.md` asks for explicit refusals that
say what is missing.

Fix: after drawing the inner partition, check every inner training complement for both arms (the
same rule the outer preflight applies) and raise `DataError` naming the inner cross-fit of outer
fold $v$ with the remedy "a larger sample, fewer outer folds, or `loss='plug_in'`". A unit test
on a 3-treated sample pins it. Stratifying the inner partition by arm (rows only) would make the
failure rarer but still needs the check.

### 3. MINOR: `_LEARNED_RULE_ID` C6 still says "no observation weights, clusters"

Location: `src/cleverly/targets/builtin.py`, `_LEARNED_RULE_ID`, the C6 assumption (stale since
PR A); its `references`.

Why: the user-facing identification text contradicts the shipped contract, which admits known
weights and `id=` (the C6 row of `point-treatment-tmle.md`, "Learned rules"). The references also
omit the source of the rule learners this PR ships.

Fix: replace C6 with the doc's row: "C6: iid rows; or, under id=, iid clusters of bounded size
whose number grows with n, with a fixed number of folds and at least 2 clusters in every
validation fold; known, fixed and bounded observation weights under weights=; no missing outcomes
or intermediate variable". Add "Luedtke & van der Laan (2016)" to `references`. Grep for any test
that pins the old string (none today).

### 4. MINOR: a `SuperLearner` member without `sample_weight` reaches the warn-and-fit path

Location: `_learner_refusal`, the `supports_sample_weight` checks (construction and row 13).

Why: section 2.3 says a learner without `sample_weight` support is refused, "not passed to the
shipped warn-and-fit path". `supports_sample_weight(SuperLearner)` is true, so
`SuperLearner(library=[LogisticRegression(), KNeighborsClassifier()], task="classification")` is
admitted for `weighted_classification`. `SuperLearner.fit` then fits the KNN member unweighted with
a warning, so that candidate learns the majority sign the refusal exists to prevent, and the
ensemble may weight it. The same holds for a blip `SuperLearner` under `weights=` (row 13). The
default library's three members all take weights, so only a custom library reaches this.

Fix: in `_learner_refusal` (and `_weighted_learner_refusal`), when the learner is a
`SuperLearner` with an explicit library, require `supports_sample_weight` for every member and
name the offending member in the refusal. One parametrized case in `TestTheDeclaration`.

### 5. MINOR: `blip_quantiles` of a rule-learner fit describe a function that is not the rule

Location: `learned_rule_split`, `LearnedRuleSplit.blip_quantiles`; the record table in
`point-treatment-tmle.md`.

Why: the doc is accurate that they describe the outer regression, but the field then carries no
information about the rule or about C3. For a rule learner, the updated C3 text in `builtin.py`
reads "the limit score of a declared rule learner sits at its threshold on a set of probability
zero", and the record has nothing a reader can inspect for mass at that threshold. The rule
learner's score is computed on the validation rows in `rule_learner_treat` and discarded.

Fix: record per fold the quantiles of the rule learner's score minus its threshold
($\hat b_v$, or $\hat P_v - 1/2$) on the validation rows, at `BLIP_QUANTILE_LEVELS`, as
`score_quantiles` (equal to `blip_quantiles` for the plug-in rule, or empty there), and say in the
record table which one speaks to C3. If the implementer prefers to keep the record as it is, at
least have `describe()` say that the quantiles are of the outer regression.

### 6. MINOR: `cv-tmle.md` "The refusals a caller can meet" lacks the new refusals

Location: `docs/technical-reference/cv-tmle.md`, rows 402 to 407.

Why: section 4 of the plan puts each PR's refusal rows in `cv-tmle.md`. That table lists every
learned-rule refusal with its remedy, and it has no row for the construction refusals of
`LearnedRule` or for row 13 (blip with `weights=` and no `sample_weight`), whose remedy is a
different learner. `scope-and-refusals.md` and the "Learned rules" table have them.

Fix: one row: "`LearnedRule(loss=...)` with a learner that does not suit the loss; `loss='blip'`
with `weights=` and a learner whose `fit` takes no `sample_weight`" | `CapabilityError`
(`invalid_declaration`) at construction, and before any learner for the weighted row | the
remedy text of each.

### 7. MINOR: the C3 projection sentence needs its conditions

Location: `point-treatment-tmle.md`, "Rule learners", second-to-last paragraph: "For the blip loss
with $g$ correct, that limit is the least-squares projection of the true blip on the learner's
class, whatever the outcome regression."

Why: true for a least-squares learner over a fixed class (the W-g1 basis), with the truncation not
binding and, under `weights=`, the weighted projection under the tilted law. For a
`SuperLearner`, a forest or a regularised fit, "the learner's class" and "projection" are not
defined, and a statistician will read the sentence as a general property.

Fix: "For the blip loss with $g$ correct and a truncation that does not bind, a least-squares
learner over a fixed class converges to the $L^2(P_0)$ projection of the true blip on that class
(under `weights=`, the weighted projection in the tilted law), whatever the outcome regression's
limit." Keep the W-g1 numbers as the evidence.

### 8. NIT: the bounds resolve at the full sample's effective n; say so

Location: `TMLE._rule_g_bounds`; RULE_CLASS `_PSEUDO`; the "Rule learners" paragraph.

Why (the caller's question): resolving `g_bounds="auto"` at the full-data effective $n$ is right,
and I would not move it to the inner $n$. The bound depends only on $n$ and the known weights,
never on an outcome or a treatment, so $d_{nv}$ reads nothing of fold $v$'s validation $(A, Y)$
(under C6 the weights are known design constants). It is the number `result.config.g_bounds`
records, so the harness and any refit read one value from the result. The alternatives (the
$T_v$ $n$, or the inner training $n$ of about $0.64n$) change the bound by a factor of about 1.2 at
n = 2,000 (0.0147 versus 0.0169 at $T_v$), and every choice tends to 0, so the rule's limit is
the same. The truncation is a regularisation of the pseudo-outcome, not a condition of the
interval. The only text change: say "truncated at the fit's resolved `g_bounds` (resolved at the
full sample's effective size, the value `result.config` records)" in RULE_CLASS and the doc.

### 9. NIT: the timing claim has no evidence

Location: `point-treatment-tmle.md`, "a fit at n = 2,000 with logistic learners takes about 5.7
times the plug-in fit".

Why: I measured 5.7 on this machine, but a timing is machine-dependent and no artifact backs it.

Fix: state the structural count ("each outer fold adds 5 inner outcome and treatment fits and one
rule-learner fit, about six times the nuisance fits"), and cite the study pilot's timing once it
exists.

### 10. NIT: a `SuperLearner` rule learner uses 5 internal folds, not `learner_folds`

Location: `fit_fold_rule`, `resolve_learner(learner, task=task, random_state=seed)`.

Why: the inner nuisances use `self.learner_folds` through `_resolve_learner`; the rule learner
falls back to `resolve_learner`'s default `n_folds=5`. It matters only for a `SuperLearner` rule
learner without its own `n_folds`.

Fix: pass `n_folds` through `fit_fold_rule` from the estimator, or document the choice.

### 11. NIT: the tie convention is unpinned

Location: `FoldRule.treat`.

Why: mutation M14 (`>=`) survives. With continuous scores a tie has probability zero, but a
discrete $W$ with a saturated learner can give an exact zero cell mean.

Fix: one test with a stub learner that predicts exactly 0 (blip) and exactly 0.5 (classifier) on
some rows, asserting control there.

### 12. NIT: "5 inner folds" is not always 5

Location: `INNER_FOLDS`; the doc table "over 5 random inner folds of $T_v$".

Why: `random_partition` reduces the folds with a `UserWarning` when $T_v$ holds fewer than 5
clusters (4 clusters in 2 outer folds gives 2 inner folds). Admissible, since the inner
cross-fit is a rule-quality choice, but the doc states 5.

Fix: "5 inner folds, or one per cluster when $T_v$ holds fewer than 5 clusters".

### 13. NIT: the harness's inner-seed check is tautological

Location: `tests/studies/_learned_rule_law.py`, `fold_rule`
(`if seed != inner_seed(split_seed, fold)`).

Why: the record's seeds come from the same `inner_seed` call, so the check cannot fail unless the
record is corrupted. More importantly, rule L4 for a rule learner refits through the package's own
`fit_fold_rule` and `_inner_rule_nuisances`, so it checks reproducibility from the record, not
the construction. That is enough for the truth (the target is the value of whatever rule was
learned), and the construction's correctness rests on W-g2 and W-g4. The study should say so
(see the study inputs below).

Fix: keep the check as a record-integrity guard and say so in the docstring, or drop it.

## Judgement of the stated deviations

| deviation | judgement |
| --- | --- |
| no default learner | accept. The default library clips to [0, 1]; the plan says "the declared learner"; no study covers any default |
| construction refusals by type, clip and `sample_weight` | accept, with finding 4 for a `SuperLearner` library |
| row 13 (blip, `weights=`, no `sample_weight`) | accept. Without it the fit would learn the unweighted population's rule silently. Its position after F27 is pinned by a test. Add it to `cv-tmle.md` (finding 6) |
| one-class fold gives the constant rule | accept: with every positive-weight row on one label, that label minimises the weighted 0-1 risk everywhere. Untested (finding 1) |
| `blip_quantiles` describe the outer regression | accurate as documented, but uninformative (finding 5) |
| qualifier `rule_learner_<loss>` → experimental | accept. Tested for the plain, weighted and clustered fits |
| `RULE_CLASS` a dict keyed by loss | accept. No other caller |
| inner seed `SeedSequence([split_seed, v])` | accept. Distinct across folds and splits, recorded, and the repeats test shows each split's seeds equal the single fit's |
| $g$ bounds at the full-data effective n | accept (finding 8) |
| classification weight $\lvert D\rvert\cdot w$ | correct: the tilted-law risk $E_w[\lvert D\rvert\,1\{d \ne \mathrm{sign} D\}]$ |
| rule $1\{P > 1/2\}$ | correct for the weighted 0-1 risk; the source's $Z(x) = I(x \ge 0)$ differs only at $D = 0$, where the weight is 0 |

## Checked and fine

- Pseudo-outcome: scale (scaled $Y$ and scaled $\bar Q$; the sign of the blip is invariant to the
  positive scale, and the scaler is data-free given C1's required `q_bounds`); arm coding (the
  sorted levels, so arm codes other than 0/1 work); the arm's own truncated $g$ (M8 caught).
  Under `weights=`, the inner $\bar Q$ and $g$ are the weighted fits, so
  $E_w[\tilde D \mid W]$ is the tilted-law blip when either is correct, which matches the tilted
  target of PR A.
- Leakage: M3 (inner nuisances that saw outer validation rows) fails W-g3 and W-g4. No code
  path reads `nuisance.outcome.arms` of the outer fit for a rule learner. The W-g3 mutation
  (`OuterPseudoOutcome`) moves the rule on the witness draw.
- Clusters: inner folds keep clusters whole (`random_partition(cluster=inner.cluster)`, cluster
  codes re-derived by `subset`), and `groups` reach the rule learner (M4, M9 caught).
- Refusal order and placement: construction refusals raise `invalid_declaration` before any data;
  row 13 runs before any learner (`NeverFit.calls == 0`).
- Record and serialization: `loss`, `learner` (plain name) and `inner_seeds` round-trip through
  `save`/`load` and `dumps`/`loads`; `FrozenLearnedRule` keeps the loss and learner, and a frozen
  replay records no inner seeds. No migration code.
- `repeats > 1`: the point is the mean of single-split fits bit for bit, and each split's inner
  seeds equal the single fit's. `retarget` reproduces the point from the saved rule. `refute`
  `placebo`, `subset` and `random_common_cause` run on a blip fit.
- W-g1 to W-g4 can fail: W-g1's share and values are recomputed from population projections in
  the test (0.1474; 0.55475 versus 0.56019), and the fit's truth gap must exceed 0.002; W-g2's
  identity fails under M1, and its majority-sign check confirms the witness cell is nonzero;
  W-g3 under M3; W-g4 under M2, M3 and M8. W-g2's majority-sign "mutation" is computed in the
  test, not in the code, but the code mutation (M1) is caught by the identity, so it serves.
- Docs: the "Rule learners" section, the refusal row, the record table, `evidence.md`,
  `index.md` row 27, `scope-and-refusals.md`, `references.md` (Appendix A read 2026-10-30) and the
  roadmap agree with the code, apart from findings 6, 7, 9 and 12. The pseudo-outcome is labelled
  the package's choice, as section 2.3 allows.
- `CausalStudy.identify(LearnedRuleValue(rule=...))` gives the engine's point and a functional
  expression that names the pseudo-outcome.

## Study design inputs (`learned-rule-learners`)

What the design must declare or check, given the code:

1. Cells at `misspecified_limit`, n = 2,000 (the existing law), main-terms `outcome_learner()`,
   `treatment_learner()` (correct, so the blip limit is the projection of the true blip):
   (a) blip with `PolynomialFeatures(2)` + `LinearRegression`; (b) weighted classification on the
   same basis with `LogisticRegression` at a declared `C` (the effective penalty scales with
   $\lvert\tilde D\rvert$, so `C` changes the rule; the unit tests use 1e6). Rows, unweighted,
   pooled targeting, `repeats=1`, $V = 10$ as in `learned-rule-cvtmle`.
2. Declared limits from population quadrature, before any run: for (a) the share 0.1474 and the
   values 0.55475 / 0.56019 / 0.56025 that W-g1 already computes; for (b) the limit of the
   weighted logistic projection of the sign of $\tilde D$ on the basis. That limit depends on
   the law of $\lvert\tilde D\rvert$ given $W$ under the inner limits (the logistic main-terms
   $\bar Q$ projection and $g_0$), so it must be integrated over $(W, A, Y)$, not read off the
   blip. Check C3 for both: the declared share of the grid where the limit score is within a
   small $\epsilon$ of its threshold, so neither limit is exceptional.
3. Truth: per replication, rule L4 refits each fold's rule through `fit_fold_rule` with the
   recorded inner seeds and `result.config.g_bounds`. Declare that L4 here is a reproduction
   from the record through the package's code (finding 13), that the target is the value of the
   realized rule whatever its construction, and that the construction's correctness rests on
   the W-g2 and W-g4 unit witnesses. Pilot the L4 refusal rate (0 expected with these
   deterministic learners) and the harness cost: each replication fits the inner cross-fit
   twice (fit and refit), about 11 times the plug-in study's fit time.
4. Truncation: declare `g_bounds="auto"` and check from the law's $g_0$ range that the bound
   does not bind in the limit, so the projection limits in item 2 hold.
5. Control that must fail: the fold-locality control (`ValidationRowRule` with
   `validation_rule`), which fits the rule learner on fold $v$'s validation rows to the
   pseudo-outcome of the outer cross-fitted nuisances. Pilot that it under-covers at n = 2,000:
   with a 6-term basis at $n_v = 200$ the optimism may be small. Size from the pilot, and if the
   gap is too small to detect at the budget, declare it before the run rather than changing the
   learner for the control only. Under (b) a one-class validation fold makes the control's
   `LogisticRegression` raise; declare how a replication that hits it is handled.
6. Value-gain row versus plug-in: reporting, paired on the same draws and fold seeds, read on the
   per-replication truths (oracle), since the population gap (0.0054) is about a quarter of an
   SE at n = 2,000. Declare the expected sign and size from item 2.
7. Support row: the key must carry `rule_learner_blip` or `rule_learner_weighted_classification`
   and the unweighted, row, pooled, `repeats=1` scope, so weights, clusters, fold targeting and
   `repeats > 1` stay experimental. A distinct named seed stream; the inner seeds derive from
   the fold seed by `SeedSequence([split_seed, v])` and need no stream of their own.
8. The study modules must be in the manifest's module list
   (`_rule_learners.py`, the harness changes), which `test_study_provenance.py` checks.
