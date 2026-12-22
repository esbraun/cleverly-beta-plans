# Implementation review 3: X302 on main after X151

2026-12-22, fresh-context review of X302 applied on cleverly-tmle `4940e26bc`. No blocker, 1 major,
4 minor, 2 nits. No estimate, variance, status, label or threshold changes.

| # | finding | answer |
| --- | --- | --- |
| major | the collaborative-tmle tutorial still printed the old note | executed again |
| minor 1 | msm-projections prose referred to the old note's widening | rewritten |
| minor 2 | a longitudinal jackknife or replicate fit read "no correction for the leverage" | reads its own-variance sentence |
| minor 3 | no test covered the replay's no-count wiring | the test now calls the replay |
| minor 4 | the status table in `inference.md` promised a corrected interval in every case | corrected |
| nit | two sentences lost "no validation study supports it there" | restored |
| nit | a Riesz band repeats the no-count sentence | left, as in review 1 (F8) |
