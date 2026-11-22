"""Finish the learned-rule-ep-declared declared run's publish step at HEAD 9bd7aa90.

The run fitted every replicate and then stopped in write_manifest because the study module
defines no CONFIGURATION.  This wrapper sets that attribute in memory, to the dictionary in
configuration.py beside it (the text the registration commit adds to the module), and runs the
declared run's own entry point unchanged.  The tree stays clean and HEAD stays 9bd7aa90, so the
resume key is the run's and every checkpoint is reused.  run.log records this wrapper's argv.

Run from the repository root:
    .venv/bin/python <path>/publish.py --output /tmp/lred-run-2 --jobs $J
"""

import runpy
import sys
from pathlib import Path

sys.path.insert(0, str(Path.cwd()))
namespace: dict = {}
exec((Path(__file__).with_name("configuration.py")).read_text(encoding="utf-8"), namespace)

import tests.studies.learned_rule_ep_declared as study  # noqa: E402

assert not hasattr(study, "CONFIGURATION"), "the module already defines CONFIGURATION"
study.CONFIGURATION = namespace["CONFIGURATION"]
sys.argv = ["tests.canonical.learned_rule_ep_declared.regenerate", *sys.argv[1:]]
runpy.run_module(
    "tests.canonical.learned_rule_ep_declared.regenerate", run_name="__main__", alter_sys=True
)
