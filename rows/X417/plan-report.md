# X417 — Close the row

**Keep S3.** BASE missed 45 rows and showed an interval, but the mixed screen found **0 disputes in 200 ordinary fits**. These were variations on one panel, not a prevalence survey.

**Rule.** Keep X385’s pooled and separate checks. Document that near the rounding threshold a change of order or units can change the interval decision. Advise users to check outcomes within treatment levels and groups even when an interval appears.

**User impact and evidence.** The proposed sentence is in decision.md. No runtime change. At 5.025851 the experimental interval [4.689625, 5.361250] comes with a warning about the second term only. Correcting the first mask alone withholds that interval. Exact cancellation in the balanced case requires excluding 46 rows. At 5.025861 joining the groups hides a constant subset and restores [4.689639, 5.361259]. Even multiplying a column by seven can reverse the exact comparison on rounded inputs.

**Should a full solve replace the pivot rule?** No. It fixes the missed loading but leaves the block decision open. I found no few-line repair meeting all five conditions. I stopped at step 2, with no plan or label work. X413’s coefficient counts stay separate.

**Studies and limits.** No changed executable behavior, no reruns or new studies, 0 study CPU-hours. The mixed check took 18.46 CPU-seconds and the rational check 16.35. I did not count absent canonical rows, measure production memory or run a coverage study. The pinned plans tree lacks the X396 plan. I used its branch log and the X385 merge reading. Exact order guarantees apply to the diagnostic, not BASE.

## Commands and last lines

- Start `date -u` → Fri Jan  1 22:32:38 UTC 2027
- Sites reached through Git and locked package installation were GitHub and PyPI, including its package files.
- `git clone --filter=blob:none --no-checkout` for each requested repository → Cloning into 'tmle'... / Cloning into 'plans'...
- `git sparse-checkout set --no-cone --stdin` with the requested patterns, then `git checkout --detach` → HEAD is now at ce2f794c4 / 8a9c84e84.
- `uv sync --project tmle --python 3.13 --locked --extra dev --no-install-project` → + wcwidth==0.9.4. Verified the checkout import.
- `python probes/repro.py` → joined 5.0258607520503595 influence_curve (4.68963852768956, 5.36125851549347)
- `python probes/ordinary.py` → 40 per family, 20 with a withheld term, 0 disputed in each.
- `python probes/exact.py` → zero slope, joined, no positive-slope solve
- End `date -u` → Fri Jan  1 22:37:46 UTC 2027

