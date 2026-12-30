"""Compare every failing ID and keep diagnostics separate from test counts."""
from pathlib import Path
import re
out=Path(__file__).parent
root=out.parents[4]
for base,build in [("bs02","ts04"),("br02","tr04"),("be03","te03")]:
    def failures(run):
        s=(root/"tmp"/(run+".log")).read_text(encoding="utf8")
        print(run,s.splitlines()[-1])
        return {line.split(" - ",1)[0] for line in s.splitlines() if line.startswith(("FAILED tests/","ERROR tests/"))}
    old,new=failures(base),failures(build)
    print("new failures or errors",sorted(new-old))
    print("cleared",sorted(old-new))
    assert new==old
    body=(root/"tmp"/(base+".log")).read_text(encoding="utf8")
    seen=set()
    for block in re.split(r"^\[gw\d+\] win32 .*?\n",body,flags=re.M)[1:]:
        block=block.split("=== short test summary")[0]
        found=re.search(r"tests[\\/]unit[\\/](test_\w+\.py):\d+: in (\w+)",block)
        if not found:continue
        file,fn=found.groups()
        if file=="test_ci_scope_sites.py":reason="Bash"
        elif file=="test_hazard_walk_blocks.py":reason="golden"
        elif "FileNotFoundError:" in block or "this lean checkout" in block or "property-replicates.parquet" in block and "exists()" in block:reason="missing data"
        else:reason="other"
        seen.add((reason,file,fn))
    lines=["| Diagnostic | Module under tests/unit | Function |","|---|---|---|"]
    for reason,file,fn in sorted(seen):
        lines.append(f"| {reason} | {file} | {fn} |")
        if reason=="other":print(file,fn)
    (out/(base+"-diagnostics.md")).write_text("\n".join(lines)+"\n",newline="\n")
print("All failure and error IDs agree.")

