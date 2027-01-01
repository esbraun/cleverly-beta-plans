"""Search the worktrees before reserving the three proposed roots."""
from pathlib import Path
import subprocess

roots=(41327143,41386259,41391367)
pattern="|".join("_?".join(str(root)) for root in roots)
for repo in ("tmle","plans"):
    tree=Path(__file__).resolve().parents[5]/repo
    paths=["."]
    options=["--hidden","--glob","!.git/**"]
    if repo=="plans":
        for path in ["seed_search.*","runner-brief*.md","build-report-2.md"]:
            folder="rows/X413/evidence/build/" if path.startswith("seed") else "rows/X413/"
            options+=["--glob","!"+folder+path]
    else:
        options+=["--glob","!tests/studies/caution_counts.py"]
    if repo=="tmle":
        options+=["--glob","!tests/canonical/**"]
    run=subprocess.run(["rg","-l",*options,pattern,*paths],cwd=tree,capture_output=True,text=True)
    print(repo,roots,"matches",run.stdout.splitlines(),"status",run.returncode)
    assert run.returncode==1,run.stderr
    if repo=="tmle":
        import re
        names=subprocess.check_output(["git","ls-files","--","tests/canonical/*/manifest.json"],cwd=tree,text=True).splitlines()
        held=[p for p in names if (tree/p).exists()]
        print("specific manifest paths",len(names),"present",len(held))
        assert not any(re.search(pattern,(tree/p).read_text(encoding="utf-8")) for p in held)
