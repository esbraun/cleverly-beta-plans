# R-125 review of the JK1 columns declared as Fay

Library `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`. Independent source
review and inspection of the existing fixed-input replay. No new fit.

**Keep S3, confirmed for the diagnostic.** [X151-F2](../../library-audit-2026-12-06/findings/X151-F2.md)
concerned BRR and JK1 swaps. Both now refuse. The distinct defect here is
that the Fay refusal asserts a cause the data do not establish and omits
the first thing to check, the column set and its declared type and rho.

## What happened

The [source](../../../rows/X151/probes/p09_replicate_type_mismatch.py)
constructs j0 by zeroing PSU 0 and multiplying every other weight by
32/31. There is no adjustment. The [replay](../probes/R/replicate_variants.py#L39-L63)
supplies `cluster="psu"` already. [Line 19](../runs/R-fixed/f2.jsonl#L19)
records `invalid_declaration`, “The Fay replicate weights of column j0
were adjusted within the replicate” and “Pass id= with the PSU or variance
pseudo-PSU, and degf= from the agency's documentation.” Lines 28 and 35
show the same error at 16 PSUs. These calls refused and printed empty
warning lists. The replay's `matched True` checks the refusal signature,
not the diagnosis. `PointTreatment` calls this argument `cluster`
(`src/cleverly/study.py:586–588`), while `CausalData.from_frame` takes
`id` (`src/cleverly/data/causal_data.py:610`).

## What adding df changes by inspection

In `src/cleverly/data/replicates.py:498–554`, `np.any(low == high)`
detects ambiguous or unmatched weights. This test cannot distinguish
adjustment from a wrong declaration. Fay is outside `_DELETING_TYPES`
at line 77. At lines 901–937 the adjusted branch with a cluster and
`degf=16` leaves `indicator=None`. Neither `check_groups` nor
`check_type_pattern` runs. The group-to-stratum check remains, and
`psu // 2` satisfies it. Lines 815–819 then select scale 4/32 for Fay
at rho 0.5 versus 31/32 for JK1. For the **same curve and columns**,
both use unit replicate factors and full-sample centring, so the variance
ratio is 4/31 (`src/cleverly/inference/replicate.py:12–16`). Changing
strata can change cross-fitting folds. No retry, resulting label, SE,
interval or warning behavior was observed.

## Challenge to escalation

The broad promise in `docs/technical-reference/replicate-weights.md:230–238`
supports checking contradictions. But `docs/user-guide/data-design.md:650–668`
explicitly warns that a wrong type gives a wrong interval, requires the
agency design and df, and specifies the BRR and JK1 checks. The example's
16 df belongs to a paired BRR design. The JK1 control has 31 df.
`docs/technical-reference/scope-and-refusals.md:176` lists missing
metadata for adjusted Fay. `tests/unit/test_replicate_weights.py:728–736`
intentionally accepts a perturbed Fay file with both fields. Lines 843–847
test the opposite direction, Fay declared BRR. The fixed-weight T59 key
(`src/cleverly/_support_rows.py:4705–4726`) does not validate provenance.
An intentionally wrong declaration with borrowed df cannot establish a
failure on a correctly declared survey. A retry would not resolve that
objection, so no new worker run is warranted for severity.

Change the message at `src/cleverly/data/replicates.py:177–182` to state
the mismatch, ask users to verify the columns, type and rho, then request
only missing metadata for agency-confirmed adjusted Fay. Preserve valid
adjusted designs. Treat a recognizable delete-one pattern as reason to
flag a possible jackknife.
