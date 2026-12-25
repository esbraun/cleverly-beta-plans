# X340: answers to plan review 8

Plan rev 10 answers [plan-review-8.md](plan-review-8.md). The review asks for no further review. Code: cleverly-tmle branch `claude/project-thread-qairtg`.

| finding | answer |
| --- | --- |
| 1, major: the stop rule does not say which estimates it reads | **Fixed.** Section 2a counts draws, not cells, and reads only an estimate that a gate checks as a claim. It names the three cases that this leaves out. `SDR` was read at C1 on 1,000 declared draws instead of being taken as `LTMLE`: .041 (lower limit .030) and .028, so the row goes on |
| 2, minor: `learner-assessment-longitudinal` missing | **Fixed.** It is in the table of section 5a, and its module reads the plug-in numbers. The table is compared with `results.md` when the second census pass ends |
| 3, minor: the digest leaves out the learners | **Fixed.** `tests/discrete_law_hazard_time_varying.py` is in the digest |
| 4, minor: no decision for a cell in which every fit raises | **Fixed.** Such a cell gets the decision "design review". Tested |
| 5, nit: the share of discordant pairs | **Fixed.** The design test takes .02 and says where it comes from |
| 6, nit: `rows.parquet` names no stream | **Fixed.** The rows carry the stream and the digest |
| 7, nit: draws of D1 | The comment is corrected. The probability is 1.000 either way |
