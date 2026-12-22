Merge after fixes (none required for this upkeep diff).

Blockers 0, majors 0, minors 0, nits 0.

## Verified, no finding

Reviewed audit/x199 `6eedadca783..34c16f2e5e6` against plan rev 2 and the bugs-first rule. The two Windows tracebacks at x199-fast.log lines 38940–38985 both stop at byte 235. Independent strict decoding of all 759 Python files under tests/studies succeeded with UTF-8. Only variable_importance_law.py failed cp1252, at that offset.

- property_failures.py line 4261 reads imported modules. variable_importance_properties imports the affected law, so traversal fails before completing the writer set.
- test_method_evidence.py line 6271 scans all top-level study files independently. The same law is in that glob. Fixing traversal alone would expose this second failure in the same test.
- test_property_loops.py line 238 reads the same law in its recursive scan before walking the AST. It needs its own explicit decoding.

All three reads stay strict. The diff preserves discovery, parsing, traversal, assertions, thresholds, floors and exception sets. No skip, accepted red cell or exemption was added. Only source inspection changed. The estimator, registered evidence, study inputs and outputs, and user documentation remain untouched.

No other default-encoding source read remains on these study scans. Other direct AST reads using read_text() in tests/unit target distinct files in test_bases.py line 37, test_learner_assessment_dose.py line 631 and test_planned_fits_parity.py line 113. None reads this law. The remaining default reads in the three touched files load workflow or manifest data.

Static review and decoding check only. No test or study rerun.

## Findings

None.
