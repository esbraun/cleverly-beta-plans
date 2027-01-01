# X419 — Ready for review

**Rule.** Check the raw fitted probability of ATT or ATC group membership on positive-weight rows in each independently targeted or evaluated cell. If every probability is zero, record a specific positivity warning naming the group and cell. Keep the estimate, interval, labels and existing warnings.

**User impact.** The warning explains possible bias and recommends checking predictions and refitting. Keep S3. The default averages over observed members, so the fitted zero affects targeting odds without making the group empty.

**Evidence.** Both zero fits triggered the prototype and neither true-probability fit did. For truth 0.10848, ATT moved from 0.24310 to 0.16236 with true probabilities and ATC from 0.02743 to 0.12665. This checks detection only.

**Hardest inputs.** A 0.7 prediction on a weightless row concealed zero mass, pooling concealed a zero cell beside mass 0.2, and 1e-300 times 1e-40 rounded to zero.

**Studies.** No numerical changes or reruns across 253 registrations. Study budget 0 CPU-hours. Frequency smoke 0.00432 CPU-hours.

**Open questions.** I recommend warning over withholding. Withholding would remove 1 of 526 shown tree intervals at n=100. Check separate splits and strata, leave ordinary pooled folds together, and leave mean and ATE warnings unchanged.

**Limits.** Missing replicate files prevent counting warnings per registered draw. I read branch histories and planning material, but could not inspect unmaterialized branch code or the linked X412 review offline. The first shell was lost during checkout and I resumed in a replacement shell. No library edits, commit or push.

## Commands and last results

- `date -u` at start — Fri Jan  1 18:20:07 UTC 2027
- `git clone --filter=blob:none --no-checkout` for both repositories, then `git sparse-checkout set --no-cone --stdin` and `git checkout --detach` — HEAD at ab7b9df6a and c0033762a.
- `uv sync --project tmle --python 3.13 --locked --extra dev --no-install-project` — final package wcwidth==0.9.4, 116 installed.
- `python -c 'import cleverly; print(cleverly.__file__)'` — tmle/src/cleverly/__init__.py.
- `python probes/check.py` — 15.544012606000003 CPU seconds.
- `python probes/mass.py` — 108.65900420908098 False 0.126650842516669 (0.018764845092013246, 0.23453683994132474)
- `python probes/attack.py` — DataError on the all-zero binary outcome.
- `python probes/studies.py` — 208 matching rows, no warning fields, 13 studies.
- `git status --short -uall` — five new row files, last probes/studies.py.
- Sites reached were GitHub for the two specified repositories and PyPI package distribution.
- `date -u` at end — Fri Jan  1 18:37:43 UTC 2027

