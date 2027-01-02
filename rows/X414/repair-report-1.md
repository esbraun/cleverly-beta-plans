# X414 evidence pages, repair 1

## Open questions

- Does the plan's 0.7818–0.9387 refer to a historical fit? For the stratum 2 logit slope, `stratified-incremental-msm.md:323` and the current `logit_v2_a__correctly_specified` row give a 0.7982–0.9931 SE ratio interval and 0.9372–0.9626 coverage interval. I removed the conflicting repetition and left the table and failure unchanged. Run `python evidence/repair-1/verify.py` from the library with the script path adjusted to the row.
- Table verification is incomplete. The search found candidate values, sometimes in unrelated columns. I checked the main corrections by study and cell. I could not independently confirm every retained number. See `evidence/repair-1/final-unresolved.txt` for values and `README.md` there for follow-up.
- Still open by paragraph are 17, 26, 48, 69, 88, 92, 125, 151, 188, 191, 195, 241, 313, 338, 349, 356 and 409. For 11, 31, 36, 40, 49, 50, 54 and 91 the rounded imbalance factors come from family maps.

## Scope and changes

Only the step 1 pages changed. BASE includes the two reviewed commits with no intervening row. The cleared floors, tests, support rules and registered cells are unchanged. No studies, mutations or later build steps ran.

- `paragraphs.md` records 419 decisions, including the ledger fragment. I classified 208 as true, 35 as stale, 39 as missing a subject and 137 as repeated, including overlap with older page text. I consolidated the 37 close matches, checked the 17 rewrite sites and folded the restrictions into Limits or Limitations. The reviewed passages went from 14,790 words in 419 paragraphs to 11,991 in 315. The patch touches 119 pages.
- `survival-node-bounds.md:256` records 12 paired checks. `eliminated-competing-events.md:275` limits the eight comparisons to one-fold time-varying fits. `adaptive-iptw.md:396` distinguishes the separate study with 94 pairs.
- `stratified-dr-tmle.md:234` explains why the V = 2 comparison lacks power. The upper bound is 0.0618 against 0.05 with resolution 0.0725. `fold-evaluated-strata.md:409` distinguishes declared coverage of 0.9685 from stacked coverage of 0.9165.
- `mtp-boundaries.md:307` identifies LTMLE and SDR for p5 against natural. `cross-fitted-end-of-study-longitudinal-tmle.md:253` separates the always-treat mean from the contrast in the full refit.
- `long-horizon-categorical-longitudinal-tmle.md:542–547` identifies the four gated targets and the third-arm control. `option-stopping-point.md:136` groups stopping rules by outcome. `separable-effects.md:44` reports 66 stalls in 9,200 fits.

## Checks

Commands and last lines are in `evidence/repair-1/checks.txt`. The lean tree omits large study data.

- `bash static.sh` gave 10,409 passes, three skips and two failures. I excluded canonical runner parity, canonical line endings, lean checkout and study seed roots to avoid broad inventory scans.
- `bash base.sh` reproduced both continuous-time longitudinal ledger failures on BASE. Both need the absent `longitudinal-rows.csv.gz`.
- `bash checks.sh` gave 8,901 final static docs passes and 743 deselections. `ruff format --check .` found 4,158 files formatted. `ruff check .`, docs impact and whitespace checks passed. Prose advice remains.
- `python offline.py` could not build the HTML with warnings as errors. The locked development environment lacks `myst_nb`.
- The broader docs run reached 98% before I interrupted it during the documented-size tutorials to respect the CPU budget. It reported 9,466 passes, 24 deselections and 123 warnings. The remaining runtime checks are unverified.
- The shell reported about 22 minutes 16 seconds of total child CPU after the background job exited. That includes setup and editing. My running estimate missed some child time.
