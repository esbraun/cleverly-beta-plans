**Verdict: amend then implement.**

# X342 plan review, rev 2

Read: plan rev 2 at plans `0b0a1f46` (the plan's own commit is `4b44b67a`; the two copies are identical), against rev 1 at `2957f1a3`.
The local clone lacked `d930b9dc`, so the diff was taken from rev 1's own commit. Code at cleverly-tmle `36006ebb`.
Counts: 0 blockers, 0 majors, 3 minors, 2 nits. All five are text edits or declarations. None changes a cell, a size or a decision.

## First-review findings

| finding | resolved |
| --- | --- |
| 1, edge of `T12` | yes. The new argument is true, and `j110` gates the far part |
| 2, S1 and the `t` reference | yes, with new finding 1 on its stated reason |
| 3, replacement limits of `T12` | mostly. New finding 2: the note names one of the changes since the run |
| 4, 80-cluster fallback | yes. `j80` is gated on five targets, and every red pattern has a declared result |
| 5, what S2 fitted | partly. New finding 3: two more limits become false |
| 6, `C11.binary` control | yes |
| 7, bias clause and sizing input | yes, apart from nit 4 |
| 8, S1 red branch and the default band | yes |
| 9, edit list | yes |

## New findings

**1. Minor. S1's gate still does not separate `t` from the normal reference, and the plan implies that it does.** Section 5 drops the
five-member fit because "the normal reference passes the same gate". The 13-member fit has the same property: at the pilot's 0.940,
the normal reference passes the 0.92 to 0.98 gate at 5,600 draws with probability 0.958 (`cp(5600, .940, 2000)` from `pp.py`).
What shows the difference is the paired gain, 0.009 in the pilot. On 1,000 of its draws I read 0.006 (SD 0.077, never negative), so its
standard error at 5,600 is about 0.001. The label is sound, because the gated cell measures the coverage of the `t` band itself.
Fix: say that the gate supports the coverage of the `t` band and that the paired gain shows what the reference adds. State that the
gain is reported and gates nothing, as in `band-t-reference`, and what the page says if its interval reaches 0.

**2. Minor. The X313 note is incomplete.** Section 3 item 5 would print "recorded before X313, which narrows the interval by up to 5%".
The ledger entry (`recorded-before.md`, line 110) also lists X151's F5 and F18, with SE factors of 0.959 to 1.023, beside X313's 0.951
to 1. The plan's own SE ratios fall by more than 5% on two laws: 0.984 / 1.047 = 0.940 and 0.982 / 1.056 = 0.930, with a Monte Carlo
error of about 0.013. So a reader would take 5% as the whole change. Fix: write "recorded before X151-F5, X151-F18 and X313; probes of
those changes move the standard error by factors of 0.959 to 1.023 and 0.951 to 1". Use the same words on the page.

**3. Minor. Two more `T12` limits become false or incomplete once S2 is its evidence.** Item 6 rewrites only the covariate limit, and
item 4 the last one. The row also says "Cluster sizes at most 18" and "Cluster-randomized assignment measured only at treatment
probability 1/2 with sizes 2 to 18" (`_support_rows.py:834` and `:838`). S2 fits clusters of 20 and 200 rows, and `j110` treats 41 of
110 clusters. Fix: add both to item 6. Limit the old statements to `clustered-in-sample-tmle`, and state S2's sizes and shares beside
them.

**4. Nit. The committed pilot has no bias for `j80` and `j110`.** The design test must size the bias clause from it, and `whole.py`
does not print it. I ran `whole.py` at 4,000 draws with the bias added. All ten coverages and SE ratios repeat the file exactly, and the
bias is at most 0.006 SD. Fix: print it, commit it, and drop "in the `by_row` cells" from the bias sentence.

**5. Nit. The control's draws are not fully declared.** `j68_wide` is "the clusters of `j68`", whose draws repeat until they qualify.
`ctl.py` made 0.782 with no redraw. Also, no committed file holds the statement that a fitted propensity weakens the effect. Fix:
declare whether the control redraws (no redraw matches the pilot), and commit that reading or remove the statement.

## Checks with no finding

| check | evidence |
| --- | --- |
| edge argument | `_arm_count` gives exactly the number of treated clusters when clusters are treated whole. 20 of 20 fits read `T12` and `supported` at 40 of 80, 41 of 110, 40 of 149 and 40 of 150. 20 of 20 read `experimental` at 39 of 79 and 39 of 149 |
| 150 clusters need no pair | `_candidates` reads the width against the total cluster count, not the smaller arm: 3 / 150 = 0.02 |
| fallback counts of the red reading | the pair counts the same total clusters, so 50, 68, 80 and 110 mean what section 5 says |
| S2 size | `.venv/bin/python rows/X342/pilot/pp.py`: misses sum to 0.0623 at 28,000 and 0.1115 at 20,000 over 25 readings. The primary's coverage floor is 0.90, so it adds almost nothing |
| S2 gates and bias clause | same as `interval_calibration` of `in_sample_design_width_properties.py` |
| S2 pilot numbers | ratios 0.970 to 1.014, coverage 0.941 to 0.957, qualifying shares 89%, 77% and 31%, control 0.782 and 0.884, ten covariates 0.913: all match the files |
| S1 fit | 3 of 3 draws have 13 members and read `G08.in_sample`, `supported`. 0.949, 0.940, 0.652 and df 63 match the file. Pass probability 0.9994 |
| S1 red reading | consistent with finding 8 of the first review |
| recorded `T12` minima | `properties.csv`: coverage 0.9526, 0.9585 and 0.9559; SE ratio 1.047, 1.056 and 1.020 |
| costs | the pilot timings give about 0.9 CPU-hours for S1 and just under 3 for S2 |
| stale text from rev 1 | none left: no three-cell, 20,000-replicate or five-member S1 statement remains, except where the plan compares |

Commands ran from the cleverly-tmle root with `OMP_NUM_THREADS=1`. The edge and S1 checks reuse `fit` from `t12.py`, `draw_whole` from
`whole.py` and `one` from `g08_13.py`. The scratch files are deleted.

## Remediation, rev 3

| finding | answer | section changed |
| --- | --- | --- |
| 1 | adopted | 5 S1 |
| 2 | adopted | 3 item 5 |
| 3 | adopted | 3 item 6 |
| 4 | adopted: the bias is in the plan, and the declaration's own pilot records it for every cell | 5 S2 |
| 5 | adopted: no redraw, and the claim about a fitted propensity is gone | 5 S2 |

These are text edits. No cell, size, gate or decision changed, so the review loop ends here.
