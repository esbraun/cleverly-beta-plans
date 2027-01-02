# X387 rev 2 — ready for review

**Pending on Google** — level_means, 16,032 draws plus 32 parent comparisons, projected 0.23 CPU-hours. No registered draws, build, commit or push. All three majors and four minors adopted. One independent reading of the amendment remains. Build only after X385 merges.

**M1.** Use the follower count to bound the missing risk and add the resulting shift to the ordinary margin. At 10,000 people mean width fell from .96544 to .01686. Four-follower coverage mass reached .99173 before the plan-mass safeguard. This assumes comparable missing risks for unscored people when using that safeguard. It gives no conditional coverage guarantee.

**M2.** Include earlier treatment and retention in the last level's plan mass. The wrong-treatment fit covered 113/130 under rev 1, 119/130 with the score limit alone and 130/130 with both.

**M3.** Six conditional cells now check coverage alongside ordinary intervals. The half-treated cell also checks width. Two independent controls test omitted plan mass and omitted widening. The 32-draw cell checks unchanged results. Designed joint pass probability is at least .98114 under the specified assumptions.

**Minors.** Document fixed fit-alpha SE and refitting for another follower limit. Replace expected values and add the three mutations. Give the diagnostic cap its own commit and release line. No open question remains.

**Scope and limits.** The example keeps .416767 and gains [.368968,.466183]. X385 pairs stay unchanged. X431 owns all-event levels on event curves. The review reports .78 coverage in rare_mid. I did not rerun that separate study or verify future integration, parent equality or omitted canonical rows.

## Commands and last results

- date -u — Fri Jan 1 23:28:25 UTC 2027
- git clone --filter=blob:none --no-checkout, named fetches and sparse checkouts — library ce2f794c4, plan ac96e61eb, review 8b3e6ca0d
- uv sync --project tmle --python 3.13 --locked --extra dev --no-install-project — wcwidth==0.9.4, source import verified
- python limit.py — censored P .132638, upper limit .387990 to .522811
- Serial calls to large.big, attack2.run and oracle.cell — 82 large hits, 130 two-visit hits, integrated mass .999234
- Serial attack.sample with limit.trial — last law 48/48, summed width 15.74672
- python study.py size — joint .9811490585
- python study.py time — last cell .074536 CPU-seconds per fit
- python -m py_compile and git diff --check — clean
- Sites reached were github.com for the two repositories and the Python package index with files.pythonhosted.org for locked packages.
- date -u — Fri Jan  1 23:35:33 UTC 2027

