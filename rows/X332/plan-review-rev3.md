**Verdict: amend then implement.** Seven of the eight findings are closed or closed up to a small correction. The fix for a contrast at SE 0 would not run as written, because the variance it tests for 0 is not exactly 0.

- Plans commit read: `d4ab337e`, plan rev 3, against rev 2 at `84dcff654b`. Code: cleverly-tmle `102bf605`. Only the fixes were read. Section 2b was not judged.
- Counts of new findings: 0 blocker, 1 major, 3 minor, 1 nit.
- The checks were short scripts in a scratch directory outside the repository. Each finding says what its script ran.

## The 8 findings of the second review

| finding | state | note |
| --- | --- | --- |
| 2 the subset refutation | closed for the subset test and its ladder | the text about the placebo is wrong (new finding 3), and the noise test now has two answers (4) |
| 3 `contrast()` at SE 0 | **open** | the branch never runs for `contrast()`: new finding 1. It is also not what the pilot did: 2 |
| 5 containment | closed | the claim for two learned values is right. The SE 0 branch breaks the claim for one: 2 |
| 1, 4, 6, 7, 8 | closed | for 1 see "The other checks" |

## New findings
### 1. Major. The curve variance of a user contrast is about 1e-36, not 0, so neither SE 0 rule runs

Section 2 sets C to 0, and section 3.6 returns [psi, psi], where the curve variance "is 0". `smooth_contrast` takes its gradient by central differences, so two identical curves leave a remainder. Package fits where the rule treats everyone in every fold, beside `Static(1)`, 503 rows, 5 folds, 3 seeds for each kind of report:

- `ate_learned_rule`: exactly 0.
- `contrast()`, difference, either direction: about 1e-36 (binary outcome) and 1e-35 (continuous). Ratio: 2e-36 to 1e-23.

The two input curves are equal in every row. So `contrast()` keeps the whole term, which is what finding 3 of the last review described: up to -.019 to .016 around an exact 0. A continuous outcome and a ratio fail too. They do not use MOVER, so the two branches could not help them: only the rule in section 2 can, and it also tests for 0. The pilot tests `vd > 1e-14`, not 0.
**Fix.** Decide it once, where a contrast is built (`smooth_contrast` and the ratio builder): the term is dropped when the contrast's curve variance is at most 1e-12 times the sum over its inputs of (slope squared times the input's curve variance). Rounding gives 1e-18 or less of that sum, and one row that differs gives far more. Store the outcome on the record, and let MOVER read it (finding 2). Test difference and ratio, both directions, binary and continuous, with "compare with 0" as the mutation.

### 2. Minor. [psi, psi] is not the pilot's branch, and it is shorter than today's interval

Section 3.6 says "The pilot has this branch". The pilot drops C from both means and then runs MOVER. That gives today's interval, which is not a point, because the logit limits of a mean are uneven. The same fits (binary outcome) give today:

- `ate_learned_rule`, fold-evaluated: [0, 0], p-value `nan`.
- `contrast()`, and `ate_learned_rule` in the stacked report: -.009 to .009, p-value 1.

At 2,000 rows and means of .6 the width is about .0008 on each side. So [psi, psi] breaks the containment claim for one learned value, and "today's bit for bit" for a constant rule. It also misses where the truth is not exactly 0, which is 3% to 5% of the SE 0 samples at `weak_blip`, constant .05 and constant .2. The table shows the difference: at constant .2 against all, `contrast_call` is .970 and the point reading .964. The planned test "the inverted p-value is 1" would fail for the fold-evaluated `ate_learned_rule`.
**Fix.** Do what the pilot did: when the term is dropped, `_mover_interval` and `_grid_limits` read both means' curve variances. The result is today's interval and p-value on every scale. Correct 3.6, the claim of [0, 0] for `contrast()`, and the SE 0 row of section 4: equal to today's bit for bit, p-value included.

### 3. Minor. The placebo learns the rules again

Sections 3.9 and 6 put the placebo among the tests that hold the rules fixed, and section 4 asks that its record be equal with and without the term. `refute.py` calls the placebo refit without `hold_rule`, and `learned-rules.md:304` says that it "refits as the fit did". A trace of the rule type in the refits gives `LearnedRule` for `placebo`, and `FrozenLearnedRule` for `random_common_cause` and `subset`. Only a placebo of a frozen replay holds the rules.

Its record prints the refits' own standard errors and "mean reported SE over SD of the draws". The scatter of relearned rules holds the covariance between folds, so the refits must read the full SE there (`:7185`). With the curve's SE that ratio would be about .7 with no effect, where .53 of the variance is missing. The verdict reads neither number.
**Fix.** Say that the placebo refits compute their own term and `:7185` reads the full SE, that only the numerical floor reads the curve's SE, and that its estimates, t and p-value stay as they are while its standard errors and the ratio change. Change the test to that. Count the extra pair fits of each placebo draw in the refit plan and on the run-time page.

### 4. Minor. One line cannot give two standard errors

Section 3.9 changes `:7107` to the curve's SE. The same variable is the unit of the `random_common_cause` shift and spreads (`:7455`, `:7474`), printed as "standard errors". Section 6 says that such shifts read the full SE and get smaller. Both cannot hold. The noise test compares paired refits and has no verdict, so its unit should be the reported SE, as section 6 says.
**Fix.** Keep `:7107` full, and add a second value, the curve's SE, passed to `_subset_scatter` (record and ladder) and to the placebo's floor only. Test that the noise shift equals the raw shift divided by `std_error`. Section 3.9 should also say that the noise test keeps the rules fixed and why it is excepted.

### 5. Nit. Two lists

- Section 3.9 names `score.py:629` and `:789`. `:639`, the common threshold of `score_check`, takes the largest `plugin_std_error` and needs the curve's SE too. So does `:1081`, the scale of a rule's bound, which is read beside `residual_se`.
- "A negative control's own Wald test, which learns the rules again" is not true of a frozen replay. The full SE is still the right reading, since that refit holds no pair rules and its full SE is the curve's.

## The other checks
- **The frozen rule.** Three places copy one: `rows`, `freeze_learned_rule` and `_in_place_replay`. `frozen_rule_replay` only attaches it, or goes through `rows`. The callers in `refute` (subset, noise, bootstrap, measurement error), the refit plan and simulated confounding start from `frozen_rules_in_place`, which builds a new object without pair rules. `benchmark` does too. Every other refit on changed data keeps the source fingerprint and refuses. A rule frozen again from a replay reads the replay's stored rules, so a replay on other folds must store no pair rules there. The plan's "computes the term only when" should cover the storage as well.
- **The other readers of the SE.** Full is right at `:6954`, `:6993`, `:7025` and `:7609`, and in `CoverageStudy`, which reads it beside the interval. The bootstrap records hold the rules, so their refits have no term.
- **Containment for two learned values.** Right. If the implied correlation is clipped at 1, the variance that MOVER recovers is above the difference's own. If it is clipped at -1, it is (s1 + s0)^2 with the full SEs, which is at least the same with today's, and so at least today's variance.
- **The arm leverage correction.** Right. `_leveraged` sends every fit with a learned rule to `_composition_labelled`, which sets a label and no record, for the known regimes as well. `contrast()` then finds no record to share, and `retarget` returns its estimates before the correction, so it applies none.
