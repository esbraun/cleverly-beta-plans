# X435: six tests draw a registered key

Found on 2027-01-02 by the build of [X426](../X426/plan.md). `tests/unit/test_missingness_tilt_targeted.py` calls `study.draw_scenario(study.IN_SAMPLE, 1000, 0)`, in `_study_fit` and in one test directly. That is replicate 0 of the registered study `missingness_tilt_inference`. Six tests use it, in CI as well.

**Severity.** S4. The study's recorded result does not rest on these tests.

**The work.** Draw the same law from a key outside the study, and check that each test still meets the case it was written for.
