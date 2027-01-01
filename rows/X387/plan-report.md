# X387 — ready for review

**Pending on Google** — level_means, 24,400 fits, 0.52 CPU-hours projected. No study keys drawn. The independent challenge comes before implementation.

**Rule.** Restore a binary rule mean only when one constant final treatment level is the sole obstacle and its residual coefficients are known. Add the larger of the quarter-variance ceiling and the squared full mass divided by the squared normal critical value, protecting the policy mass too at one visit. Keep X385 differences and ratios on their own coefficients and preserve all other vetoes.

**User effect.** The example keeps 0.416767 and gains [0.372029, 0.462919] with a sparse-data warning. Ordinary trigger probabilities range from 9% to 96% across the five designs. I recommend ordinary priority and accepting wide limits, even the 0.9655 average width when half are treated.

**Evidence.** On four equal followers, coverage mass rose from 0.622 to 0.984 versus 0.966 with the true risk correction. The first candidate reached only 0.911. Six heavy rows gave 70/70, the wrong treatment fit 48/48 and five folds 94/97. These checks do not establish conditional coverage.

**Open questions and limits.** Keep clusters, repeats and costs outside this exception. No confirmed rerun, but missing detailed rows prevent a definitive count. The closed X396 plan was absent, so I relied on merged code. I tested an in-memory prototype, not the future integration. No library edits, commits or pushes.

## Commands and last results

- date -u — Fri Jan 1 22:41:48 UTC 2027
- git clone --filter=blob:none --no-checkout for both repositories, git fetch origin codex/x385-ratios-pairs, sparse-checkout set --no-cone --stdin and checkout --detach — ce2f794c4 and 8a9c84e84
- uv sync --project tmle --python 3.13 --locked --extra dev --no-install-project — + wcwidth==0.9.4. Import resolved to the pinned source.
- python repro.py — 4 0.0900645241771808 28
- python -c 'from check import oracle; oracle(True); oracle()' — final widths by integrated mass 0.01157403 0.02434893
- python attack.py — last law 48/48, total width 14.52013111
- python edges.py — jackknife constant_node_plugin None
- python count.py from the library root with the script path supplied — 143 143 7
- python study.py size and python study.py time — final cell 0.0623591 CPU-seconds per fit
- python -m py_compile on all six scripts — clean
- Sites used were github.com for the two repositories and the Python package index and files.pythonhosted.org for locked dependencies. Git also fetched one small object during plans status.
- date -u — Fri Jan  1 22:53:16 UTC 2027

