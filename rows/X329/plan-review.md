**Verdict: amend then implement.**

Plan revision read: rev 1, 2026-12-24. Code read at cleverly-tmle `946392b3`; the prototype (`19ac5019`) was used only to run fits.

Counts: 0 blocker, 2 major, 7 minor, 1 nit.

The cross-fitted change is right, and it is not a loosened check. The plan must limit it to cross-fitted fits (finding 1) and correct its claim about the studies (finding 2).

## Verified claims

| claim | result |
| --- | --- |
| `composition_count` skips an empty arm and returns the smallest arm share; `_regime_rows` reads the rows that follow *any* regime | true (`_arm_leverage.py:590-658`, `tmle.py:646-666`) |
| `regime_counts` counts a known regime's followers as one block | true (`_arm_leverage.py:661-790`) |
| PR 1257 (merge `4940e26b`, 2026-12-22) brought the label | true (`git log -S_composition_labelled`) |
| The one-block count is never below the smallest arm's on the same rows | the proof is correct |
| S5 table: 2 and 80 labelled; smallest one-block counts 82.7 and 206; 12 draws with no treated follower, all supported | reproduced from the stored labels |
| The 80 labelled draws cover 0.850 at SE/SD 1.02; the lowest tenth covers 0.90, and 328 of its 408 are unlabelled | reproduced |
| Fresh replay: 896 fits cover 0.959. `Static(0)` on the labelled draws has mean z 1.12 and covers 0.81 | reproduced from the stored replay |
| Contrast pilot: 0.932 to 0.953, no trend in the count | reproduced from the stored pilot |
| `check_support` compares the label with the cell's role, and only `learned-rule-ovb-limits` calls it | true (`learned_rule_ovb_limits.py:361`) |
| No registered verdict reads this label except through `check_support` | **false**, finding 2 |
| Sweeps and derived risk ratios reach the label through `_retarget_leverage` | true (`positivity.py`, `_derived.py`) |
| Longitudinal analogue | consistent: `sparse_history_labels` already reads one count over the rows that follow the history |

Check 3 (reading of the labelled draws): no finding against the explanation. The standard error is not short, the same rules cover on fresh samples, and `Static(0)`, which reads no treated row, misses by the same amount on the same draws. The label catches 80 of the 408 draws in the affected tenth. Removing it is defensible because the reason is parity with the shipped known-regime rule, not the study. Finding 3 asks for the larger evidence to be stated.

Check 4 (contrasts): safe. Finding 5 is about the stated reason only.

## Findings

### 1. Major. The change also loosens in-sample fits, where the argument does not hold and nothing was measured

The floor for `cross_fit=False` is 160 for another reason: the nuisance fits "read the rows they divide by and overfit a sparse arm, which the leverage does not capture" (`docs/technical-reference/inference.md:376-380`). A one-block count measures leverage only, so it cannot answer that. Every pilot in the plan is cross-fitted.

I fitted `TMLE(learned_rule=LearnedRule(), cross_fit=False)` on a binary law with two covariates, P(A = 1) about 0.10 to 0.15, a pairwise-interaction logistic outcome model (the shape row T43 covers), and 700 draws a law. Coverage is of the value of the fitted rule.

| fits whose arm count is under 160 and one-block count at least 160 | n | median counts, arm and block | coverage (99% interval) | label after the change |
| --- | --- | --- | --- | --- |
| n = 2,000, P(A = 1) near 0.15 | 406 of 700 | 117, 183 | 0.919 (0.877 to 0.950) | `supported`, row T43 |
| the three laws together | 461 of 2,100 | | 0.915 (0.876 to 0.945) | `supported`, row T43 |

Today all 461 read `experimental`. The estimate is biased upward by 0.4 SD in the first row, with SE/SD 0.976. Over all 700 draws of the first law coverage is 0.939, so part of the shortfall is selection on the count. Outside T43's range the loss is larger (n = 1,000, eight covariates: 0.808 on 214 such fits), but another label catches those.

Known regimes already use the one-block count in sample, but their rule is not learned on the same rows.

**Remediation.** Use `one_block` only when `config.cross_fit` is true, and keep the by-arm count at 160 otherwise. S5 is cross-fitted, so the row loses nothing. State this in section 2 and in `inference.md`, and add a test: an in-sample learned-rule fit with an arm count under 160 and a block count above it stays labelled, and fails when the condition is dropped. Extending it to in-sample fits needs its own measurement.

### 2. Major. A second registered study records this label and gates on it

Section 5 says no registered verdict reads the label except through `check_support`. `ovb-limit-default-level` fits the same S5 cell. It stores `status` for each draw, and its "in-scope share" leg needs a lower end of at least 0.90 (`ovb_limit_default_level_properties.py:83, 385, 405`). Its committed `property-replicates.parquet` holds, per limit, 476 of 20,000 S5 z = 1 draws and 20 of 20,000 z = 0 draws as `sparse_arm_plugin`, all with `in_scope = 0`. The published shares and in-scope coverages (`in_scope_share` 0.970 at z = 1, 0.993 at z = 0) therefore move.

No verdict should flip. The share can only rise. Coverage over every reported S5 z = 1 limit, in scope or not, is 0.942 to 0.951, inside the 0.92 to 0.98 band. So no rerun is needed, but "no registered number moves" is wrong.

**Remediation.** Correct section 5. Add a row to `tests/canonical/recorded-before.md` for `ovb_limit_default_level`, with its Recorded before note in `ovb-limit-default-level.md`: moved, the in-scope share and in-scope coverage of S5; stands, for the reason above. Recompute the shares from the one-block labels on a sample of the 496 draws and record the result. Run `test_recorded_before.py` and the two `test_ovb_limit_default_level_*` modules.

### 3. Minor. The conditional shortfall should use the larger committed evidence

The plan states 0.850 on 80 draws. The committed draws of `ovb-limit-default-level` are six times as many: 476 z = 1 draws are labelled, and 461 of them report a limit. On those 461 the one-sided 95% lower limit covers 0.79, against 0.95 over all reported draws, and the upper limit covers 0.996. The miss is one-sided: the value is overstated.

**Remediation.** Give both readings and the direction in the evidence page and the T47 `limits` text. Say that the draws now read `supported`.

### 4. Minor. "The interval is not short because an arm has few followers" holds only when the arms' residual variances are comparable

A count of $h^2$ ignores the residual variance. I fitted learned EP rules that treat a 3% subgroup (n = 1,000, cross-fitted, 260 draws, treated residual SD 20 times the control's). The changed fits have median counts 10.9 by arm and 558 as one block, and cover 0.926 with SE/SD 0.944. The 92 with an arm count of at most 10 cover 0.848 (99% interval 0.728 to 0.930). There the by-arm warning was right. These fits stay `experimental` for another reason (no row covers them). In a configuration a row does cover (T51, binary outcome, treated count 8.4, block 580, 167 draws) coverage was 0.940, so I found no cross-fitted fit that silently turns `supported` with a short interval.

The plan's own pilot stops at a ratio of 10 and reports no coverage by count.

**Remediation.** Limit statement 3 of section 1 to comparable residual variances, report `heteroscedastic_pilot.py` by arm count, and state the limit in `inference.md`. It already applies to known regimes. A count weighted by squared residuals would be a separate item under roadmap F44(e).

### 5. Minor. The parity argument stops at the contrasts, and the plan does not say so

For known regimes that share rows, `regime_counts` labels the contrast at the smallest *one-block* count of its two regimes (`_arm_leverage.py`, the `labelled[name]` branch). The same contrast with a learned rule keeps the by-arm count. The difference is on the cautious side, and the variance argument in section 2 supports it.

**Remediation.** State the difference in section 2 and in `inference.md`.

### 6. Minor. The change creates a new mismatch at an intermediate level

`ey_regime[Static(1)]` at a level will count its own followers, while `ey1` at the same level still takes the smaller of both arms. The two have the same weights and rows, which is the mismatch section 1 objects to.

**Remediation.** Either count an arm mean at a level on its own arm, or name the difference as out of scope with an owner.

### 7. Minor. The documentation list is incomplete

These also state the by-arm rule or say "one treatment arm":

- `docs/user-guide/inference.md`, "Treatment groups with few effective rows"
- `docs/roadmap.md`, F44 part (e)
- `docs/technical-reference/inference.md`, the `sparse_arm_plugin` row of the status table, beside the correction section
- `docs/technical-reference/method-evidence/ovb-limit-default-level.md` (finding 2)
- `StatusRecord["sparse_arm_plugin"]` in `_inference_status.py` ("the smallest over the arms it reads") and `SPARSE_ARM_UNCORRECTED` in `_summary/vocabulary.py` ("few effective rows of one treatment arm"), which a user sees and which is wrong for a one-block count
- docstrings of `_with_leverage`, `_composition_labelled`, `label_sparse_arms` and `composition_count`

X319 edits `_composition_labelled`'s docstring, so agree who changes it.

### 8. Minor. The test table misses routes that the change touches

Not covered: in-sample fits (finding 1); a missing outcome and unequal weights in the block; repeated splits (smallest over draws, and `nan` in one draw); three arms; the `ey_optimal_rule` name; and a retarget at the fit's own bounds reproducing the label.

**Remediation.** Add them as cases of the parity and hand-count test. Each fails if its factor is dropped from the block.

### 9. Minor. Existing tests pin the current signatures

On the prototype, `tests/unit/test_arm_leverage_compositions.py` gives 3 failed, 27 passed: both cases of `test_a_draw_without_a_count_labels_the_report` and `test_a_policy_reads_only_the_arms_it_assigns`. Their stubs lack `regimes` or take two arguments to `_regime_rows`. No behaviour is wrong.

**Remediation.** List the edits in section 4, and keep each test's mutation control.

### 10. Nit. Two populations in one sentence

Statement 3 of section 1 gives coverage on 896 fits (1 to 20 treated followers) and SE/SD on 861 (1 to 19). On the 896, SE/SD is 1.029. Use one population.

## Remediation (plan rev 2)

| finding | answer | where |
| --- | --- | --- |
| 1 | adopted: one block on cross-fitted fits only, with a test | sections 2, 3, 4 |
| 2 | adopted: every one of the 489 affected draws was refitted, not a sample | section 5, evidence/default_level_shares.py |
| 3 | adopted | sections 1, 3 |
| 4 | adopted: statement limited, limit documented | sections 1, 3 |
| 5 | adopted | section 2 |
| 6 | adopted as out of scope, owner roadmap F44(e): it errs on the cautious side | section 2 |
| 7 | adopted | section 3 |
| 8 | adopted | section 4 |
| 9 | adopted | section 4 |
| 10 | adopted: 896 fits throughout | section 1 |

## Repeat review (rev 2)

**Verdict: not clean.** Counts: 0 blocker, 1 major, 4 minor, 2 nit. The change itself in section 2 needs no edit. All findings are corrections to sections 3 and 5.

Scope: only the remediations of rev 1's findings and what they touched. Code read at `946392b3`. Refits ran on an export of the prototype `19ac5019`, not on the working tree.

### Remediations checked

| finding | answered? |
| --- | --- |
| 1 | yes. The scope is cross-fitted only, and the test fails when the condition is dropped. Documentation: R3 |
| 2 | in part: S5 is right, S4 is missing (R1), and the shares quoted are not the published ones (R2) |
| 3 | yes. On the 461 reported draws the lower limit covers 0.794 and the upper 0.996 (default strengths) |
| 4 | yes. Statement 3 is limited and the limit goes to `inference.md`. The coverage by arm count that was asked for is not reported; the 0.848 reading stands in for it |
| 5, 6, 10 | yes |
| 7 | in part: R4 |
| 8, 9 | yes. Each new test row names a mutation that would fail it |

S5 numbers reproduced from the committed `property-replicates.parquet`:

- 489 draws are labelled at some level: 20 at z = 0 and 476 at z = 1.
- I refitted all 489. None stays labelled. Estimate, standard error, truth and `covered` are identical. Six of the 461 reported z = 1 draws stay out of scope for another reason (`configuration`).
- In-scope coverage at z = 1 becomes 0.942 to 0.952, and moves by at most 0.0036.
- The 99% lower end of the in-scope share becomes 0.992 at z = 0 and 0.991 at z = 1.
- No S5 verdict flips. The gated coverage, refusal and paired-level clauses read all reported draws, so they do not move. The only gated clause that moves is the in-scope share, and it rises.
- The corrected z = 0 rows of section 1 (8 and 17) are right.

### R1. Major. S4 is affected too, and the plan names only S5

`default_level_shares.py` keeps only cells that start with `S5`. The same parquet holds 27 of 20,000 draws of `S4_s2`, a stratum's learned-rule value (cross-fitted, five folds), as `sparse_arm_plugin` with `in_scope = 0`. Section 2 changes stratum values, so these move. I refitted all 27 under the prototype: every one goes to `influence_curve` and `in_scope = 1`, with identical numbers.

- `ovb-limit-default-level`: the `S4_s2` in-scope share goes from 0.99865 to 1, and its in-scope coverage equals the coverage over all draws (0.9498 for `lower__default`, 0.9542 for `upper__measured`). No verdict flips.
- `learned-rule-ovb-limits`: S4 is in `GATED`, so `check_support` stops on such a draw as it does on S5. At 27 in 20,000, about 5 of its 4,000 S4 property draws would stop it on main. This is an expected rate; I did not run those draws. The acceptance test covers S5 only.

No other learned-rule cell of the parquet (S1, S2, S3, S6, S7) holds the label.

**Remediation.** Name S4 in section 5, in the `recorded-before.md` row and in the page note. Drop the `S5` filter in the script. Extend the acceptance label check to the 4,000 S4 property draws.

### R2. Minor. Section 5 quotes shares that the study does not publish

The study computes `in_scope_share` over reported draws (`reported_rows`; `summarize_properties`). The published values are 0.9934 at z = 0 and 0.9703 at z = 1, and they become 0.9936 and 0.9931. The plan gives 0.9386 to 0.9388 and 0.968 to 0.990 over all draws, with refused draws counted as out of scope. The committed script now drops withheld draws, so it does not print the plan's numbers either.

**Remediation.** Quote 0.9934 to 0.9936 and 0.9703 to 0.9931 in section 5 and in the page note.

### R3. Minor. The planned `inference.md` sentence is wrong for known regimes

Section 3 plans "in-sample fits, contrasts and the rest count by arm". A declared deterministic regime with no intermediate goes to `regime_counts` whatever `cross_fit` is (`TMLE._leveraged`). In sample its mean still counts its followers as one block. Its contrasts read the regimes' one-block counts, as section 2 itself says.

**Remediation.** Limit the sentence to estimates that take the label without a correction (a learned rule, or a regime at an intermediate level). State that a known regime's own rule is unchanged. Say the same in the user guide and in F44(e).

### R4. Minor. Two effects of the text change are not listed

- `shown_reason` of the `sparse_arm_plugin` record is the text that `_sparse_support` puts in `support.reason`. It says "of an arm this estimate reads", and section 3 omits it.
- `SPARSE_ARM_UNCORRECTED` is printed in the committed output of `msm-projections.ipynb` and `schedules-and-intensity.ipynb`, and `shown_reason` is too. Editing either makes those outputs stale. Both notebooks show estimates still counted by arm, for which the present words are right.

**Remediation.** Give the one-block case its own sentence, or list both notebooks and the slow notebook check that `CLAUDE.md` asks for.

### R5. Minor. "They read no label" is false for one study

`in-sample-design-width` fits `LearnedRule()` and stores `label_supported` from `estimate.support.label` (`_design_width_law.py:378`, `in_sample_design_width_properties.py:235`). It is unaffected because its fits have `cross_fit=False`, which is the scope finding 1 added. Without that condition it could move.

**Remediation.** Give that study its own row with this reason.

### R6. Nit. The script does not say which code it needs

"Run them from a cleverly-tmle checkout" is not enough for `default_level_shares.py`. On `946392b3` it reproduces the old labels. Name the changed branch. The Evidence list also omits this script.

### R7. Nit. Finding 3 asked the page to say that the draws now read `supported`

Section 3 lists the numbers and the direction, but not this.

## Remediation (plan rev 3)

All seven adopted. R1: S4 is in section 5, the ledger row, the page note, the script (it takes the cell) and the acceptance check. R2: shares are over reported draws. R3: `inference.md` gets a table by estimate, with known regimes apart. R4: a separate sentence for the one-block case; the shared texts stay. R5: `in-sample-design-width` named. R6: the script says which code it needs. R7: the page says the draws read `supported`.
