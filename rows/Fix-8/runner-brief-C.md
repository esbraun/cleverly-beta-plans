# Fix-8 runner brief: option-patience (Part C)

PRIORITY: fix study.

Follow `rows/Fix-8/runner-brief.md` for the rules, the environment, the keepalive, the steps before
and after a study, resume and the report, with these differences:

- Declaration commit: `c4e89da` on `claude/project-thread-vd8dst` (or a later commit on that branch
  that only adds registration or results files from the row thread; the run guard needs a clean
  tree with HEAD equal to its pushed upstream).
- Set `PYTHONPATH=.` (repo root) as well as the thread variables; `regenerate.py` imports `tests`.
- One study:

| study | command | budget (4 vCPU) |
| --- | --- | --- |
| `option-patience` | `PYTHONPATH=. .venv/bin/python tests/canonical/option_patience/regenerate.py --output $OUT --jobs $J` | about 6 CPU-h, about 1.5 to 2 h wall |

- Design test afterwards: `.venv/bin/python -m pytest -q tests/unit/test_option_patience_design.py`.
