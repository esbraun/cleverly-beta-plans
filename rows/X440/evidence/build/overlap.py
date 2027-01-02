"""Read just the longitudinal estimator source on the neighboring branches."""

import ast
import subprocess


def functions(rev):
    src = subprocess.check_output(
        ["git", "show", rev + ":src/cleverly/longitudinal/estimator.py"]
    )
    root = ast.parse(src)
    return {
        node.name: ast.dump(node)
        for node in ast.walk(root)
        if isinstance(node, ast.FunctionDef)
        and node.name
        in {
            "_run_gformula",
            "_estimates",
            "_draw_status",
            "_fit_draw",
            "_follow_arms",
            "_regimen_record",
            "_parameter_status",
            "_support_of",
            "_trimmed_status",
            "_effective",
            "_cluster_reference",
            "_arms_read",
            "_admits_small",
            "_truncation_status",
            "_inference_status",
        }
    }


from pathlib import Path

refs = Path(__file__).with_name("revisions.txt").read_text().splitlines()
for row, branch in zip((413, 414, 436, 442), refs, strict=True):
    common = subprocess.check_output(
        ["git", "merge-base", "HEAD", branch], text=True
    ).strip()
    old = functions(common)
    new = functions(branch)
    print(
        row,
        common[:9],
        "changed or removed",
        sorted(k for k in old if old[k] != new.get(k)),
        flush=True,
    )
