import json
import subprocess
import sys
import tempfile
from pathlib import Path

check = Path(__file__).with_name("check.py")
with tempfile.TemporaryDirectory() as tmp:
    p = Path(tmp, "docs/examples/test.ipynb")
    p.parent.mkdir(parents=True)
    for expression in (
        "estimate.support.label",
        'frame["support"]',
        'row["bootstrap_support"]',
        'row["support_reason"]',
        'row["support_evidence"]',
        'row["support_limits"]',
        "curve.status",
    ):
        for source in (expression, "estimate.cautions"):
            p.write_text(
                json.dumps(
                    {"cells": [{"cell_type": "code", "source": [source], "id": "test"}]}
                )
            )
            result = subprocess.run(
                [sys.executable, str(check), tmp], capture_output=True, check=False
            )
            assert result.returncode == int(source == expression)
        print(expression, "detected, removed, clean")
