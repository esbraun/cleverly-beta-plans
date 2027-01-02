# X413 join repairs

## Failures beyond wording

- Study aggregation passed a retired keyword to EstimandSummary. This stopped the withheld and optimal-regret checks and would stop study drivers using cell_summary.
- The HTML renderer inserted a prohibited line break tag. Each line of a multiline note now has an escaped paragraph within its list item.
- Transforming an existing contrast lost its input assumptions. The transformed result now merges findings and assumptions from the source and the mapped estimate.
- The fitted-policy tie warning disappeared. It again names only estimates whose plans use the policy, including contrasts.
- At a held modifier value of zero the plotted curve could lose the warning for a sparse coefficient. The plot uses the coefficient note when no plotted point warrants its own count note.
- A targeting plot marked withheld points but dropped the reason. The plot now reads the reasons stored on the withheld rows.
- The continuous-time summary repeated bootstrap warnings in full detail and omitted the band from the list of affected intervals. The band now participates in the same grouping as the bootstrap intervals.
- The note coverage test exposed six dead label codes, one old outcome note now carried by assumptions, and two one-sided learned-rule codes that no longer reached estimates. The first seven codes were retired. The two learned-rule warnings are again separate notes, printed once.
- Tests of table schemas, including refutation draws and method availability, still assumed the old columns. Bootstrap codes were parsed as JSON. Tests now check the revised schemas, the exact old numeric fields and the correct encoding of each new field.
- Two shown inference statuses had been counted separately in a simulation test. The underlying two-plus-two count stays asserted, while its public reading combines into four. The heading now also fits a single displayed status.
- The threshold and arm-count tests used assumptions about old public labels. The fitted retarget did not lose any findings. The effective cluster count, floor and coefficient counts are checked directly.
- Outside scope as requested, ParametricGFormula still reads the numerator before attaching an unresolved tilt in either order with a policy. See evidence/join-repair/policy.py and policy.txt.

## Findings and decisions

The five single-name optimal-rule retargets preserved the source findings, assumptions, interval and internal support. A fixed comparator or the natural course has no learned-rule theory gap. The test checks that distinction in the sweep frame and checks the retarget directly. The forest method prefixes were correct. When several methods share a caution the fourth name falls under “and 1 more”. Each method is also tested separately.

A method table before fitting has no interval to mark. Its punctuation failure involved an em dash. The summary contract now checks the dagger against each exported finding and still checks both limits. The former width exemptions were removed. Readers retain numeric checks after stripping the dagger. The vocabulary exception is confined to the two approved targeting sentences.

The plot and summary tests now read the findings where the measurements appear. The design-width tests keep internal scope checks, verify the public same-rows message per interval type and carry both independent band assumptions. The bootstrap code cell is a joined string including the empty string. Only the counts and assumptions cells are JSON. The internal bootstrap mutation still fails when the hidden status is corrupted. The adaptive nuisance tests suppress sparse-arm findings by fixture, so they check overlap counts and distinguish in-sample reuse from stacked fits.

## Changed code

- tests/studies/evidence/properties.py:1013 and tests/unit/test_caution_counts.py:69 correct the constructor and guard reporting fields in study and auxiliary scripts.
- src/cleverly/_summary/_render.py:475, _setup.py:976 and src/cleverly/_cautions.py:313 handle multiline notes, question headings and the public treatment-group name.
- src/cleverly/inference/results.py:1937, src/cleverly/_summary/_estimates.py:662 and _continuous_survival.py:61 preserve the annotations described above.
- src/cleverly/plotting/_curves.py:2675 and _targeting.py:318 restore the two plot warnings.

The scan included study, diagnostics, canonical text, scripts, documentation and noxfile.py. No tests/r directory was present. Historical references, internal support readers and the private study record called support_label remain. No registered study was run. No thresholds, reference distributions, counts or interval formulas were edited.

The extra sensitivity and DR-TMLE tests still expected a retired label. Their public reason and guarded-interval warning are now checked fully. The affected simulation, sensitivity and measured-target tests retain their verdict, scope, count, save/load and replay assertions. The withheld targeting note now points to the exported assumptions column. The note coverage and HTML allow-list checks themselves are unchanged.

## Verification

- Compared only failing additional cases with mainline bbd08db410. The adaptive plots, continuous-time bootstrap and sensitivity-limit cases, DR-TMLE replay, mixed statuses, note coverage, draw and method columns, learned-rule and measured-target cases passed on mainline. Missing study artifacts were excluded from that comparison.
- The original workspace was unavailable after disconnection. The pinned lean checkouts and locked environment were reconstructed, and comparison scripts were rebuilt in evidence/join-repair.
- The reader search matched 650 files. The 150-file limit was applied. selected.txt lists modules used in the checks, including targeted subsets. remaining.txt lists the other 500. This does not establish a pass count for the entire original 10,477-test run.
- Checks excluded the three named study-key groups and six specified missingness-tilt cases. There were no new studies or requests for study data.

### Test runs

The test lists, command scripts and comparison output are in evidence/join-repair. Counts below overlap where the same failing case was run again.

- Withheld study checks and the first schema guard passed 79 checks. The evidence-framework test compares each field of the column-built summary with its per-record construction.
- All 4,032 summary contract cases passed. The later combined run passed 4,150, with one old method-table schema failure corrected and rerun separately. The nine missing note codes were resolved without changing the coverage test.
- The focused run had 1,115 passes and 48 failures. One needs ltmle/replicates.parquet. The other 47 were included in the regression run.
- The additional plot and summary modules passed 2,206 cases. The one failure was the note-code coverage check. The 24-file batch passed 1,897 cases. Its two adaptive assertions and draw schema were corrected. Its committed-band identity test stopped at the absent adaptive_iptw/property-replicates.parquet.
- The first additional reader selection passed 185 cases. Its three failures were the DR-TMLE warning and mixed statuses. The next passed 135. It found the learned-rule and G15 reporting cases. A cluster bootstrap case needs few_cluster_floor_tmle/property-replicates.parquet. The adjacent G15 figure test was also checked on mainline and repaired.
- The static tier passed 12,468 cases and skipped one. The two red-cell ledger tests both require continuous_time_longitudinal/longitudinal-rows.csv.gz. No missing data were fetched.
- The final sweep tried 253 kinds with 21 refusals. It checked 1,380 displays and exports, 701 shown estimates and 922 readings. There were no missing readings and no retired public labels. All 32 matches were experimental codes in frames for rule values or contrasts, adaptive TMLE or the continuous-time bootstrap. The sweep compared each marked estimate's own summary with its grouped sentences. It did not regenerate every plot or assessment.
- The 14-case replay on c3d7e472 and the join covered 54 shown estimates and one refusal. Both outputs were byte-identical. It included numeric frame columns where available, estimates, variances, influence curves, inference, internal support, interval limits, bootstrap summaries and joint limits. This was a small replay only.
- The final regression list passed all 63 cases. The list includes the nominally supported bootstrap mutation, exact draw records, public method columns, single-name retargets, the field-for-field cell summary, live note coverage and the separate learned-rule and comparator tests.
- All 1,034 tests in the eleven complete plotting and reporting modules passed with 76 warnings. Ruff checks and formatting passed on the final tree. Mypy passed for 422 files. The exact last lines and the five tests needing missing data are in evidence/join-repair/results.txt.

## Delivery

Local commit f27a859c62 changes 44 files against b43614473. The binary diff is 74,755 bytes with SHA-256 91b30dd6093076865f39b500c0d890a02be92c2b1969fdb4e3a9d25ec1889371. It is byte-identical before and after the local commit.
