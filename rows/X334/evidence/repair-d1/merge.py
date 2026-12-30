"""Run in tmle during the uncommitted merge. Read only the specified paths."""
import csv
from pathlib import Path
import subprocess

paths = ["src","docs","tests/tiers.py","tests/studies/evidence/asymmetric_audit.py",
         "tests/unit","tests/canonical/clause-bindings.csv","tests/canonical/recorded-before.md"]
def diff(ref, option, *files):
    return subprocess.check_output(["git","diff",option,"3447345d2c",ref,"--",*files]).decode().splitlines()

refs = ("HEAD","MERGE_HEAD")
files = set.intersection(*(set(diff(ref,"--name-only",*paths)) for ref in refs))
with Path(__file__).with_name("merge.csv").open("w",newline="") as output:
    writer = csv.writer(output,lineterminator="\n")
    writer.writerow(["path","branch_added_lines","main_added_lines","markers_remaining"])
    for path in sorted(files):
        lines=Path(path).read_text().splitlines()
        counts=[sum(l.startswith("+") and not l.startswith("+++") for l in diff(ref,"-U0",path)) for ref in refs]
        writer.writerow([path,*counts,sum(l.startswith(("<<<<<<< ",">>>>>>> ")) for l in lines)])
