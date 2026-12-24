# Implementation reviews 3 and 4: registration, licence at 95% and docs

Two fresh-context reviews (Opus 5.6, medium), 2026-12-24, on cleverly-tmle `07d563c5` and `15a5f9b8`.

| finding | severity | fix |
| --- | --- | --- |
| `test_method_evidence.py` named two families that the study does not have | blocker | renamed; the row-by-row check reads all 272 property rows |
| the `intermediate` row licenses limits at Z = 1, where 50 of 20,000 draws clear the arm-count floor and the lower 95% limit at strength .274 covers 38 of 50; the page denied it | major | licence kept, numbers and mechanism published on the page, and named in the printed sentence. All draws cover at .944 to .955. A simulation of the reviewer (not committed) reads .945 and .951 at n = 7,000, where the floor is cleared as a rule: the shortfall comes from selection on a data-dependent floor |
| S6's SE ratio was called the lowest of the study | minor | "of the gated property cells" |
| stale module docstring of `omitted_variable.py`; an overly broad summary of the Z = 1 shortfall; shift numbers not tested | minor | fixed |

No blocker or major is left. Findings 1, 3, 4, 7 and 8 of the Codex cross-review are fixed; 5 and 6 were nits.
