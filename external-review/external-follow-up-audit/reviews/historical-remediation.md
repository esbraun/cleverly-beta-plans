# Historical fixed probes · independent remediation review

Plans `67c7414a7e3162917920186228e28b691654cf0f` against library `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`. Source review only. No probe, study, launch, private storage inspection or result adjudication.

| Command in the [brief](../briefs/historical.md) | Design decision | Required receipts if complete |
| --- | --- | --- |
| historical-a | **GO** | environment plus 12 parts |
| historical-b | **GO** | environment plus 3 parts |

Both require separate coordinator release. From the audit directory on separate fresh eight-vCPU workers with two hours each, use the same reviewed plans pin.

```bash
sha=67c7414a7e3162917920186228e28b691654cf0f
bash briefs/short.sh historical-a "$sha" f2,f11,f12,p07,p07v,p09,p09v,p16,p16v,quick,map,shift
bash briefs/short.sh historical-b "$sha" bins20,insample,classifier
```

## Controls and limits

* [X151](../probes/R/replicate_variants.py) matches all three X151 blob IDs in [historical.sh](../briefs/historical.sh). The seven original caught F2 calls precede the potentially terminating final loop. Each additional panel has two matched controls and five separate mismatches. At 16 PSUs the construction uses eight nonconstant Hadamard columns, paired strata and JK1 inflation 16/15. Both split panels now declare identical padded outcome limits within panel, bypassing the unrelated scale refusal at estimators/tmle.py:6029–6068. These are fixed sample inputs only. Require finite positive matched SEs. Check the two BRR declarations of JK1, JK1 declaration of BRR, JKn deletion and adjusted Fay signatures against data/replicates.py. Generic failures cannot clear F2.
* F11 pairs kept and discarded learners on four paths at each seed. Read the JK1 failures and SEs. Only split fits exercise a changed fold assignment. F12 retains tpw and adds four inputs at each splitting choice. The second pass classifies the two-phase data. Check the saved key for two_phase, declared sampling and non_constant user_weights exactly on the integer and rescaled selected rows (_support.py:2301–2310). Read the full reason and require experimental there. Check plain versus constant and integer versus rescaled psi and SE separately. Arm floors can independently change the label. Duplication has no label or SE equality requirement.
* [X152](../probes/R/extension_variants.py) uses archived tree e2b419737f913130ea5f384d7ad322b08d76e279. Verified _law, p07, p09 and p16 paths and source. Require both splitting choices for zero calls and direct means, including weighted means. Compare missing-outcome p09 seed 31 and mask seed 5 with 4/7 and yes/no, preserving original 0/1 meaning even when sorting reverses. Require absent-level refusals. Inspect all six p16 refusals without --pre, both plain positives and the stratum and zero-weight respondent reasons. A caught error alone proves nothing.
* [X156](../probes/R/primary_policy.py) quick has three singleton refusals and one pair, then five binary controls paired with bounded direct and pipeline classifiers, including three dead-ratio seeds. Check counted fits and refusal reasons. [p08](../../library-audit-2026-12-06/evidence/X182/X156-repros/p08_supported_labels.py) has seven policies by four settings. Map contributes five principal and three uncapped +0.5 controls. Shift adds the capped +0.5 and uncapped +1 principal cases. Each B part adds exactly capped +0.5, +1, −0.5, Scale, Piecewise and double at its own setting. Thus 10 + 18 distinct grid cells plus three three-fold shifts, 31 total. The explicit booster seed is a reconstruction detail. Check all three principal positive shifts, actual splitting, options and labels against _support_rows.py:719–747 and 3281–3308. Require a map-specific downgrade for the three non-shifts. Separate negative and large shifts from map errors and compare EFA-033/035. The label check cannot establish coverage or reproduce the registered three-fold study.

## Dispatch and recovery

The [preview](../briefs/dispatch-0200.md) and superseded fc095021685 give no authority. No historical wave or R-fixed deposit appears at the reviewed pin. Check existing workers, old and new private prefixes, branch deposits, fleet limits, budget and expiry before releasing either command. These are short fixed examples. The 1,800-second caps are ceilings. If a probe is expected to exceed 20 minutes apply [§2.4](../../external-follow-up-audit.md#24-testing-rules) before dispatch.

[short.sh](../briefs/short.sh) records both pins and environment first. Verify each archive and SHA-256 against its worker, wave and assigned part, including stdout, stderr, time and status under runs/R-fixed. Inspect every record even on zero exit. A totals 7,620 seconds at maximum caps, B 5,400 before setup and transfers. A can exit 75 before completion. The dispatcher checks the 6,750-second boundary before p and policy parts, with no such check before f parts. Monitor setup and time remaining. The wrapper can continue after recording a failed part, including status 77. Stop on insufficient memory. Preserve partials and reconcile before assigning only untouched parts under a fresh suffix. Keep foreground checks active, push verified deposits and confirm worker and disk cleanup.

[Preflight](R-open-0406.md) items 1, 2 and 4 are addressed in design. F6 equal40 and F17 reporting remain separate. Neither command closes R.
