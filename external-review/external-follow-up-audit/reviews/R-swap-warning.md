# R matched MTP warning preflight

**GO for the two fixed cases.** No required changes. Static review of
plans `107d54050cc1800a008ee54d758221a7ad0e40ea` against library
`e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`. No execution or result verdict.

- [Probe](../probes/R/swap_warnings.py) matches X179 p01 and _law in draw
  order, design, shifts, logistic fits and seeds. The explicit alternative
  matches [swapglm](../probes/R/res_late.py). The [pilot](../runs/R-res-late/swapglm.stderr)
  has 28 identical PositivityWarning headers, each with an echoed source
  line. Its aggregate cannot assign those headers to individual checks.
- The guard checks two upper excursions in 500 and a maximum above both
  finite caps. The positive fit should show 0.4% above 3.53. With only the
  first cap changed, neither policy should generate an upper excursion
  under the rule in `interventions/policy.py`. Compare each check to its
  own count. A cap changes the intervention and can change drift stopping.
- The pinned `validation/_learner_assessment.py` supports these fields and
  requests. Calibration costs zero refits, seeded drift uses two shares
  with 5 to 40 draws each, and swaps use three seeds for baseline and glm.
  The [dispatcher](../briefs/short.sh) selects the dedicated case before
  the wildcard, runs separate isolated processes, saves both streams and
  status per case, and checks six lines. The [brief](../briefs/R-swap-warning.md)
  requires manual verification of markers, statuses and readings.
- Require `ran` and an actual `glm: shift` comparison. Swaps can return
  `ran` with baseline results alone. Inspect drift detail for failures.
  Refits count attempts, so report equality of warning and refit counts
  separately from repetition. Equality alone cannot assign a particular
  warning to each attempt or prove every fit succeeded. Count native
  headers only, excluding attached records and source echoes.
