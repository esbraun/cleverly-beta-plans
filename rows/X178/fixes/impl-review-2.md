# X178 implementation review 2 (2026-12-07)

Fresh Opus medium review of the fix branch after the review-1 response.

Verdict: approve with changes. Library code correct; F2 and F3 statistics confirmed (the c-ladder
test shows the same verdicts at outcome scales 1e-5, 1 and 1e5; the E-value refit row branches on
`refits_reduced_regressions`). I1, I2, I3, I5-I8, I10, I12, I13 resolved; I9 partly (the copy
timing is a synthetic 32 MB payload, now said so in the PR body).

| finding | severity | response |
| --- | --- | --- |
| M1: `same_answer` and `_from_cache` pass when a seeded call is recomputed instead of read from the cache | major | Fixed. `tests/unit/_cache_answers.py` gains `cache_lookups` and `from_cache`, which watch `_cache_key` and require a hit. Every weak site uses them; the reviewer's mutation (refute and simulated-confounding keys refused) now fails all six serialization round-trip tests. |
| PR body: "each still checks one filed answer" was false for most sites; count mismatch | major | Fixed in the PR body. |
| m1: `_detached` skipped object arrays, so a learner held in one would be copied | minor | Fixed: object arrays are walked; test `test_a_learner_in_an_object_array_is_shared_and_the_array_copied`. `_payload_nbytes` has the same latent gap (pre-existing, byte count only); left. |
| m2: the walk does not follow `__getstate__` | minor | Comment added at the deepcopy. |
| m3: PR body said frames are shared | minor | Corrected: report frames and arrays are copied; results, learners and `CausalData` are shared. |
| m4: keys-test module docstring still says `repr` | nit | Left: the file stays as on main. |
