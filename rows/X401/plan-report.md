# X401 — ready for independent review

**S2, Rev 1.** Keep the estimate and withhold the interval only for an SDR or IPSI working-model coefficient that reads a zero regression node among positive-weight followers. Name the plan and visit. Keep the other intervals, earlier varying targets and the existing LTMLE refusal.

**Cost.** All 17 SDR and 16 IPSI differences lost per 200 ordinary panels covered truth. Their missing variance shares were about 2%. On the harder law the share was 70%, yet the fitted diagnostic read zero in all 105 exposed panels. Only 29 covered, rising to 87 with the true final variance added. I found no safe exemption based on that diagnostic, subgroup dilution or small policy weights. X385's numerical zero tolerance remains a limitation.

**Checks.** The in-memory status trial preserved estimates and diagnostic SEs across seven fits. The new reporting fields and X413 integration await implementation. No registered reruns or new study recommended, 0 study CPU-hours. The lean checkout prevents counting individual registered draws. No library edits, commit or push.

- Start `date -u` → Fri Jan  1 22:46:00 UTC 2027
- `git clone --filter=blob:none --no-checkout`, sparse checkout and detached checkout → ce2f794c4 and d42ada332
- `uv sync --project tmle --python 3.13 --locked --extra dev --no-install-project` → + wcwidth==0.9.4, verified cleverly.__file__ in the checkout
- `python probes/loss.py` → CPU 13.454130379
- `python probes/routes.py` → 6 IPSI 2 243 0.0 0.0 0.0 (2,) constant_node_plugin
- `python probes/studies.py` → 253 registrations, 4,260 primary and 421,129 property rows, 21 terminal cells
- `git diff --check` → clean. Sites used were GitHub for the two repositories and the Python package index for locked dependencies.
- End `date -u` → Fri Jan  1 22:56:24 UTC 2027

