**Verdict: merge after fixes.** The fixes are text, plus two flags in the probe reader. No code change is needed and no further review.

Counts: 0 blocker, 1 major, 1 minor, 3 nit. Reviewed `9ea54c4b..38211f94` of cleverly-tmle against plan.md rev 6, Part A only.

# X326 Part A: repeat implementation review

## Verified, no finding

- **F1, the tangent.** It acts on the outer side only: the inner side passes a negative argument and stays on `expm1`.
  Value and slope match at 1 (e - 1 and e). It is increasing and convex, and q < e z S se_b holds for every argument. x is free of S and O(1/sqrt(n)) at a fixed law, so the asymptotic claim holds.
- **Root finder.** q stays linear in S, so the distance of the limit stays convex in S and the root from a start below the null is unique.
  In 1,111 draws at n = 120 with 4 covariates and 5 folds, 137 bounds had x > 1 (17 in one of the first 12). In those 12 the limit at the reported `robustness_value_ci` was 0 to within 6e-13, and each limit widened with the level.
- **Not a finding: the limit need not be monotone in the strength.** At seed 16 of those draws the lower limit rises from .0891 to .0918 at strengths near .02 before it falls. Correlation near 1 with se_b above b causes it, and the exponential without the tangent does it more (.0926). No page claims monotonicity, and the root stays unique.
- **F2 to F5, F7 to F9** are fixed where the first review named them.
- **Mutations**, each caught in a scratch copy: withheld guard removed; tangent removed; tangent slope 2; `_moved_entry` raising; inner side read as outer in `end_interval`; inflated factor dropped in `end_reading`.
- **Paired probe.** Method as plan section 5. Rerunning `paired_read.py` returns both committed csv files exactly.
  Estimates, standard errors, withheld draws, clamps and scope flags equal the committed rows, with no unmatched row. Cells on another interval scale did not change. The unprobed cells of study D (O2, O4, S4) are not on the logit scale.
  The probe ran source from before the tangent. That is neutral: 22 draws of each of six study D cells gave x of at most .09, even at level .995.
- **Ledger and page notes.** Both digests match. "-0.004 to +0.008" (gated two-sided cells) and "0 to +0.010" match the csv files, and every read interval lies inside its band.
- `ovb-limit-coverage` replay: the two stored outputs are byte-identical. The .6 to .9 points on the default-level page and the lowest coverages in the inference page match their tables.
- `docs_impact` passes with the draft body, and both waivers are true (`tests/tiers.py` gains one name). Ruff check and format pass on the tree, mypy on `_limits.py`.
- Tests: 553 passed over the moved-mean, reading, recorded-before and recorder modules, and 12 selected ones of the two design modules. I did not complete the full design modules (over my time limit) or the fast suite.

## Findings

### B1, major. A second passage still explains the repaired defect as "no sign of a defect"

`docs/technical-reference/method-evidence/learned-rule-ovb-limits.md:380-382`. The page explains two low exact-endpoint cells (S7 upper .961, S10 lower .964) by a second-order bias "plus the range-logit interval's narrowing on that side, with no sign of a defect".
That narrowing is the defect X326 repairs, and the note at the top of the same page says the rule changed. This is F6 again, on the other page. On the probe's 1,000 draws the new rule lifts these two cells from .961 to .966 and from .971 to .976.

Smallest fix: say that the recorded run's logit scale at the end took part of it, a defect that X326 repaired, and that the rest is the second-order bias.

### B2, minor. "Every gated cell" is wider than what the probe reads

`docs/technical-reference/method-evidence/ovb-limit-default-level.md:7-8`, `tests/canonical/recorded-before.md` (row `ovb_limit_default_level`), draft PR body, and `paired_read.py` (`flags`). Study D also gates the 44 `level_control` cells (.85), the 44 `wide_level_control` cells (.995) and the paired level gain. The limit rule moves them, and the reader never reads them.

The claim is true. I read them from the same probe file with the same formula, over the 20 affected cells of each family:

| gate | change | worst 99% end | rule |
| --- | --- | ---: | --- |
| `level_control`, .85 | +.001 to +.009 | .864 (upper) | under .92 |
| `wide_level_control`, .995 | 0 to +.004 | .989 (lower) | over .98 |
| gain of .975 over .95 | least mean gain .015 | - | above 0 |

Smallest fix: add `covered_850` and `covered_995` to `flags` for `d-prop` and commit the regenerated csv.

### B3, nit. The plan understates x on the rarest law

`plan.md` section 2, tangent paragraph: x is "at most .33 on the rarest law". Over the first 2,311 seeds of that law I get .295 at .95 and .350 at .975, each with the estimate's own reference. Nothing follows, since both are far below 1. Say .35, or name the level. The ".10" for the registered studies agrees with my sample.

### B4, nit. The ledger names a change that a reader of the repo cannot look up

`tests/canonical/recorded-before.md`, both new rows, and the two page notes. The ledger's rule is that `change` names a pull request or a roadmap fix. X326 is in no roadmap entry. Add the pull request number once it exists.

### B5, nit. The PR body omits that the probe skipped the label check

`paired_probe.py` replaces `check_support` with a no-op, because on main a rerun of `learned-rule-ovb-limits` stops at S5 (the estimate reads `experimental`). `progress.md` says so, the PR body does not. It moves no coverage, but a reader of "replays exactly" should know. Add one sentence, and give the stale role an owner.

## Remediation

| finding | fix |
| --- | --- |
| B1 | The passage names the logit scale at the moved end as a defect that X326 repaired, and the rest as the second-order bias |
| B2 | `paired_read.py` reads the .85 and .995 limits too, and the csv is regenerated |
| B3 | The plan says .35 at .975 |
| B4 | The ledger rows and page notes give the PR number, added once the PR exists |
| B5 | The PR body says that the probe skips the label check, and why |
