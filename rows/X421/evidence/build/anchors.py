"""Run from the library root with plan.md as argument."""
import re,sys,subprocess
from pathlib import Path
paths = [p for root in ('docs','src','tests/unit','tests/studies') for p in Path(root).rglob('*') if p.is_file()]
changed = subprocess.check_output(['git','diff','--name-only','ab7b9df6','HEAD','--','src','docs','tests/unit','tests/studies'], text=True).splitlines()
for name,nums in re.findall(r'([\w./-]+\.(?:py|md)):(\d+(?:[–,]\d+)*)',Path(sys.argv[1]).read_text()):
    matches=[p for p in paths if str(p).endswith('/'+name) or str(p)==name]
    for p in matches:
        lines=p.read_text().splitlines()
        for n in map(int,re.split('[–,]',nums)):
            if n>len(lines): continue
            print(p,n,'changed' if str(p) in changed else 'same',lines[n-1].strip()[:115])
