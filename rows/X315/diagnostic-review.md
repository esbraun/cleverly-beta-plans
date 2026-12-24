Verdict — merge after fixes. No fixes required for the diagnostic stage.

0 blockers, 0 majors, 0 minors, 0 nits.

Reviewed the library diff `b8da26d12e79..11729a2a8d056cc18daad3cb9f23375336a16be5` on
`codex/x315-variance` against plans `2ee0659e83be2266964e1b6034629872e39cd28b`,
X315 plan rev 2 and diagnostic-design.md. This is an independent static review under
guide/step-prompts.md §§0 and 5. No fits, sampling, smoke, studies or test execution.
`git diff --check` passed. Quantitative design review and the authorized VM smoke
remain separate steps. This verdict covers neither production code nor a library PR.

## Verified, no finding

- The inner TMLE call at `tmle.py:9930–9996` preserves the shipped eligibility checks.
  The scoped override returns the original 20 result for baseline, repeats 20 through
  the variant path in smoke and removes only the variance mechanism for raw. The
  eligible routes have one repeat and no folds. The second-pass hook checks the
  calibration-disabled first pass, its curves, tilt inputs, final sampling probabilities
  and weights. The design-I hook checks the within-outcome variance after mapping.
- Compared the PAVA, shape, clipping and odds paths with `_propensity_calibration.py`.
  The independent count reconstruction follows `_arm_leverage.py:294–374,525–528`
  and `inference/influence.py:1356–1402,1644–1711,1769–1773`. It divides before
  multiplying encoded odds, scatters the flat and carrier blocks in row order, tests
  the pooled count and individual concentration flags, and covers all references.
  The two-group witness crosses the floor and rejects bypass. Carrier-only count
  changes leave a stable pooled flag alone.
- The bridge substitutes both means on the observed partitions. Truth calculations
  exclude filled rows before weighting. The three pieces telescope rowwise, the
  cross-products and differences use common rows, and the independent H control
  keeps zero-carrier levels. The exact two-row enumeration separates a fixed group
  from the outcome-selected grouping. Nonuniform weights, swapped carriers, mass
  exclusions and relabeling have explicit controls.
- Traced both design-I ratios and means, the shared cohort through all three
  sampling routes, sorted multi-arm columns against population label order and the
  unbalanced binary bounds. The law tests double quadrature order. The registered
  ratio readings retain natural limits and log SE. The bound reader checks the
  signed full curve at each end against `parameter_rows`, keeps package limits
  separate and keys declared refusals to both ends. ATC reads the treated carrier.
  MOVER uses its two component references.
- The two unrestricted primary contrasts use paired one-sided lower bounds.
  The twelve separate screens use Guarded, target-specific carrier membership,
  numeric denominators and exact fallback zeros. The tests distinguish 79/80
  changes, 143/144 pairs, negative and zero means, missing keys, a wrong branch
  and an empty jointly supported subset. The transfer audit can withhold progression.
- Checked entropy roles and old probe ranges, canonical payload and manifest
  hashes, no-overwrite publication, missing and duplicate key rejection, error
  checkpoints, resume and complete reconstruction. The operator keeps checkpoint
  commits separate from the immutable source HEAD. Smoke must still demonstrate
  actual adapter parity and metadata round-trip on that pinned VM environment.
- The two `tests/tiers.py:400–401` additions classify declaration and result checks
  for the once tier. The fits module directly imports study code and must declare a
  tier. The driver checks the schedule, planning numbers, decision and checkpoint
  contract, which also belong there. The mechanism module remains on every
  interpreter. Existing tier tests pin module existence and disjointness. No test
  moved, threshold changed or exemption was added. No new learner, nuisance-based
  support dispatch, plot, assessment, public API, documentation waiver or registry
  change. Production mutation tests and docs impact belong to the later stages.

## Findings

None.
