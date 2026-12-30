# X310 independent review of the repairs

**Hold cannot be cleared.** Retargeting a draw from a supplied split plan can upgrade an experimental estimate to supported.

**1 blocker, 4 majors, 1 minor.** Three majors concern diagnostics or replay. The fourth belongs in a separate follow-up for component records. The counts exclude the unverified probe figures.

I reviewed the 28 files in `962e6322..2787f4b8` of cleverly-tmle. Source paths start at `src/cleverly/`. Scripts and outputs are in [third](evidence-review/third/).

## 1. Previous findings

### Blocker · supplied plans lose their support restriction

**The few-fold refusal works. The label repair introduces a regression.** At `estimators/tmle.py:9944–9949` the copy drops the plan when reducing the fit to one draw. This removes `supplied_plan` from the support key at `_support.py:2779–2794`.

With three partitions from `random_partition(240, k, seed=8+i)`, the parent and a one-draw supplied plan both read experimental. Retargeting the parent's own nuisance returns **supported T02.binary**, even with `conditions=result.config.support_conditions`. All three draws at five and ten folds do this live and after serialization. All 12 were experimental at the base revision (`supplied.py:8–23`, `supplied.txt` and `base_plan.txt:1–22,50–71`).

For draw zero at five folds, both retargets give 0.070379235399737 with SE 0.062038647845595284. Only one claims validation. Preserve the supplied assignment on the copy as a one-draw plan. In memory this restored experimental support without changing either number. Test against an actual one-draw supplied plan alongside the generated case at `tests/unit/test_few_folds.py:278–285`.

**Other routes.** The old `../repeat/draw.py` stops at the expected first refusal. At each of 2, 3 and 4 folds all 48 calls refused, covering three draws, ATE or RR, original or 0.2 cap, generated or frozen, live or reloaded. A hand loop gets no interval. At five and ten all returned T02.binary on these data and the parent kept three repeats. Explicit plans also refused draw zero at 2–4 (`routes3.txt:1–27`).

The exceptions at `estimators/tmle.py:8895–8901` still work. Fold targeting with fold evaluation gave T04 only at two, design-capped BRR remained experimental, and a mixed frozen [2, 4, 5] refused just the first two (`exceptions3.txt:21–79`). Stored draws are addressed in §3.

### Major 1 · frozen folds fixed, supplied plans still fail

`validation/_learner_assessment.py:1259–1264` clears frozen folds and seeds. Original and replay now agree on both risk ratios and the gap at five folds (−0.10 SE) and three splits of two (+0.28 SE), in `gap.txt`.

**Remaining major.** The in-sample copy still carries `split_plan`. A valid `SplitPlan.from_folds` with three splits at 2, 3, 4, 5 or 10 folds gets “Refused before any refit … split_plan requires enabled cross-fitting” (`routes3.py:30–34`). The check blames the fit's fold policy. Clearing `estimator.split_plan` on that copy and discarding the cached check produced gaps of −0.05, −0.03 and +0.17 SE for one split of five, three of five and three of two (`new.txt:24–25,68–69,110–111`). This diagnostic failure predates the repair. The primary interval is unaffected.

### Other findings

- **Major 2 fixed on the original seeded examples.** The supplied fits gave −2.1186452231 and −2.0942535138. The near-zero cells differ by less than 4 × 10⁻¹⁰, both random-common-cause checks run and all three drift previews are priced (`surface.txt`, `preview.txt`). Two routes remain in §2.
- **Major 3 closed.** `longitudinal/structural.py:4654–4657,5401` withholds the embedded fit by realized first-split count. The old `../repeat/check.py:4` now dereferences `None`. The 11-split statistic stays finite at 2–5. Only five returns the embedded fit (`routes3.txt:228–231`).
- **Major 4.** The denominator is correct. The numerator and medians have a verification limit detailed in §4.
- **Minor closed.** The contradictory T04 clause is gone from `_support_families/_tmle.py:126–127`. The evidence page `docs/technical-reference/method-evidence/fold-targeted-point-treatment-cv-tmle.md:181` says two only. In `limits.txt` two reads supported and three through five experimental.

### Mutation controls

All ten cases passed and all ten failed when I disabled the corresponding repair in memory (`mutation.txt`). Bypassing the wrapper lost three refusals and restored the wrong row. Restoring the old gap function lost equality or completion. Removing the given-fold flag moved the five-fold cell or triggered duplicate seeds. Returning the embedded fit failed the identity check. Reading both old artifacts failed the new arithmetic assertion. See `tests/unit/test_few_folds.py:263–299`, `tests/unit/test_simulated_confounding_longitudinal.py:682–723` and `tests/unit/test_two_fold_package.py:340–367`.

Disabling consumers individually showed a test gap. The longitudinal test caught the surface and refutation changes, and caught drift pricing only on repeated splits. Both cases passed without the preview repair. A direct `planned_refits` call then failed on duplicate seeds (`isolate.txt:1–10`). Add that call to the test.

## 2. Callers, numerical stability and public changes

- The base had three library calls to public `retarget`. All now call `_retarget_draw`. The derived risk ratio combines every draw before leverage correction (`sensitivity/_derived.py:50–83`). Omitted-variable bounds read the single fit or rebuild repeated curves and check their points (`sensitivity/omitted_variable.py:1480–1557`). The positivity sweep combines all draws at each bound, including adaptive truncation (`sensitivity/positivity.py:1748–1777`). Public retarget is the fourth caller. The warning depth adjustment at `estimators/tmle.py:995–1001,10020` accounts for the wrapper.
- **Bitwise checks passed.** `compare.py` imported changed modules from each revision in separate runs. `old.txt` and `new.txt` are byte-identical (SHA-256 starts `19B5BEFE8973807F`). The comparisons hash binary64 values and shapes for points, available SEs, limits, p-values, influence curves and numeric sweep columns. They cover one and three splits of five and three splits of two, using three in place of two for AdaptiveIPTW. They include saved and reloaded point fits, cap changes, derived ratios, bound curves, longitudinal truncation, confounding, noise refutation and planning, drift pricing, and four-replicate TMLE and single-split LTMLE bootstraps. `boot.txt:1–8` confirms five-fold jackknives and existing repeated-fit restrictions.
- `longitudinal/estimator.py:12005–12010` saves whether folds were given. `learners/crossfit.py:1604–1612` returns the stored assignments in an internal tuple or `None`. The helper is outside `__all__` (lines 81–99). Its callers are confounding (`sensitivity/_simulated_confounding_longitudinal.py:717–730,818–824`), random common cause and its preview (`validation/refute.py:7458–7481`, `validation/_planned_refits.py:679–693`), and drift pricing (`validation/_learner_cost.py:122–127,164–175`). Current saves retain the flag. Seed 3 reused the partitions and seed 4 redrew them on the seeded fit. With no configured seed the saved draws had fresh seeds and both probes reused the partitions (`routes3.txt:28–43`).
- **Minor, documentation.** No new public result type. `check_model().ltmle` becoming `None` is documented at `docs/user-guide/longitudinal-estimators.md:395–399`. Corrected diagnostics retain their types. The new single-draw label and `MethodConfigurationError` appear in `estimators/tmle.py:9931–9933`, but I found no docs page explaining them. `docs/technical-reference/validation-methods.md:379` and `docs/technical-reference/msm-projections.md:405` still describe sweeps calling public retarget. Explain why a sweep can run when manually retargeting its draws fails.

### Major · earlier saved longitudinal results

`archive.py` saved fits at the base revision and loaded them with the repair. Old templates lack the instance flag. The class default at `longitudinal/estimator.py:7836` and `learners/crossfit.py:1610–1612` silently treat them as generated. Serialization preserves the old state (`estimators/serialize.py:118–130,195–231`).

At five folds seed 17 supplied the partition and the learner seed was 3. The “original” replay moves from −2.1186452231 to −2.0859275379 at strength 10⁻⁹. At two folds three distinct partitions still fail the cell and preview with duplicate seeds (`archive-new.txt:4–6,11–13`). Generated controls work. Old point saves get the new refusal on all three draws.

Distinguish missing provenance from known generated splits. Reuse stored assignments where seed replay would differ, or decline to promise original folds if that cannot be established. The seed-only explanation at `docs/technical-reference/validation-methods.md:2845–2847` also needs the supplied-fold case.

### Major · supplied in-sample assignment

A current five-fold LTMLE refitted with `frozen_folds=(Folds.single(400),)` keeps a draw with no seed (`longitudinal/estimator.py:12971–12990`). The surface says `none` yet fits five folds at the original seed, moving −2.058904 to −2.085928 for a 10⁻⁹ perturbation. Random common cause correctly retains one. A mixed [1, 5, 5] also redraws all three (`seedless.txt:8–21`).

`sensitivity/_simulated_confounding_longitudinal.py:708–730,822` conflates absent seeds with a request to redraw. `validation/_learner_cost.py:122–127` drops those partitions too, although drift execution keeps them (`validation/_learner_assessment.py:702–708`). Decide whether to reuse assignments separately from whether every learner seed exists.

## 3. Draw records

**Decision (b), major follow-up.** These records alone need not hold X310. Give draw and node reporting its own row. The problem predates the repair across fold counts. Users must select a component explicitly. I found no page or printed recommendation to report its interval. Text alone leaves a real risk when the estimate is printed on its own.

- All four engines showed experimental intervals at 2–4 folds (`routes3.txt:174–227`). At five the TMLE draw carried T05.binary. The draw record has no summary. Its estimate prints an ordinary interval, and even the full estimate summary gives no one-split warning (`new.txt:112–131`, `supplied.txt:99–119`). `docs/user-guide/longitudinal-estimators.md:326–329,723` invites reading a draw and separately directs reporting the combination. The caveat is in `estimators/_nuisance.py:1286–1291` and `longitudinal/estimator.py:2236–2257`. The latter and `docs/technical-reference/longitudinal-tmle.md:3438–3442` wrongly imply that the seed alone recreates a supplied split.
- `estimators/tmle.py:1699–1720`, `longitudinal/estimator.py:2352–2364,9519` and `inference/influence.py:1502–1525` prevent a stronger label and preserve a draw's own experimental reason. Covariance, contrasts, ratios and bands use per-draw information (`estimators/base.py:1170–1222,1331,1509`, `estimators/tmle.py:6295`, `longitudinal/estimator.py:2839–2848,2964,3034,3221,12543–12544`). Point sweeps can rebuild from nuisances. Keep internal estimates and expose a restricted view. Mark one split, withhold inference below the floor and prevent median-only support claims at any count. Include `RepeatFit.inference` (`estimators/_nuisance.py:1281–1285`) as well as `estimates`.
- `longitudinal/blip.py:1707–1719,2758–2776` exposes an exempt working model. `routes3.txt:44–66` shows two folds, experimental CIs and p-values, without a one-split warning. The guide and plotting page direct readers there for diagnostics (`docs/user-guide/longitudinal-estimators.md:477`, `docs/api/plotting.md:150`). Include both `node_fit(t)` and `node_fits`.

## 4. Numbers and exemptions

**Major 4, denominator corrected, numerator unverified.** `paired.py` found exactly one record per draw, split and coefficient in the first 3,000 gated draws of `tests/canonical/two_fold/round-1/rows/blip-cs-estimates.parquet`. Five two-fold, one five-fold and one ten-fold split per draw give 21,000 (`tests/studies/two_fold_run.py:104–123`). Of 105,000 slots, 104,920 show a stored SE and zero splits exceed ten times a coefficient's within-count median.

The table contains only the original `se`. I found no per-split refitted SEs in either repository. `tests/canonical/two_fold/blip-current-se.json:7–15` and `docs/technical-reference/cv-tmle.md:1208–1214` now agree. The earlier `plans/rows/X310/readings/blip-present-se.json` still counts 24,500 splits, 50 spikes and a five-fold median ratio of 1.0318. The revised **46** splits, 51/16/8 extreme SEs and ratios **1.0389/1.0317/1.0304** cannot be derived from these aggregates.

I regenerated the first 300 draws (2,100 splits) on the reviewed code. Median paired SE ratios were 1.03964, 1.03161 and 1.03198. Six extreme SEs came from two splits, draw 89 split 4 and draw 227 split 1, both at two folds (`paired.txt:10–14`, `paired.jsonl:90,228`). This checks scale only. At 600 seconds for 240 additional draws, the full sequential run would take about two hours. The probe changes no declared gate. Retain keyed refit rows with the reading to make it independently checkable.

**Few-cluster studies.** The exemptions are appropriate for historical measurements. `tests/studies/few_cluster_floor_tmle.py:304–312,525–526,555–591` uses up to five folds, capped at J for stacked fits and floor(J/2) for pooled fold evaluation. Thus even two folds occur. `tests/studies/few_cluster_floor_ltmle.py:126–128,278–296` caps at J. Without the decorators the sampled TMLE and LTMLE calls refuse. DRTMLE already runs. `tests/studies/fold_floor.py:18–26` restores the process-wide threshold in a finally block.

**No stored verdict moved.** `clusters.py` matched both verdict columns on all 1,472 point-study and 320 longitudinal-study rows from published limits and failure accounting (`tests/studies/evidence/property_verdicts.py:2744–2769`, `tests/studies/few_cluster_floor.py:91–92,1050–1051,1156–1162`, `tests/studies/evidence/property_failures.py:3247–3275`). I matched retained counts, withheld counts and coverage over requested draws from 118,952 and 8,000 low-fold positive reference records, including DRTMLE. Sampled decorator results equaled bypassing the refusal alone. Fresh points differed from historical rows by up to 0.000591 (`clusters.txt:5,10–19`). I did not regenerate the full studies.

## Commands and limits

- From tmle, `git rev-parse HEAD`, `git diff 962e6322..2787f4b8 -- src docs tests/unit tests/e2e tests/studies tests/canonical/two_fold/blip-current-se.json`, `git grep -n '\.retarget(' 962e6322 -- src tests/unit`, scoped `git show`, `git ls-files -t tests/canonical`, `rg` and `Get-Content`.
- Used workspace Python with bytecode disabled, one numerical thread and absolute tmle source and repository roots first on `PYTHONPATH`. With `D` set to the evidence directory, ran `python "$D/repeat.py"` (all 21 previous scripts with redirected outputs), `mutation.py`, `isolate.py`, `routes3.py`, `supplied.py`, `base_plan.py`, `exceptions3.py`, `seedless.py`, `clusters.py`, `sample.py`, and `paired.py 60` then `paired.py 300`. Ran `compare.py` and `archive.py` with `old` and `new`. The focused pytest run via `focused.py` had 174 passes and 44 warnings. I did not run the full suite.
- All 111 tracked files across the three named studies were present. Elsewhere `S` marked 14,538 gzip, 547 parquet, 103 JSONL and 56 CSV files absent. I could not verify other studies' individual replicates, realized splits or verdicts from those files. The missing paired BlipProjection refits are separate from these checkout omissions.
- From plans, `python tools/plans_check.py` exited 0 with zero errors and five existing missing-commit warnings in `archive/INDEX.md`.
