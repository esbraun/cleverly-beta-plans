"""Write compact portable output and identify regression files outside the local run."""
from pathlib import Path
import re
out=Path(__file__).parent
for label in ('static','static.base','core','guards','related','guards.base','related.base','core.base'):
    log=Path(label+'.log')
    if not log.exists(): continue
    text=log.read_text()
    summary=[line.replace(str(Path.cwd())+'/tmle/','').replace(str(Path.cwd())+'/base/','')
             for line in text.splitlines() if line.startswith(('FAILED ','ERROR ','SKIPPED ','E   FileNotFoundError:')) or re.match(r'^\d+(?:\.\d+s | (?:passed|failed|skipped))',line)]
    (out/(label+'.txt')).write_text('\n'.join(summary)+'\n')
    print(label,summary[-1:] or 'running')
runs=(out/'checks.sh').read_text()
names=set()
for line in runs.splitlines():
    if line.startswith('run_group '):
        names.update(line.split('{')[1].split('}')[0].split(','))
selection=(out/'selection.txt').read_text().splitlines()
rest=[line.split()[1] for line in selection if not line.startswith('static ') and Path(line.split()[1]).stem[5:] not in names]
(out/'remaining.txt').write_text('\n'.join(rest)+'\n')
print(len(names),'modules plus TestDerivedBootstrap,',len(rest),'deferred in full or part')
