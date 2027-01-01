"""Candidate PAF reads, not unique draws. Run beside tmle."""
import csv,re
from pathlib import Path
root=Path('tmle/tests/canonical')
n=total=0
for d in sorted(root.iterdir()):
    rows=[]
    for tab,key in [('summary','estimand'),('properties','cell'),('verdicts','read')]:
        f=d/(tab+'.csv')
        if not f.exists(): continue
        for r in csv.DictReader(f.open()):
            k=r.get(key,'')
            if key=='read':
                if k!='paf': continue
            elif key=='estimand':
                if not (k.startswith('paf') and r['implementation'].startswith(('cleverly','adaptive_iptw'))
                        and 'cluster' not in r['scenario']): continue
            elif not (re.search(r'(^|__)paf\b|(^|__)paf_',k) or
                      k.startswith('ordinary_binary__') and d.name in ('default_bands','band_t_reference')):
                continue
            rows.append(int(r.get('replicates') or r['eligible']))
    if rows:
        print(d.name,len(rows),sum(rows))
        n+=1
        total+=sum(rows)
print(n,total)
