# X182-F5 prospective pilot adjudication

**Accept the revised operational pilot. Request authorization for the
zero-fit smoke only.** The [original eligibility gate](R-bounds-pilot-results.md)
remains failed. All five p13 cells issued intervals in every excluded draw.
Every interval was experimental. This supports studying issuance and pooled
performance. It leaves calibration of supported intervals unresolved.
History, main and confirmation remain on hold.

## Packet and checks

- Library `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`, pilot plans
  `f6d0fe474f72f583ca272ad484a44ab2836e27de`, results commit
  `646dddda0dec02c19bd17a0ac8746af62a2b1919`.
  [Transcript](runs/R-bounds/next-pilot.jsonl) Git blob
  `2eba51ec13bce0eceb9590f3e44330df0663b9d8`.
  Both [wrapper status](runs/R-bounds/next-pilot.status) and
  [timed command](runs/R-bounds/next-pilot.time) exited zero.
  [Stderr](runs/R-bounds/next-pilot.stderr) was empty.
- [Environment](runs/wave-bounds-next-pilot.txt) was Debian 12 x86_64,
  8 vCPU, 31 GiB reported, Python 3.13.18, cleverly 0.2.11 editable,
  NumPy 2.5.4, pandas 3.1.1, SciPy 1.18.1 and scikit-learn 1.9.1.
  One serial worker, all six thread limits at one.
- All 202 records were present. The start recorded `fits_excluded=true`
  and `original_gate_passed=false`. The [gate](probes/R/bounds_next.py)
  authenticated the first pilot and paired controls, checked both positive
  and negative witnesses, and required the applicable mutations and
  synthetic checks to separate before starting any new fit. The independent
  quadrature target was 0.09311139471849311 with maximum change
  3.89×10⁻¹⁵ against 10⁻¹¹.
- The 200 excluded records had no reader discrepancies. The driver checked
  40 ordered indices per cell, data seeds 18,500,000–18,500,039, fit seeds
  18,600,000–18,600,039, matching T01.binary row, valid public 95% intervals,
  raw probabilities, resolved bounds, both reconstructed arm counts,
  statuses, reasons and warnings. Label counts agreed with the smaller
  reconstructed arm count within 10⁻⁷. End recorded `released=false`.
  No coverage or bias was judged. All earlier pilot and fixed-control
  observations remain separate.

## Eligibility and explanations

The count column shows the range of recorded ATE arm counts, rounded to
two decimals. Outside means the number of rows out of 2,000 with a fitted
probability outside the applicable pair. The warnings column counts fits
with a captured PositivityWarning.

| Cell | Issued | Supported issued | Count | Outside | Warnings | Experimental reason |
| --- | ---: | ---: | --- | --- | ---: | --- |
| tight | 40/40 | 0/40 | 576.94–616.55 | 1,252–1,409 | 40 | (.3,.7) |
| omit | 40/40 | 0/40 | 579.10–616.37 | 1,253–1,408 | 40 | (.3,.7) |
| auto | 40/40 | 0/40 | 5.67–54.41 | 34–129 | 7 | sparse arm |
| autoomit | 40/40 | 0/40 | 5.56–47.91 | 32–125 | 5 | sparse arm |
| mild | 40/40 | 0/40 | 43.89–66.41 | 199–387 | 40 | (.05,.95) and sparse arm |

The fit and ATE statuses agreed throughout. Tight and omit had
`influence_curve`. Their fixed-bound reasons explained the missing
first-order remainder and loss of double robustness. Both auto settings
and mild had `sparse_arm_plugin`, with F44, the rounded count and the
floor of 160. Mild retained both reasons. Neither auto setting had a
fixed-bound reason. The Python warnings identified the share and bound
pair, explained sensitivity to regularization and directed users to the
support and truncation diagnostics. They occurred exactly when more than
100 rows lay outside. No other warning type appeared. An auto interval
without that warning still carried its sparse-arm explanation.

In **each cell**, issuance was 1.0 with plug-in MCSE 0 and two-sided
exact 99% limits [0.87593978, 1]. Supported issuance was 0 with plug-in
MCSE 0 and limits [0, 0.12406022]. The zero plug-in errors at the
boundaries do not imply certainty. The same 40 draws were paired across
cells. Do not pool these denominators.

The support upper limit is below .125, the share needed to expect 500
supported issues in 4,000 attempts. This does not rule out reaching 500.
Plan for a potentially unavailable supported comparison. Preserve the
separate supported screen only with at least 500 actual supported issues
in the cell. A pooled result with all issues experimental would describe
experimental performance exclusively. Retain the exact alarm, control and
single 4R rules in the [prospective brief](briefs/R-bounds-prospective.md).
No borrowing, top-ups or change to the law.

## Capacity and next decision

The serial 200-fit block took 3.92024 s, with 10.41 s wall time for the
wrapped command and a slowest fit of 0.146525 s. Peak RSS was 269,796 KiB
against the 2 GiB process gate. The coordinator recorded 32,168,144 KiB
available before launch. No parallel throughput or upload time was
measured in the fitting block.

The recorded **extrapolations** were 44 s for 200 historical fits including
reserve, 62 s with startup and file overhead against a 68 s admission
limit, and 11 s for a fresh 50-fit checkpoint against 40 s. All passed.
Keep the 76 s historical fit cap, 40 s live snapshot and 28 s transfer
watchdog. The roughly 104 s successful-path budget before scheduling
overhead still requires monitoring against 120 s. Operational feasibility
does not authorize a historical command.

For provenance, the [scope note](R-bounds-prospective.md) and
[brief](briefs/R-bounds-prospective.md) share a basename. The gate checks
each file against its own checkout but its basename-keyed stamp retains
only the brief's blob. At the pilot SHA those blobs were respectively
`470f6ef9cec50121dafe0fa27d9dcc09ce1ea6e4` and
`0fa3774ca002195b0a872a3a86a5c8e266dcba99`. Both matched the reviewed
checkout. Check both paths separately at smoke and later review.

Request a fresh clean GCP worker for the separately approved no-fit smoke
at a full plans SHA containing the intact packet, the audit directory and
the archived X182/probes path. From the audit directory run only

~~~bash
bash briefs/short.sh bounds-next-smoke "$AUDIT_SHA"
~~~

Use the brief's 150 s cap. Require the environment record, zero wrapper
and timed exits, empty stderr, two events with zero fits, and terminal
`passed=true`, `released=false`. Verify both packets and review the
result before any further authorization. No production release record is
requested here.
