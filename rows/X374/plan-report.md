# X374 — Ready for review

**Ordinary priority.** A whole five-fold public fit reproduced the fault. No Google job is pending.

**Rule.** For a bounded user-coded projection with `iterate="best"`, keep the entire state that passed the stopping test. If none passed, keep the earliest minimum of the existing norm. Preserve the root check and every other solver.

**User impact.** The example changes msm[c] from 0.278921 [0.165321, 0.392521] to 0.270329 [0.147824, 0.392833]. The false convergence warning disappears. The experimental label stays. Default fits are unaffected.

**Evidence.** Independent covariance calculations give 5.298390 then 0.962971 against a limit of 1. All three estimates and intervals match the passing prefix. Six tree settings each showed 0/100 reversals. A shifted pilot gave 24/100 with scaled_var. These frequencies depend on the design.

**Hardest inputs.** Clusters changed 1.117070 to 0.466768. Relative stopping recovered step 32 from 31. A failed four-step walk correctly retained step 3.

**Studies.** Zero of 253 registered studies affected by configuration. No rerun or new study, 0 CPU-hours. The frequency checks used 0.032 CPU-hours.

**Open question.** Extend to Newton? I recommend keeping the narrow exception. A constructed raw Newton example also reverses the ranking, but BASE explicitly tests that behavior on raw bounded walks. I found no whole free-basis Newton example.

**Limits.** The lean checkout prevented a replicate-level count. I checked branch histories and plans, not merged behavior. I tested the selection rule in memory. Coverage, the full integration matrix and independent review remain unverified. No library edits, commit or push.

## Commands and last results

- Start `date -u` — Fri Jan  1 18:32:03 UTC 2027
- `git clone --filter=blob:none --no-checkout` for both repositories, sparse checkout and `git rev-parse HEAD` — ab7b9df6ae9d323ca24831803b1a2ad1e06a211b and c0033762af8be4a051284bddd2967cfa9b2ed17f.
- `uv sync --project tmle --python 3.13 --locked --extra dev --no-install-project` — wcwidth==0.9.4. Verified cleverly.__file__ in checkout source.
- `PYTHONPATH=tmle/src:tmle` with the synced interpreter and one numerical thread. Run each probe from the parent of both checkouts.
- `python plans/rows/X374/probes/fit.py` — sample_size last passed at 0.259334, no warnings.
- `count.py` batches run separately before consolidation — external relative 0 changed, 0 solved, 14.402 CPU seconds.
- `check.py` — oracle [5.298390255278456, 0.9629714185001933].
- `newton.py` — 1.111111 versus 0.888889.
- `attack.py` — relative with three bootstrap draws, 32 of 32 converged.
- `studies.py` — 253 studies, 430648 rows, 0 best mentions, 913 absent file entries.
- Sites used for cloning and locked dependencies were GitHub and the Python package index. No separate web lookup.
- End `date -u` — Fri Jan  1 18:45:29 UTC 2027
