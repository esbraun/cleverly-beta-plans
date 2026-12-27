# X316 decision on the historical three-arm comparison

**Hold registration, adaptive implementation, study launches and merge.**
The two independent reviews agree. The frozen deployment rule fails the
only historical Wald comparison for G14.three_arm. Changing which fits may
receive support exceeds the audit's arm-level scope.

## Eric's answers, 2026-12-27

Both were given on decision cards. They settle the two questions below. Neither lifts the hold.

**G14: "Allow the exception".** The exception covers only what the study measured: arm 2 against
arm 0, either direction, at visit 3. Those labels stay. Future fits of the same kind with 24 to 31
columns can also read supported if all other checks pass. The steps this page sets after approval
still apply: write the scope amendment, then get a fresh independent review of the exact change
before the baseline changes or the hold goes.

**G51: "Allow, as measured only".** A new survival-curve label at visits 1 to 4 may rest on
"measured at these sizes, on these simulated populations". Levels with a declared mechanism can go
to a study after screening and review. Levels with an estimated mechanism stay on hold. The answer
starts no run by itself.

## Decision for Eric

Answered yes, above. The question as it was put:

May X316 make a separate historical correction for the measured arm 2
versus arm 0 difference and its reverse at visit 3? Recommend yes, subject
to independent review of the exact change. A no leaves the result blocked
and requires a new decision on how to qualify the existing comparison.
Neither response authorizes claiming calibration for another interval.

* Limit the change to G14.three_arm, Wald/Wald, cause 0, difference
  (2,0) and (0,2) only. The outcome regression must be unshared at
  visit and contributing horizon 3. Add the two earned 31-column
  boundaries, with 348 plan rows and 164 event units (41 effective
  minority events), retaining the tolerance and exact event floor.
  Preserve the existing caps, other visits, levels, contrasts and roles.
* This would newly admit widths 24 through 31 when all remaining checks
  pass. It restores the old labels on the 1,600 audited IDs, including
  the same eight experimental cases, but the wider rule would also apply
  to future fits in this narrow scope. No such rule has been installed.
* After written approval, finalize the scope amendment and obtain a
  fresh independent review before changing the historical comparison
  baseline or removing this hold. Keep the reviewed adverse record and
  require the full label regression, empirical pair, floor, boundary,
  reverse-direction and negative-neighbor tests. No run to improve a result.
  The independent outside-row change review is still due before library merge.

## Findings

All 1,600 paired estimates and standard errors passed their agreement
checks. Each terminal fit offered 31 columns, not the previously recorded
23. With 31 columns the ordinary rule requires 1,550 followers per arm.
There are only 2,000 people across the arms. The deployed 23-column
exception cannot answer these requests. No losses, constant paths or
event-floor failures account for the change.

| Reading | Retained / 1,600 |
| --- | ---: |
| Historical rounded and historical raw, each | 1,592 |
| Corrected empirical design | 1,592 |
| Corrected width with deployed caps | **0** |
| Restricted proposal, diagnostic only | 1,592 |

All IDs 0 through 1599 failed under deployment. The other readings missed
84, 97, 124, 305, 986, 1364, 1417 and 1585. In each direction and each
reporting view, 1,592 labels moved from supported to experimental. The
diagnostic reverses those moves without any neighbor label change.
See the [width review](g14-width-review.md) for the complete differences,
including changed reasons and ties. The [confidence review](g14-evidence-review.md)
accounts for all 12 historical-to-current decision crossings. Current
base and head agree. Actual current interval scale and p-value were not
stored. There is no new calibration or comparator claim.

## Reproduction and custody

The [first stop](census-attempt.md) remains visible. Assignment
8e279133f6bf used V 8f693ae556ce with the original head 4332c5dfc772
and base db5a9683934d. All 45 recovery checks passed. All 79 inherited
captures were carried verbatim. The runner added only the remaining
1,521 base and 1,600 head captures. The first complete base and head
receipts were ecb861b1e381 and 3de347d4310f. Both report passes
exited 2 with only deployed as blocker and identical hashes. All 3,223
Git files matched the VM. Keep the immutable
[final receipt](https://github.com/esbraun/cleverly-beta-plans/blob/dd68127d496a365fa6e056478ef0df770f916b84/rows/X316/width-census/meta/final.json)
and the full ledgers in codex/x316-width-census-ckpt. No owner artifact
was replaced. The large report is available from the Git commit even
if the GitHub viewer cannot display it.

On the continuation the base and head waves including receipts took 748
and 925 seconds. The two report passes took 64 and 63 seconds. Final
archive 38,638,874 bytes. The worker and disk were removed. Creation
through deletion was 3,221 seconds, plus 1,368 seconds on earlier runs.
Total 4,589 seconds or about USD 0.166 at USD 0.13 per hour, before
storage and transfers. The per-run rounded ledger estimate is USD 0.1651.
There are no remaining X316 VMs or disks.

## Separate G51 decision

The [visit-five review](visit-five-review2.md) accepted the corrected
historical qualifications. The separate decision on the
[finite-size claim](g51-revision.md) is [answered](#erics-answers-2026-12-27), as measured only. Recommend allowing a
measured claim limited to the stated laws and sizes only after the screen,
all empirical gates and review. Estimated-mechanism levels remain held
without a fitted bound. No G51 run is authorized yet.
