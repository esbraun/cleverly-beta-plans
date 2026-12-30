# X398: independent change review

This reading ran without the installed library.

## Do not merge yet — correct the evidence records first

**0 blockers · 5 major · 2 minor**

The screen repair works for the three affected studies. The historical results can stand under the rerun policy. Several statements about what the probes established need correction before merge.

## 1. Learned-rule fold covariance — Major

`learned-rule-fold-covariance.md:3–14` · `recorded-before.md:233`

**“Stands” is defensible. “The intervals still shown keep every verdict” is unsubstantiated.**

The rerun rule permits retaining historical results when inference is withdrawn and no support claim survives on that route. The support registry explicitly exempts this study, and every learned-rule value remains experimental.

- `method-benchmarking.md:680–715`
- `CLAUDE.md:71–75`
- `src/cleverly/_support_families/_exempt.py:297–301`

The gate requires the **99% coverage lower bound** to reach .92 and the SE-ratio interval to satisfy its declared band. The runner raises on nonfinite interval endpoints. Its separate property-failure allowance is 1%.

- `learned_rule_fold_covariance_properties.py:208,253–266`
- `_learned_rule_fold_covariance_law.py:585–590`
- `method-benchmarking.md:131–143`

### Recomputed coverage

The following projections apply the reported withholding rates to the committed counts. For fold targeting I used the reported 33/36 previously covered. Elsewhere I assumed equal coverage among withheld and retained draws, since the underlying classifications are unavailable.

| Gated value | Withheld | Committed coverage | Projected shown | Withheld as misses | Projected 99% lower bound as misses |
|---|---:|---:|---:|---:|---:|
| Fold targeting | 36/600 = 6% | .93858 | .93997 | .88358 | .87939 |
| Levels 0 | 12/600 = 2% | .94363 | .94362 | .92475 | .91684 |
| Levels 1 | 12/600 = 2% | .94488 | .94490 | .92600 | .91814 |
| Strata overall | 9/600 = 1.5% | .93783 | .93782 | .92375 | .91730 |
| Strata 0 | 9/600 = 1.5% | .93308 | .93308 | .91908 | .91246 |
| Strata 1 | 9/600 = 1.5% | .93108 | .93105 | .91708 | .91039 |
| 500 rows | 19/2,300 = .826% | .94050 | .94051 | .93273 | .92892 |

Source: `learned_rule_fold_covariance/properties.csv:27–33,82–84`. Exact binomial bounds follow `evidence/inference.py:126–137`.

The three affected settings would fail the **lower-bound gate** under miss accounting. Some point coverages remain above .92.

The saved `stat.jsonl:16` records only seven changed draws among 310. `cond.py:5–16` requires additional files that were not committed. It also classifies every recorded error as withholding and computes mean SEs without recalculating SE-ratio confidence intervals.

**Correction:** retain the historical verdict, describe the conditional coverage as a projection, and disclose that the current runner cannot complete this study. Avoid asserting that every gate remains green. A future rerun needs a declared treatment of withheld intervals.

## 2. Few-cluster longitudinal designs — No finding

`few-cluster-longitudinal-designs.md:19–26` · `recorded-before.md:43` · `fcan.out:1–2`

The paired reading establishes movement:

- 126,688/409,526 estimates changed, or 30.94%.
- The maximum shift was 11.7517 SE.
- Coverage changed 361 times and withholding changed 104 times.

Ten draws per design/count/size combination have a 59.87% chance of missing a 5% event and an 81.71% chance of missing a 2% event. The many estimates produced by each draw are dependent.

Both records acknowledge that close floor decisions remain unresolved. That qualification is appropriate. The separate work covering the 281 and 177 entries is described in `progress.md:21–27`.

The at-floor figures of 180,528 estimates, 17 coverage changes and five fewer covered appear in the progress record, but the saved `fcan.out` lacks that particular aggregation.

## 3. Interior predictions cannot move — Major

`reach.py:6–9,25–47` · `progress.md:35–37`

The 1,280 unchanged pairs support an empirical observation. They do not establish a universal invariant.

| Route | Finding |
|---|---|
| Ordinary targeting | Interior predictions avoid the numerical clip. Automatic targeting also changes the treatment of separation. `utils/bounds.py:170–183,305–327`, `fluctuation/iterative.py:1572–1597` |
| C-TMLE | Candidate fits and applications use the resolved floor. The stacked derivative additionally reads clipping indicators. `estimators/ctmle.py:4975–5023,5322`, `estimators/_oat_stack.py:353–360` |
| Separation | The fixed every-step floor bypasses the finite-root check. Automatic targeting performs it. `fluctuation/iterative.py:1587–1597`, `estimators/tmle.py:12109–12130` |
| Blips | The prefix retains its fixed .9995 margin under automatic targeting. **No finding** for that prefix. `longitudinal/_prefix.py:85,613–627` |
| Mediation | Automatic targeting adds root checks independently of clipping. `estimators/_mediation_targeting.py:601,1228–1237` |

I exercised the extracted separation functions with outcomes `(0,1)`, a signed design column `(-1,1)`, and starting and current predictions both `.5`. The fixed mode returned `None`. Automatic mode identified both separated rows.

The instrumentation also misses direct clipping in `longitudinal/joint.py:758–763` and `dose_response.py:651–653`.

**Correction:** qualify the unchanged-pair result as observed evidence. Predictions remaining interior alone cannot exclude a status change or establish that every relevant operation was observed.

## 4. Unsettled evidence — Major

`progress.md:77–86` · `widesel.py:8–14` · `wbase.py:8–10`

The limitations list is incomplete. The progress record identifies the unregistered studies, missing R comparison, slow studies, structural-nested-mean refusals and refuter defect. It omits the explicit 40-key cap on `learned-rule-arms` and understates the limits affecting other studies.

The library records also omit material qualifications:

- `refuter-calibration-longitudinal.md:11–15` and `recorded-before.md:166` omit the serialization workaround used to complete the probe (`reach.py:85`, `progress.md:77–79`).
- `mtp-policy-variance.md:3–8` and `recorded-before.md:236` report 175 ordinary draws without explaining that the measured cells had only 25 each (`stat.jsonl:21`).

For independent draws, the probability of observing no affected draw is \((1-p)^n\).

| Draws | Miss a 1% effect | Miss a 2% effect | Miss a 5% effect | 95% upper rate after zero hits |
|---:|---:|---:|---:|---:|
| 25 | 77.78% | 60.35% | 27.74% | 11.29% |
| 50 | 60.50% | 36.42% | 7.69% | 5.82% |
| 300 | 4.90% | 0.23% | .000021% | .99% |

The actual selection was systematic and partly targeted. These probabilities illustrate sensitivity. They are not formal guarantees for this screen.

**Correction:** add a shared X337 limitations paragraph to the ledger, following the existing precedent at `recorded-before.md:29–33`, and disclose the refuter workaround on its page.

## 5. Screen repair — No finding on behavior, minor test weakness

`screen.py:257–305,734–753` · `test_x337_outcome_floor_screen.py:289–296`

I ran the extracted capture and missed-cell functions against the actual committed CSVs, using both missing and raising generators.

| Study | Before repair | After repair | Expected unique cells |
|---|---:|---:|---:|
| Longitudinal designs | 0 | 222,976 | 222,976 |
| Longitudinal MSM | 0 | 64,770 | 64,770 |
| Point estimands | 0 | 112,329 | 112,329 |

Both failure modes returned the complete expected sets. The new test failed against the previous implementation and passed against the repair in the isolated harness.

**Minor:** the assertion accepts any nonempty subset of property cells. Compare the full expected set and include a generator that raises. That would protect the completeness requirement against future regressions.

## 6. Records and numbers

### Major — Wrong selector failure criterion

`selector-based-multi-arm-c-tmle.md:4–8,75,84` · `recorded-before.md:237`

`selector_necessity/greedy` fails **bias equivalence**. Its bias interval is .0279–.0443 against a .0158 margin. Its RMSE ratio is .4415 against .80. The coverage failure belongs to `interval_calibration/correctly_specified`.

The implementation confirms this in `multi_arm_ctmle_selector_properties.py:190–216`.

`stat.jsonl:5` supports 46 changes, 4.01549 SE maximum, .02556 SE mean shift and four coverage changes. The mean SE change is 1.00237%, which rounds to 1.0%, not the stated 1.1%.

Correct both the criterion and the percentage. The reporting study may still stand.

### Major — MSM overstates the counts examined

`few-cluster-longitudinal-msm.md:12–17` · `reruns-pending.md:30`

Both records say the continuous designs were fitted at **every count**. `msmpair.out:9` lists exactly five counts — 6, 8, 12, 20 and 39.

The committed continuous-design CSV contains 19 distinct counts. The study declares 4 through 20, 30 and 39 for cross-fitted designs, and 6 through 20, 30 and 39 for in-sample designs (`few_cluster_longitudinal_designs.py:59–61`, `few_cluster_longitudinal_msm.py:76`).

The numerical movement is otherwise supported by `msmpair.out:6–9`, including 13,335/29,928 overall and 719/13,700 at or above floors.

Replace “every count” with the five examined counts.

### Remaining records — No finding on reconciliation

I compared all changed ledger entries and page notes. The 20 standard entries reproduce the generated text from the corresponding statistics, including the conservative numerical rounding.

| `stat.jsonl` lines | `recorded-before.md` lines |
|---|---|
| 1–4 | 110, 111, 231, 80 |
| 6–12 | 115, 239, 190, 230, 119, 120, 232 |
| 14–15 | 128, 170 |
| 18–24 | 64, 235, 141, 236, 238, 166, 161 |

The six special records were inspected separately. The learned-rule caveat above also limits verification of `learned-rule-optimal-regret.md:3–8` and `recorded-before.md:234`. The 24 paired draws and five movements for `two-phase-tmle-small.md:11–14` agree with `stat.jsonl:25`.

**No demonstrated missing or extraneous study.** There are 25 moved studies in `stat.jsonl`, one already recorded at `recorded-before.md:44`, plus the two longitudinal studies. This reconciles to 26 changed pages, 25 standing records and one pending record. All 26 manifest digests match.

The evidence cannot establish that no additional study moved outside the sampled draws.

## 7. Page writing — Minor

The notes generally identify the outcome floor and explain its effect without requiring knowledge of X337. The standard template is unnecessarily dense.

For example, `incremental-mediation-effects.md:3–8` compresses the selection, movement, numerical magnitude, coverage and decision into one long sentence. Give the sample and numerical result separate sentences. State explicitly that the coverage finding applies to the sampled draws.

## What I could not check

- The full pytest run or original study runners. Pytest, PyArrow and Narwhals were unavailable. Nothing was installed.
- The raw paired files behind the conditional learned-rule coverage, the 1,280 interior pairs, the selector verdict projection, and the designs at-floor breakdown. The supplied evidence repository contains scripts and selected summaries.
- The independent completion of X353 and X385. Their work lies outside the supplied evidence checkout.

## Commands and tools

One persistent Bash session was used throughout. The complete command transcript, including every Python heredoc, was saved as `commands.txt` alongside the two checkouts.

The full command and tool inventory was:

- `bash --noprofile --norc -i`, `unset HISTFILE`, `stty -echo`, `export`, `mkdir -p`, `cd`, `pwd`, `ls`, `find`
- Both supplied `git clone`, `git sparse-checkout set` and `git checkout` commands, with the specified commit hashes
- `git sparse-checkout add` for the three property CSVs and 26 manifests
- `git rev-parse`, `git merge-base`, `git log`, `git ls-tree`, `git show`, `git diff`, `git diff --stat`, `git diff --shortstat`, `git diff --name-only`, `git diff --check`, `git status --short`
- `cat`, `nl`, `grep`, `sed`, `head`, `tail`, `cut`, `sort`, `wc`, `printf`, `history`
- `python`, `python -m pytest --version`, and Python standard-library modules `ast`, `contextlib`, `csv`, `dataclasses`, `hashlib`, `json`, `math`, `pathlib`, `re`, `subprocess`, `types`, together with installed NumPy, pandas and SciPy
- Shell execution and session-input tools only

Both requested commits were present. The working tree remained clean, and `git diff --check` passed. No push, installation, application, connector or additional web source was used.