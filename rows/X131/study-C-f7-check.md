# X131 Part C: rerun design check after X171-F7 (2026-12-15)

Reviewer: Opus, medium effort. Subject: the rerun of `longitudinal-calibration` on
`claude/x131c-on21` (worktree `/tmp/claude-0/x131c/wt`, HEAD 72f04680) after main's merge of
X171 (#1144, 8d4d538640). The declared run at b07f56f7 (merge f31e6f09) passed all 62 gated
readings. No files in cleverly-tmle were changed. The replay probes below ran single keys
through `key_record` at HEAD in the lock's runtime: python 3.13.14, numpy 2.5.4, scipy 1.18.1,
pandas 3.1.1 and scikit-learn 1.9.1, the same as the manifest's `generated_with`. Each probe was
compared field by field with `property-replicates.parquet`, ignoring `seconds`.

**Verdict: go for a full declared rerun of all 50,000 keys at a new pin.** Apply the two minors
below first, in the pin commit. No pilot is needed. No finding is a blocker or a major.

## Replay evidence at HEAD

| cell (fit) | keys | result |
| --- | --- | --- |
| LF7 (iterated-mean LTMLE) | 0, 1 | exact |
| LC (LD oracle, clustered) | 0 | exact |
| CO2 (`ct_true`: `_Fit` with `TrueIntensity`, the shipped clock pass) | 0 | exact |
| LF6 (`SurvivalCTMLE`) | 0-3 | survival readings exact. `censoring_global` moves at 1e-15 on 4/4 keys and `censoring_step` on 2/4 keys (for example 0.5524642249480942 to ...0922) |
| CF2 / CF3 / CF4 (wrong Cox fits) | 0-9 each | every p-value moves. `cap`, `*_paths` and `*_fired` are exact |
| LF1, LF5-LF7, CO1 | (caller's check) | exact |
| `ct_standin_matches`, CF1 / CF3 / CF4, n = 2000, one P0-stream draw each | | True, True, True |

## Q1. Full rerun or a continuous-time subset?

Do a full rerun. The tooling cannot run a subset, and the repository's targeted-rerun route fails
on this change.

- The driver and the run form have no cell filter. `payloads()` enumerates every drawing cell
  (`tests/studies/longitudinal_calibration_properties.py:53-64`). `generate_property_rows`
  raises unless the rows cover every declared cell (`:169-172`). `regenerate.py` accepts only
  `--output/--jobs/--fresh/--shard/--merge`. `ShardedRun.merge_refusals` refuses shards from
  different commits, and shards whose commit differs from the merge's
  (`tests/canonical/sharded_run.py:271-276`). A CT-only run would need new splicing code and a
  manifest that names two commits.
- `docs/development/testing-strategy.md` ("Targeted reruns", about lines 190-226) allows a reuse
  only when four conditions hold:
  - every inherited fit is shown to have kept its result-determining code ("unchanged path");
  - the manifest distinguishes inherited evidence from replaced evidence;
  - an independent verification checks the selection;
  - a replay witness is not taken as proof that every inherited fit is unchanged.

  The doc also says that "estimator changes that affect every fit usually require" a complete
  rerun. Here the inherited side would be about 41,500 keys. Between b07f56f7 and HEAD the
  diff touches 219 files under `src/`, among them `longitudinal/estimator.py`, `hazard.py`,
  `collaborative.py`, `estimators/ctmle.py`, `survival/diagnostics.py` and `cox.py`.
- The replay already shows that the inherited side is not bit-identical. LF6's censoring readings
  move at about 1e-15 (X169-F2, eaae9225e8, fits the `SurvivalCTMLE` censoring in row blocks). This
  does not matter statistically because those readings are descriptive. It does break the
  exact "unchanged path" condition that a spliced record would claim.
- The affected keys would be CF1-CF5c (8,000), L1CT (500), and M2, M3C and M4-CF2..CF4 through
  their source keys. The keys are independent, so a splice would be statistically valid. The
  problem is provenance alone, and cost is not a reason to accept it. A full rerun at one pin
  gives one commit and one runtime in the manifest, and the LTMLE, oracle and CO2 keys reproduce
  their records as a free witness.

## Q2. Can F7 break a gate? Is a pilot needed?

Neither is plausible, and no pilot is needed.

- **What changed.** F7 changes the window from `[A(s_k), W1, W2, L(s_k), A(s_{k-1}), k, s_k]`
  to the same seven columns with `A(s_{-1})` set to 0.5, plus `1{k=0}` appended as column 7
  (`_longitudinal_nuisance.py:275-308`, `design` :234-251).
- **Why the truth is unaffected.** Law CT's death and censoring intensities do not read
  `A(s_{k-1})` or `k`. The visit intensity reads `k` only through `k < VISITS`
  (`_longitudinal_calibration_laws.py:555-570`). The correct fits of CF1 therefore contained
  the truth before F7 and still do: F7 reparameterizes columns whose true coefficients are zero.
  The wrong fits still omit L, and the per-step reading reads L from the history
  (`_visit_history`, built from the data, not from the window).
- **Margins** (`gates.csv`; the gate is a Wilson bound of 0.75 at R = 1000). P(pass) is 0.967
  at a true rate of 0.80 and 0.9998 at 0.82, from `power_pass_probability`.

  | cell | committed rate | Wilson low | P0 rate |
  | --- | --- | --- | --- |
  | CF2 | 0.899 | 0.879 | 0.895 |
  | CF3 | 0.858 | 0.835 | 0.88 |
  | CF4 | 0.900 | 0.880 | 0.905 |
  | CF5d | 0.947 | 0.931 | 0.925 |
  | CF5c | 0.969 | 0.956 | 0.98 |

  The closest cell, CF3, would need to lose about 6 points of true power to be at any risk.
  The CF1 size readings are 0.0013 to 0.016, with Wilson upper limits of 0.021 or less against
  0.075. The M4 controls are 0.014 to 0.046, with upper limits of 0.061 or less against 0.20.
- **Paired probe, keys 0-9 of each power cell (old to new).** No systematic shift. The 210 other
  readings of these keys rejected 1 time before and 1 time after.

  | cell | gated reading | rejections, old to new | mean log10 p, old to new |
  | --- | --- | --- | --- |
  | CF2 | `survival_step` | 9/10 to 9/10 | -3.14 to -2.99 |
  | CF3 | `censoring_step` | 6/10 to 7/10 | -2.02 to -2.12 |
  | CF4 | `visit_step` | 8/10 to 8/10 | -3.13 to -2.94 |

- **What a pilot could do.** Nothing it learned could be acted on. The effect sizes, counts and
  gates are declared, and the docstring says "No threshold, count, law, effect size, learner or
  seed moves after a verdict is seen". If a power cell came out red, its declared red-cell
  reading would apply: the claim narrows to the families that passed, and nothing is blocked.

## Q3. Do the cap, the clock pass or M4 depend on the window layout?

None of them depends on it in a way that F7 changes.

- **Visit cap.** `nuisance.visit_cap` (:404-450) reads `visit_index`, `visit_time`, `unit`,
  `followed` and the folds only. Every `cap` replayed exactly.
- **Clock pass.** `_Fit._clock_rows` (`longitudinal.py:2250-2265`) predicts at
  `nuisance.design(data, coded, seg.visit)`, the same function that builds the fit-time rows
  (`DesignRows._rows`, :254-274). Fit and prediction therefore see the same layout. CO2 key 0
  replays exactly through this path with the true intensities. `*_paths` and `*_fired` replay
  exactly on every CF key. `ct_standin_matches` holds on CF1, CF3 and CF4.
- **M4 and the per-step regressor.** Both select history columns by name, not by window
  position:
  - `baseline_history` keeps `BASELINE_HISTORY` names (`longitudinal_calibration.py:806-818`)
    from `_visit_history`, which builds its names from the container
    (`_path_calibration.py:394-434`);
  - M2 reads `clock.history[:, 0]`, the history's `step` column;
  - `permute_x` permutes the history.

  None of these reads the window.
- **Study learners.** `CoxWithout` (`np.delete` of column `L_COLUMN = 3`) and `TrueIntensity`
  (columns 0, 1, 2, 3 and 5) do read the window by position. F7 appended its column at the end,
  so positions 0-6 did not move:
  - `test_the_continuous_time_wrong_fit_drops_l_from_the_window` still checks column 3 against L;
  - CO2 replays exactly;
  - the CF wrong fits still lose power where expected (CF2 p about 1e-4).
- **The F8 rows route keeps the overrides.** `select_hazard` sends any subclass that overrides
  `fit` to its own `fit` on the gathered copy (`cox.py:1227-1234`). The likelihood path checks
  `_standardized_eta` the same way. `CoxWithout` and `TrueIntensity` therefore still drop or
  ignore columns as intended. Before this reading of the code, this was the one way F8 could
  silently have made the wrong fits correct.

## Q4. Other merged changes

- **LTMLE cells** (LF1-LF5, L1LD, primary). LF1, LF5 and LF7 reproduce. L1LD and the primary
  phase use the same `fit_ltmle` path as LF1, so they are expected to reproduce. The X171
  minors (F1 error classes, F2 rename, F3 provenance, F4 wording) are result-neutral for these
  laws.
- **LF6 (`SurvivalCTMLE`).** The survival readings (gated) reproduce. The censoring readings
  (descriptive) move at 1e-15, from X169-F2's row-block censoring fit. A move that size changes
  a rejection only if a p-value lies within about 1e-14 of 0.05, so in practice it cannot
  change a verdict.
- **LF7 (iterated mean) and LC (oracle).** Both reproduce, LF7 on 2 keys and LC on 1.
- **Cheap check before pinning, optional.** Run one key each of L1LD (about 25 s) and of the
  primary phase (`primary_rows` at `replicate_seed`) through the same comparison. The full
  rerun reproduces these keys anyway.

## Findings

| rank | finding | action |
| --- | --- | --- |
| minor 1 | The driver builds its logistic learner with `LogisticRegression(penalty=None, max_iter=2000)` (`longitudinal_calibration.py:559`). #1124 (9ed86d92) lifted the `<1.10` bound, and scikit-learn 1.10 removes `penalty`. That port changed every study module on main to `C=np.inf` and declared the edit result-neutral (`provenance-revisions.md:1670-1677`). This module was not on main, so it missed the port. The lock still pins 1.9.1, so the run is not affected today, but the pinned module would break on 1.10. | Change it to `C=np.inf` (or the `_sklearn_logistic` helper) in the pin commit. On 1.9.1, confirm that one LF1 key and one LF6 key still reproduce exactly before pinning. |
| minor 2 | Several docstrings still describe the seven-column window: `CoxWithout` and `TrueIntensity` (`_longitudinal_calibration_laws.py:501, 532`), and the driver docstring's "the CT window without L". `TrueIntensity` reads column 5 as `k` and `CoxWithout` drops column 3 by position, with no check of the width. A future window change that inserts a column would silently mis-specify CO2 and the CF wrong fits. | In the pin commit, write the window as `[A(s_k), W1, W2, L(s_k), A(s_{k-1}), k, s_k, 1{k=0}]`. Add a width assertion (8 for law CT) in both `_drop` and `rate`, or a design-test check that the window has 8 columns and that column 5 equals `visit_index`. This is result-neutral: CO2 and CF replay unchanged. |
| nit 1 | The rerun brief must restate the runtime pin. The manifest's versions equal the current lock (numpy 2.5.4, pandas 3.1.1, scikit-learn 1.9.1). The Part A lesson still applies: every shard installs from the lock and posts its versions. | Update `brief-c-declared.md` to the new commit. |
| nit 2 | Record in the pull request which cells moved and why: the CF cells and L1CT through F7, with M2, M3C and M4-CF* through their source keys; LF6's descriptive censoring readings at 1e-15 through X169-F2. Also record which cells reproduce byte-for-byte: LF1-LF5, LF7, LO1, LC, CO1, CO2, L1LD and the primary, if confirmed. | Write it in the PR body and on the evidence page. |

## Go or no-go

**Go:** a complete declared rerun of all 50,000 keys at a new pin on `claude/x131c-on21`. Put
minors 1 and 2 into the pin commit and check that the LF1 and LF6 single keys still reproduce on
1.9.1. Run in the lock's runtime, three shards, under the existing brief. No pilot is required.
Publish whatever verdicts come out under the declared red-cell readings.
