"""Run at the root of the joined tree. Read only named source and test directories."""
from pathlib import Path
import json,re,subprocess
out=Path(__file__).parent
def git(*args):
    return subprocess.check_output(["git",*args],text=True)
base,main=git("show","-s","--format=%P","HEAD^").split()
start=git("merge-base",base,main).strip()
for kind,old,new in [('main',start,main),('branch',start,base),('resolution',main,'HEAD')]:
    lines=[]
    for line in git('diff','-U0',old,new,'--','src','docs','tests/unit','tests/e2e').splitlines():
        if line.startswith('+++ '): path=line[6:]
        elif line.startswith('@@ '): i=int(re.search(r'\+(\d+)',line)[1])
        elif line.startswith('+') and path.endswith(('.py','.md','.rst')):
            if re.search(r'\.repeats\b|\brepeats=|["\x27]repeats["\x27]:',line) or (kind=='main' and re.search(r'experimental|supported|status|warning|withh|label|few_responders|one split|support\b|reason|evidence|descriptive|diagnostic',line,re.I)):
                lines.append(f"{path}:{i} {line[1:].strip()}")
            i+=1
    (out/(kind+'-audit.txt')).write_text('\n'.join(lines)+'\n')
for p in sorted(Path('docs/examples').glob('*.ipynb')):
    def outputs(content):
        return [c.get('outputs',[]) for c in json.loads(content)['cells']]
    frozen=outputs(p.read_text())
    assert frozen==outputs(git('show',base+':'+str(p)))
    print(p.stem,len([c for c in frozen if c]),len(re.findall(r'experimental|supported|support_reason|OutcomeTailWarning',str(frozen))))
