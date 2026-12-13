# X151 F1+F5 regen: rerun batch 11 (S3R's three harness stops)

## Why

Runner S3R (RUN `7b31d2e0b3`, rerun-9) stopped three rows on harness checks that predate X151.
Each check met a draw that X151 F1 or F5 now labels, and none wrote a record:

| row | stop | cause | fix (cleverly-tmle) |
| --- | --- | --- | --- |
| `refuter_sampled` | `I1-F fitted 2 configurations` | F5 labels 2 of 1,000 I1-F trials `sparse_arm_plugin` | `76288f0616` |
| `few_cluster_fold_variance` | `reference_df None` | F1 withholds a draw with fewer than three effective clusters (`equal10__v2_j4` replicate 4760) | `2bb34771ae` |
| `fold_evaluated_strata` | `CapabilityError` on `std_error` | a constant stratum arm withholds inference (`binary_sparse` diagnostic replicate 437) | `81dc61a847` |

Witness tests and a provenance-revisions entry are on the same commits. S3R's other rows run on
at `7b31d2e0b3` and are not affected.

Model: Sonnet 5.5 medium, one cloud runner. Report to the X151 row thread
`cmsg_01SGEzGjUnRawkmyRzYxJfL9KVJxEJRMa3Uicmqt1v8LnR` once, at finish or failure.

## Runner

| runner | rows (in order) | RUN | BR |
| --- | --- | --- | --- |
| S3R2 | `fold_evaluated_strata`, `few_cluster_fold_variance`, `refuter_sampled` | new | `claude/x151-regen-$SLUG-r11` |

```bash
# carries every earlier harness fix (rerun-9's RUN) plus the three above
RUN=81dc61a8473e71cb531767ecc2b7c1f3b2c3d3fb
```

Use each row's declared command and slug exactly as `runner-brief.md` and `slugs.tsv` give them
for runner S3.

## How

Follow `runner-brief.md` exactly (set-up, launch, foreground polling, hourly checkpoint pushes,
restart and resume, finish), with `RUN` and `BR` from the table; every other line of the env file
is as there. These are full refits: the resume key includes `HEAD`, so start from an empty `$O`
on the new `-r11` branches.

Keep the session active with foreground sleep-and-check polling for the whole run, never ending
the turn mid-run, and resume from checkpoints after any restart. Push checkpoints and partial
results to `$BR` hourly and at the end.

In the report, give each row's exit code, branch and tmle commit. A red verdict or non-zero exit
is pushed as produced and reported with its traceback, never rerun. Runners do not change code,
thresholds, seeds, tests or artifacts. Scratch under `/tmp/claude-0` is deleted at the end of the
job.
