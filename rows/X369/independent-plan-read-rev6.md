# X369: independent reading of plan revision 6

This reading ran without the installed library.

## Do not build rev 6 as written

**1 blocker · 2 major · 1 minor**

The evidence supports removing the blanket convergence veto. The replacement safeguard on which rev 6 relies has been dropped at the specified revision.

## 1. Does the evidence carry the removal?

**No finding on the declared decision.** Commit `318ce5bef` declared the designs, thresholds and decision before the archived draws. The earliest sample file is dated 18:29 UTC, after the declaration at 18:22 UTC. Commit `f1f6fe6d1` changed only the declaration's closing status. All 38 parts, 14,400 records and declared seed ranges check out.

I independently recovered the following results.

| Judged design | Covered | Coverage | RMS SE / RMS error |
|---|---:|---:|---:|
| cap-apart | 305/316 | .965 | 1.124 |
| bound | 234/245 | .955 | 1.942 |
| bound-rare | 190/192 | .990 | 1.600 |

All pass both declared .90 thresholds. The decision to remove 3.5 and T7 follows. `X369/probes/open-refits-declared.md:13–29`, `X369/probes/read_open_refits.py:13–22`, `X369/probes/results.md:40–52`.

**Major — the evidence is narrower than the handoff implies.** There is genuine subgroup undercoverage.

| Silent fitted intervals | One open | Two or three | Four or more |
|---|---:|---:|---:|
| cap-apart | 91/95 | 86/87 | 128/134 |
| bound | 167/167 | **63/71** | **4/7** |
| bound-rare | 125/125 | 57/59 | 8/8 |

For `bound`, two or more open refits give **67/78 = .859**. This exceeds the declared minimum group size and falls below its coverage threshold. The subgroup analysis was exploratory and is correctly identified as such. The large aggregate RMS ratio does not rule out short intervals.

- **By policy.** Reconstructing the fold choices from the seeds gives arm 1 in both folds for all 437 judged bound cases and 304/316 cap-apart cases. Only 12 cap-apart cases switched arms, all covered. There is little evidence about genuinely different fold policies. `X369/probes/open_refits.py:23–36`, `learners/crossfit.py:1399–1404`, `longitudinal/regimen.py:1748–1757`.
- **By design.** The three ties were expressly excluded. `rare` produced no silent shown interval. In the excluded `cap` tie, three or more open refits give 48/55 coverage and an RMS ratio of .814, below the sample threshold for judgment. The fixed-arm results of .581 and .885 are real, but their silent samples overlap the fitted silent samples in only 24 and 38 cases respectively. `X369/probes/output-open-refits.txt:10–14,24–28,38,50,70`.
- **By cap.** Only `.1 × 5` was judged. No fitted-policy judgment covers `.002 × 1`, `.1 × 10`, other stopping rules, a different node bound, multiple visits, contrasts, or mixed fits. `X369/probes/open-refits-declared.md:9–22`, `X393/probes/small2.py:7–10`, `X369/evidence-review/bound.py:18–24`.

These limitations do not justify restoring the blanket veto. They do matter when deciding whether the bound-specific protection can be omitted.

## 2. Does rev 5 survive?

**No finding in the operative plan.** The summary, route, implementation, tests, study decision and documentation are consistent with removal. The empty 3.5 is intentional. T5 still tests an actual failed refit. `held.patch` followed by `note.patch` passes `git apply --check` without the convergence patch. `X369/plan.md:20–25,133–134,220–221,240–244,252,260`.

**Major — stale build instructions restore the veto.** `X369/progress.md:5,10` still identifies rev 5 as current and directs the builder to apply `converge.patch`. That sequence also applies cleanly and reinstates the deleted condition at `X369/probes/converge.patch:7–8`. Update the handoff. The historical probe record at `X369/probes/results.md:35,39` can remain historical.

## 3. Is the cost stated correctly?

**No finding on the arithmetic.** The archived bound output matches all 437 corresponding original records.

| Design | Unbounded interval shown | Bounded coverage there | Unbounded interval absent | Bounded coverage there |
|---|---:|---:|---:|---:|
| bound | 105 | 104/105 | 140 | 130/140 |
| bound-rare | 63 | 63/63 | 129 | 127/129 |

Thus 437 would be withheld, 269 already lack an unbounded alternative, and 168 have one. The latter bounded groups pass the declared criteria. Their unbounded alternatives cover 168/168. `X369/probes/results.md:52`, `X369/probes/output-open-refits-bound.txt:2–440`.

**Blocker — the two plans do not agree.** `X369/plan.md:38,134,276` attributes the withholding to X393. At this revision, `X393/plan.md:3` explicitly drops the plan. Its former rule at lines 9–11 and 123–129 is different, and its cost at line 108 concerns `submodel_alpha`. Neither 437 nor 168 appears there. `X393/row.md:17` and `X393/independent-plan-review-check.md:39–41` confirm closure with documentation.

The 437 are therefore a **projected** cost of a proposed rule. Reconcile the revisions and establish ownership of the rule and second-fold regression test before building. If documentation alone is intended, revise X369 to acknowledge the surviving subgroup risk.

## 4. Anything else?

**Minor — wrong function name in the evidence.** `X369/probes/results.md:54` calls it `_fluctuate_by_fold`. The pinned function is `_fold_fluctuations` at `longitudinal/sequential.py:6818`. The underlying diagnosis is correct. The fold record omits `failure`, and the combined solve inherits the first solve's value while combining convergence across folds. See lines 6883–6898 and 6910–6923.

**No finding** on the need for the second-fold test. The zero-iteration proxy is consistent with the bounded failure branch at `longitudinal/sequential.py:5000–5043`.

## What I could not check

The installed environment lacks `narwhals`, so I could not rerun the library fits or independently reproduce the reported 179 first-fold detection misses. I verified the saved draws, calculations, fold choices, patch applicability and source paths. Git history and archive timestamps support declaration order but cannot establish what was privately inspected before committing.

## Commands and tools used

One Bash session through `functions.exec`, `exec_command` and `write_stdin`. No installation, push, browser, app or connector. Both working trees finished clean.

Complete command inventory, with repeated reads grouped and local paths omitted:

- `bash --noprofile --norc`, `mkdir -p`, `cd`, `export GIT_PAGER=cat`
- `git clone -q --filter=blob:none --no-checkout` for both specified repositories, `git sparse-checkout set --no-cone` with the supplied patterns, `git checkout -q` for both supplied hashes
- `git rev-parse HEAD`, `git diff b35df128^1 b35df128 -- rows/X369/plan.md`, `git log --format='%h %cI' --name-only -5 HEAD -- '*open*'`, `git diff 318ce5bef HEAD -- open-refits-declared.md open_refits.py`, `git log -3 --format='%h %cI' HEAD -- rows/X393/plan.md`
- `git apply --check held.patch note.patch`, `git apply --check held.patch converge.patch note.patch`, `git grep -l -e FittedPolicy -e fold_average -- tests/studies`, `git status --short`
- `ls`, `nl -ba`, `cat`, `head`, `tail`, `grep`, `sed -n`, `cut`, `sort`, `read`, `echo`, shell loops, assignments, pipelines and redirects
- `tar tf open-refits/samples.tar.xz`, `tar tvf open-refits/samples.tar.xz`
- `python -V`, `python -c` for dependency imports and versions, the attempted `LTMLE` import, and three inline archive audits using `tarfile`, `collections`, `datetime`, NumPy and SciPy to check seeds, counts, timestamps, Student-t coverage, RMS ratios, fold choices, subgroup results, paired standard errors and bound-output agreement.