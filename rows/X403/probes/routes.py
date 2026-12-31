"""Conservative reader index, including unrelated repeat counts, tests and indirect reads."""
from pathlib import Path
import re
root=Path("tmle")
find=re.compile(r"""\.(?:repeats|node_fits?|replaced_support|replaced_components)\b|["'](?:repeats|node_fits?)["']|\b(?:draw|repeat|draws\[[^]]+\])\.(?:estimates|inference)\b|\b(?:RepeatFit|LongitudinalRepeat|NodeFits|TMLEResult|LongitudinalResult)\(""")
with Path(__file__).with_name("routes.txt").open("w",encoding="utf8",newline="\n") as out:
    for folder in ("src","tests","docs","scripts"):
        for p in sorted((root/folder).rglob("*")):
            if p.suffix not in (".py",".md",".ipynb") or "canonical" in p.parts and p.suffix!=".py":
                continue
            with p.open(encoding="utf8") as f:
                hits=[str(i) for i,l in enumerate(f,1) if find.search(l)]
            if hits:
                print(p.relative_to(root).as_posix()+":"+",".join(hits),file=out)
