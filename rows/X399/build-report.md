# X399 build

## Open questions and release decision

No unresolved formula choice. **Google only after independent code and declaration review.**
See `runner-brief-tilt.md`. No registered keys drawn or study launched.
Require all 120,000 target rows and the coverage and control decisions in
`tests/studies/x399.md`. Any failed gate needs investigation before release.
The tree cell is descriptive. Coverage of restored limits is unknown.

## Refresh and departures

- Original BASE 12affa5ef. The pinned plans commit ed6b138ca contains the stopped rev 3.
  Used rev 4 and the study source at 05638906, named by the later clearance.
  Applied all three minors. See `evidence/build/anchors.txt`.
- Since ab7b9df6, X396/X384 changed shared policy credit and median leverage,
  the interval reference fix changed pooled additions, then X424 supplied the two-risk helpers.
  X379 and X372 do not change this formula.
- The three-repeat PAF is .5726792713 with SE .1295390686 and CI [.3012019132,.8282095393].
  Scaling the pooled addition too reproduces the plan's .1296455344 and [.3009787908,.8284195551].
  Kept BASE leverage. See `repeat.py`. A raw retarget precedes leverage on both versions.
- The original shell ended during validation. Its temporary filesystem became inaccessible.
  Recreated the two lean checkouts, edits, snapshots and evidence in a replacement shell.
  The red patch hash matches. Intermediate patches after step 1 are reconstructions.
  Original scratch and the unfinished documentation build log could not be recovered.

## Array repair and timing

Patch base **b4128695871e1eb5bab9aae2ef072053450eea54** includes the X424 array
change, declaration review and compensated block sums. The branch was initially
absent. Prepared PAR first and joined the full tip when published. Both shared
files merged cleanly. The original 90,488-byte patch is preserved.

- inference/_hidden.py:877 computes tilted PAR across arrays in the same blocks of
  8,192 cuts as PAF, carrying both parts of each sum. PAF calls _ratio_reach.
  The repair owns fold iteration and the rare exact rounding fallback.
  test_tilted_attributable.py:412 forces blocks of two cuts through both links.
  Updated five mutation sites for the new array expressions.
- See evidence/build/join. capture.py gave 189 passes before and 196 after.
  compare.py matched all 9,944 numbers, 115 warning categories and other fields
  across 86 original tests including near poles, tied orders and empty groups.
  moves.py matched all six arrays for 7,432 moves over 1, 2, 5 and 7 folds.
  smokes.sh matched 180 target records. Maximum absolute gap was zero throughout.
  The five outputs in files.txt were byte-identical, including mutation results.
- benchmark.sh used one fresh process per tree, one numerical thread, logistic fits
  with 100,000 rows, 9 events and 9,926 missing outcomes. Wall and CPU seconds
  exclude setup. Linux peak RSS includes imports. These are single runs.

| Tree | Fit wall / CPU | Fit peak MiB | Additional tilt +2 wall / CPU | Overall peak MiB |
| --- | --- | --- | --- | --- |
| Main 3fc04a60bbcbe42a3de34842f7ff9ca7e4495550 | 3.66 / 3.66 | 321.0 | 1.57 / 1.57 | 329.5 |
| Original build | 20.05 / 20.01 | 328.3 | 11.67 / 11.66 | 337.2 |
| Joined build | 4.03 / 4.03 | 326.3 | 1.64 / 1.64 | 336.9 |

## Library changes

- sensitivity/_tilt_targeting.py:817, targeted_tilt_estimates.report.finish passes tilted
  risks and response chances from each sliced solve. No extra solve. Credit keeps the
  calibrated arm mechanism and both residuals.
- inference/results.py:1137, attributable retains exits and passes one component for
  tilted PAR or PAF. inference/_hidden.py:227, _ratio_inputs accepts the response pair.
  Its untilted call keeps four arguments for X424. No edits to _qualifying_cuts,
  _risk_moves, _moved_means or _ratio_reach.
- inference/_hidden.py:726,778, hidden_variance and observed_variance use a scalar.
  Maximize slope, endpoint and replacement per arm. Keep zero moved natural risk for PAR.
  PAF keeps X424's denominator guard. Cancel signed residuals before credit, once.
- inference/influence.py:2403, _PolicyInterval.pooled, mixture and mapped carry one
  bound. ParameterEstimate and median_estimates:6314 lose only the tilt comparison
  state and its signature exclusion. Removed withhold_tilt, _tilt_factor and _withheld_tilt.
- sensitivity/missingness.py:500,795, missingness_tilt and _tilt_payload publish the
  intervals and readings. _objects.py:476 MissingnessTilt.build and _summaries.py:1531
  tilt_summary drop the few-responder status and notice. Other refusals remain.
- tests/studies/x399.py:49,71,150,155,261,273,288,296 handles design, independent
  historical reads, keys, run guard, shards and scoring. Criteria beside it.
  tests/tiers.py:137 puts the declaration test in once. tests/docs_map.py:759 routes
  the study to sensitivity. No change to the CI time ceiling.
- docs/technical-reference/validation-methods.md:4263 gives both changes.
  Lines 4285–4287 explain why agreement among few responders after a large tilt
  can leave no useful information. Example median widths reached about five
  times the largest possible change.
  See also inference.md:229, evidence.md:88, policy-ratio-interval.md:43 and
  method-evidence/missingness-tilt.md:11 there. User guide sensitivity.md:441,
  API sensitivity-validation.md:71 and development/releases.md:16 explain restoration.
  With weak overlap even one success and one failure can leave limits too narrow.

## Tests and deliberate mutations

- BASE gave three red tests and nine passing controls. See red.txt.
  Shared test_missingness_tilt_targeted.py:275 now requires all targeted limits.
  Shared test_policy_ratio_interval.py:497,526,695,1005,1136,1171,1191,1446,1657
  checks the scalar interface, earlier reaches, mixed groups, pooling and publication.
  Moved the old strict threshold test to test_x399_design.py:9 for the historical reader.
- test_tilted_attributable.py:42 checks both statuses, warnings and limits. At +2 the
  two-success PAR interval is [.047394,.140455] and PAF [.383664,.752628].
  At :183 substituting the known opposite risk gives lower ends .051015 and .400267.
  At :213 the empty reference example returns PAF [-1.354200,.325700].
  The two-success stress example still misses at lower ends .139395 and .833014.
- At :121 direct whole-prefix odds enumeration killed each change below. The mutation
  script restores the original definitions after each assertion failure and reruns clean.

| Deliberate change | First failing case, target |
| --- | --- |
| Initial reference risk | 1 PAF |
| Initial natural risk | 0 PAF |
| Fitted treatment mass for received | 0 PAF |
| Swap response chances | 5 PAF |
| Common tilt | 2 PAR |
| Double tilt | 17 PAF |
| Drop slope | 0 PAR |
| Drop endpoint | 0 PAR |
| Linearize fraction | 0 PAF |
| Drop PAR replacement | 8 PAR |
| Empty upward only | 0 PAF |
| Empty downward only | 8 PAR |
| Reverse direction | 8 PAR |
| Subtract credit twice | 1 PAR |
| Square before cancellation | 3 PAR |

- At :251 the tilted guard rejects eight steps and retains nine. X424 tests cover
  clipping, overflow, zero and negative moved risks. At :310 six shown PAF widths
  over three continuous covariates keep BASE median .6603229928.
- At :314 and :357 check odd and even splits, fit covariance, cached replay,
  refitting, save and reload, plot, bootstrap, retarget with reported leverage,
  unequal weights including zeros, strata, clusters, calibration and a three-arm
  direction with reference 1 and a zero multiplier. Both interval searches reach +2.
- test_x399_design.py:14 uses synthetic rows to reject red, duplicate and missing
  results and empty required subsets. It checks that multi_tree never gates.

## Byte comparison and affected records

`bytes.py` compared 16 fixtures against the original BASE on independent import paths. Files base.txt and build.txt
match at 86,569 bytes, SHA-256
`ac157a209d62cc128fa97964ed4dc966aaaddc9062688bb1c986bb6cc3c325a9`.
The script compares fit numbers, curve hashes, labels, reasons and warnings, zero shift,
other targets and tilted points. It excludes the changed nonzero SE, limits and status
on eligible targets. Full bypass comparisons include cluster and BRR, fold evaluation
of other targets, regime, CTMLE and DR-TMLE diagnostics. Constant outcome,
undefined PAF, explicit strata and excluded fold requests give the same refusals.
This is fixture evidence. Stamped df, curve-t and unsolved tilt warnings were not
individually byte-compared.

- policy_ratio_interval, paf_missing and paf_missing_plain, PAR and PAF at −1, 1, 2,
  plus tilt_few PAR at 2. In 52,000 historical intervals 832 were withheld, all in
  tilt_few. Retire the shown-only claim with its paired control. Keep archived readers.
- missingness_tilt_inference, PAR at −1, 1, 2, 8,400 intervals each. Wider PAR limits
  favor coverage and tails. ATE property gates are unchanged and tilted PAF is descriptive.
  No rerun. See tests/canonical/recorded-before.md:6,169. Individual movements cannot
  be counted without omitted rows.parquet, replicates.parquet and property-replicates.parquet.
- 90 independent smoke fits, 180 target comparisons against BASE and the earlier control
  via paired.py. Ten fits per cell project 4.16 CPU hours. Exact thresholds are 756/800,
  3724/4000 and 11117/12000. The control failures and production gates await Google.

## Concurrent branches

`branches.py` compares definitions against each branch's merge base. See branches.txt.

- X385 ce2f794c4 and X413 37bf3f394 both overlap in hidden_variance and
  median_estimates and both edit the ParameterEstimate class. No common function
  in inference/results.py or test_policy_ratio_interval.py. Merge the scalar returns
  with X385 eligibility and X413 caution propagation. Keep their split and signature
  fields while deleting the tilt-only fields. Check shared ledger, tier and docs lists.
- X413 has no runtime caution reader on BASE. Verify input cautions and licences on
  restored fits when integrating. Count poor_overlap before adding the supplement.
- X426 was not supplied. Shared code touched is listed above. No new untilted
  calculation or two-policy ratio rule. Keep X424's component order and fold averaging.

## Validation and limits

Commands are reproducible from evidence/build/checks.sh. Terminal summaries are beside it.

| Command or selection | Last result |
| --- | --- |
| Locked dev sync on Python 3.13, no project install | wcwidth 0.9.4 |
| Red selection on BASE | 3 failed, 9 passed |
| evidence.py and BASE smoke comparison | tipping done, paired done |
| tests.studies.x399 smoke | 4.157433904666667 projected CPU hours |
| Joined pytest all 24 files in selected.txt | 902 passed, 1 missing historical file |
| CLEVERLY_TEST_TIER=static pytest tests/unit with four exclusions | 9873 passed, 2 missing-data failures |
| Ruff check and format on source, scripts, docs and named test areas | All checks passed, 3302 files already formatted |
| mypy with silent imports on changed modules | Success, 7 files |
| mypy | Success, no issues found in 418 source files |
| Scoped docs impact with PR body | PASS, three explained waivers |
| tests.prose on eight pages | reviewed findings and split two new paragraphs |
| git diff --check | clean |

The search found 433 candidate files. Selected the nearest routes, both area memory
guards, X424 tests and static call-site review. See inventory.txt, selected.txt and
not-run.txt for every name. The 394 nonstatic omissions include indirect TMLE
routes and designs with study keys. test_constant_level.py is absent at BASE.
No extra checkouts of study files. The static run excluded test_canonical_line_endings,
test_canonical_runner_parity, test_harness_failures and test_lean_checkout because
they traverse the canonical tree or enumerate the unscoped index. Two red-cell ledger
tests require continuous_time_longitudinal/longitudinal-rows.csv.gz. The historical
policy verdict reader needs policy_ratio_interval/rows.parquet. These are known
lean omissions, so no rerun on BASE. No unexplained test failures remain.
The offline Sphinx build was interrupted. No complete HTML build, full fast suite,
remote execution, independent build review, merge with concurrent ratio branches or push.
