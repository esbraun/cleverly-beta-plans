# X427 — Ready for review

No Google run is pending. Keep S2 and the public method.

**Rule in three sentences.** Finish each public replay once with the fit's leverage calculation at the requested settings. Use only the supplied split and its new fluctuations, retaining linearized replicate inference. Leave private draws raw for combination and let X413 supply the cautions.

**User impact.** Ordinary fits stay unchanged. Across 60 direct replays the point never moved, all intervals changed, 36 labels switched to supported and 24 lost a positivity warning. At 3% treated the raw interval was typically 17–18% narrower. The original cluster fixture made nine groups, with no change in 12 pairs. Exactly eight gave a median width ratio of .9982. These rates describe the tested designs.

**Evidence and hardest cases.** At true ATE .25 the manual variance .025361328 matched the prototype with known and fitted probabilities. A saved split returned .309456 against a .305929 median. BRR refit and linearized lower limits differed, 1.398062 versus 1.403178. X413 missed few_rows at 8 and 142.771 effective rows. The prototype restored both.

**Studies.** One descriptive change among 253 registrations, ctmle-derivative. Record it, no reruns or new study, 0 CPU-hours. The paired smoke took .109 CPU seconds.

**Open questions.** Keep the documented operation because the existing correction works. Promise single-split linearized inference only. Integrate after X413 and verify the final caution path.

**Limits.** X396's plan and X415's invariance test were absent. X396 code was already in BASE. Missing draw files prevent counting individual coverage flips. Eight fixtures refused at fit. External usage, final merged behavior and coverage were not measured. I stopped an unexpectedly large Git archive transfer and read changed source files individually. I cannot verify what the interrupted pack contained. No library edits, commit or push.

## Commands and last results

- Start, date -u — Fri Jan 1 21:10:05 UTC 2027
- git clone --filter=blob:none --no-checkout for both repositories, sparse-checkout set --no-cone --stdin and checkout — HEAD f53face3e and e347cb6f1
- git fetch origin codex/x413 — FETCH_HEAD be5b42774. git log and git show — X385 b3db01331, X396 b825d47a0
- uv sync --project tmle --python 3.13 --locked --extra dev --no-install-project — wcwidth==0.9.4. Import verified from the pinned source
- python check.py — eight clusters [0 12 0 0], .998183, 2.744 CPU seconds
- python replay.py — both intervals restored. python truth.py — .025361328, assertions passed
- python routes.py — 198 estimates, 27 stems. python edges.py — added ate_ipsi, override [.593718,1.410377] matched
- python caution.py on X413 — balanced few_rows 142.771 restored
- python census.py — paired SE .148209 to .163065. git status — eight new row files
- Sites used — GitHub for the two specified repositories and PyPI for locked packages
- End, date -u — Fri Jan  1 21:22:21 UTC 2027

