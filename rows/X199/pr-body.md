X199 checks that treatment variation identifies the declared blip contrasts under either binary coding. Start with `src/cleverly/longitudinal/structural.py`. The estimator keeps the supplied columns for fitting and reporting.

The original 4,000-row example now refuses both codings at zero and three untreated observations in the subgroup. With 200, both give slope 0.572939 and SE 0.083805. These checks test the support decision and coefficient mapping. They do not measure coverage.

The shared structural test module adds regression cases for support, training splits, weighted information, products and mapped estimates. The evidence checks in test_method_evidence.py, test_property_loops.py and the property_failures.py helper now read Python sources as UTF-8. The default Windows codec failed on variable_importance_law.py. The same files, AST rules, thresholds and exemptions remain in force.

The evidence review covers structural nested means and repeated splits, SNMM cell floor and few folds, blip projection and longitudinal refuter calibration. The registered laws use the original indicator designs, intercepts or unchanged continuous paths. We checked the additional training-span and floor decisions with a deterministic audit of 1,173,104 declared draws, including 1,060,804 reconstructed inputs and 112,300 covered by design. All of these studies are unaffected on their declared inputs. No study falls in the rerun or recorded-before categories. This check excludes historical sizing summaries without draw keys. No artifact changed.

The 185 structural estimator checks, 50 support checks, lint, formatting, mypy, prose, Sphinx build, package metadata, archive and clean-install checks passed. A fresh run of the four structural mutation modules passed all 269 tests after concurrent source edits invalidated line numbers in an earlier run.

Windows fast suite (`pytest -q -n auto --dist loadgroup`, four workers) recorded 81,174 passes, 2,826 skips and 11 expected failures. Two source checks failed on the native encoding and passed after the UTF-8 fix. Temporary worker directories disappeared during the run. All 576 affected node IDs ran again with a private base directory, with 575 passes and one platform skip for sysconf.

Docs-waiver: docs/technical-reference/index.md: The structural row already lists the 21 paired comparisons and both reporting studies. The support checks change no reference, comparator result or study link in this index.
