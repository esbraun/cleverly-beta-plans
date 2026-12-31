"""From the library root, reduce the local run logs to portable evidence."""
from pathlib import Path
import csv,hashlib,re
b=Path(__file__).parent
def local(name):
    return Path('../scratch/'+name+'.txt').read_text(encoding='utf8').rstrip()
for name,log in [('adaptive-bootstrap','adaptive'),('adaptive','adaptive1'),('adaptive-known','adaptive3'),('budget','budget')]:
    (b/(name+'.txt')).write_text(local(log)+'\n',encoding='utf8',newline='\n')
def failures(name):
    return {re.sub('@[^@]*$','',line.split(' ',1)[1]) for line in local(name).splitlines() if line.startswith('FAILED tests/')}
lines=[]
for name in 'static1 staticbase near1 nearbase repair1 repair3 notebook2 late1 strong2 twophase1 ledger1 strong3 strong4 impact3 mypy4'.split():
    lines.append(name+' '+local(name).splitlines()[-1])
for a,c in [('static1','staticbase'),('near1','nearbase')]:
    initial,base=failures(a),failures(c)
    lines.extend([a+' also on BASE',*sorted(initial&base),a+' to repair',*sorted(initial-base),c+' only',*sorted(base-initial)])
assert (b/'base.json').read_bytes()==(b/'tmle.json').read_bytes()
lines.append('identical '+hashlib.sha256((b/'base.json').read_bytes()).hexdigest())
mutants=(b/'mutations.txt').read_text().splitlines()
assert all('failed assertion' in x for x in mutants)
lines.append(f'{len(mutants)} mutation checks')
with (b/'final-smoke.csv').open() as f:
    rows=list(csv.DictReader(f))
assert all(x['smoke']=='True' and 0<=int(x['index'])<5 for x in rows)
lines.append('smoke reads, lost, withheld '+str((len(rows),sum(int(x['lost']) for x in rows),sum(int(x['withheld']) for x in rows))))
(b/'checks.txt').write_text('\n'.join(lines)+'\n',encoding='utf8',newline='\n')
print('\n'.join(lines[:15]+lines[-3:]))
