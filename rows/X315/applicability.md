# X315 source applicability before archive qualification

Static trace only. Library pilot f56f55498c6 and qualification
19982e5de59 use source based on b10cc1be853. Replaying the archive
requires that source. A later integrated head needs its own checks.

## Landed first

X317 #1309 at 08edf92f4e7 updates structural G42 targets and text.
X325 #1308 at 2239d9229ed changes fold-evaluated paths. The pilot
uses one pooled split with cv_evaluation off (x315_safety/fits_guard.py:135–146).
The OVB plug-in study fit at lines 610–655 sets cross_fit only.
Neither traced change alters a pilot or one of our four registered
calculations. Integrate before new evidence, preserving the fold refusals
and corrections, and check again. Do not move the qualification checkout.

## X313 working source

Use `claude/project-thread-751ciw` @ 6756d7db5675 for this inspection.
The older 1f9daa0eed8 branch misses the S revision d20a01a1bec.
Do not merge an unlanded branch. Repeat on the actual merge.

- At tests/studies/sparse_arm_support.py:871–895 the library pins and
  scope replace library_switches. At 1188–1197 aggregate returns only
  label, factor and row-factor counts. The frozen driver calls the old
  function in fits.py:53 and reads four values at fits_readings.py:133,182.
  Adapt the new driver and its schema and tests before new fits. Preserve
  historical evidence on the prior pin. Never infer a missing varies flag
  as false. Check the probe, arguments and status readers explicitly.
- Check historical and new S seeds under both prefixes. S:535–540,
  565–569,898–918 now includes a 6,000-draw fresh clustered law.
  Compare seeds.py:84–116 with *all* intervening streams. Any unresolved
  stream conflict holds new work.
- On both 21 and 22 retain independent concentration, carrier, pooled
  label and support checks. S:1854–1882 uses c_fac below 2 as its second
  screen. Do not substitute this for the actual flag with unequal weights.
  Inspect _propensity_calibration.py:462–511 and _arm_leverage.py:1109–1116
  including equality and rounding at 2. The original pilot retained both
  active S parity and actual two-part checks per declaration.
- Law 15 uses the clustered correction and df. Follow tmle.py:5262–5305,
  5338–5374, _arm_leverage.py:411–478,931–1021,
  influence.py:3653–3754 and cluster.py:1195–1251. Its derived uncal
  comparison retains the shipped midpoint, df and correction. Recheck
  both widths, labels, qualification assumptions and applicability
  on the integrated head. Check the matched case-control design II
  route through _case_control_known_prevalence_law.py:258–282 and
  two_phase.py:2023–2051. No automatic carry.
- Preserve both typing imports near _arm_leverage.py:73–74 and the
  adjacent df and X325 refusal language near point-treatment-tmle.md:699.
  Recheck tiers, support rows, paired evidence and the advisory diff.

These are prospective integration checks. Do not substitute new source
into a measurement, release extension or acceptance, or infer safety
from the archived input comparison.

## X326 Part A

Static inspection at e9bc7c70f880 after agreeing order in #2526.
The changed intervals apply to reported range_logit estimates in
omitted_variable.py:3773–3786,3987–4050 and _limits.py:65–150.
The six plug-in targets are contrasts with continuous outcome
(omitted_variable_bound_plugin.py:134–143,1123–1158). X26 now uses
ovb_limit_coverage.py:326–374 end_interval, which retains the old
interval_reference calculation for those contrasts. Preserve the
signed curves and leverage-adjusted SE, parity at 1e−12, coverage
multiplier 1.959964 and the plug-in 99% SE/SD and coverage bands.
The advisory options.py:68–73,207–230 streams also use continuous
contrasts. The bounded means changed by X326 are outside the guard
per impact-runtime.md. Verify again on the actual integrated rerun
head before evidence. No inference from the static trace alone.
