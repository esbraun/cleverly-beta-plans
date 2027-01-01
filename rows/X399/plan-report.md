# X399 — Ready for independent review

**Pending Google study** — runner-brief-tilt.md, 0.615 CPU-hours. Release depends on the coverage and control gates in section 5. No study launched.

**Rule** — Keep the tilted estimates and both existing solves. For each arm take the larger of the slope and endpoint movements before subtracting residual credit. Use that variance in each split and remove the 10% withholding test.

**User impact** — S3. At gamma 2, BASE showed PAR 0.093475 and PAF 0.573678 with missing limits and a few-responder explanation. The prototype returned [0.047394, 0.140455] and [0.420439, 0.717994], respectively targeted and targeted_descriptive. In three ordinary designs, 0, 1 and 18 of 100 fits lost at least one interval as expected subgroup responders fell from 40 to 10 to 5.

**Evidence and limits** — The slope alone missed both truths. Substituting the true opposite risk rescued PAR but missed PAF by 0.0031. The proposed maximum covered both on this witness. Empty cells, fitted risk 0.5 despite unanimous responses, and repeated splits were the hardest cases. Use the observed endpoint and retain the fitted slope. Keep mixed responses outside the inversion and test PAF separately because its ratio still uses a derivative.

**Studies** — Keep both historical records and replace the old shown-only comparison with a fresh declaration. Of 77,200 candidate readings, 832 were withheld in one committed summary and one in a documented refit of the other study. Missing individual rows prevent an exact movement count. The linked X352 evidence was unavailable. I checked branch logs and plans, without building the open branches. No library edits, commit or push.

## Commands and last results

- Start `date -u` — Fri Jan  1 18:26:57 UTC 2027
- Sites used were GitHub for the two requested repositories and the Python package index and its file hosting for locked dependencies.
- `git clone --filter=blob:none --no-checkout` for each repository, sparse checkout as requested, then `git rev-parse HEAD` — ab7b9df6ae9d323ca24831803b1a2ad1e06a211b and c0033762af8be4a051284bddd2967cfa9b2ed17f
- `uv sync --project tmle --python 3.13 --locked --extra dev --no-install-project` — status 0. Verified cleverly.__file__ in checkout src.
- `python probes/repro.py` — both few_responders, OutcomeTailWarning and PositivityWarning, summary ends “higher.”
- `python probes/frequency.py` — 0.1, 100 fits, 18 affected, 8.3 CPU seconds
- `python probes/repair.py` — PAF 0.573678 0.073171 0.420439 0.717994 targeted_descriptive
- `python probes/oracle.py` — true moves 0.038577610966833875 0.13369460118353133
- `python probes/attack.py` — reversed PAF 0.573678 0.073171 0.420439 0.717994 targeted_descriptive
- `python probes/count.py` from the parent of both checkouts using the row script — property-replicates.parquet False
- `python probes/study.py smoke` — 3724 0.9999999317273459 0.9999999972568223
- End `date -u` — Fri Jan  1 18:36:06 UTC 2027

