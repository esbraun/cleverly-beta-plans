from pathlib import Path
from collections import Counter
import ast
for k in ['Haswell','Sandybridge']:
    for line in Path(__file__).with_name('pairs-'+k+'.txt').read_text().splitlines():
        if line.startswith('ctmle'):
            name=line
            cpu=0
            calls=Counter()
            rows=0
        elif line.startswith('remaining'):
            assert line=='remaining [] []'
            print(k,name,rows,dict(calls),round(cpu,3))
        else:
            assert line.endswith(' equal')
            before,rest=line.split('{')
            counts,after=rest.split('}')
            calls.update(ast.literal_eval('{'+counts+'}'))
            rows+=int(before.split()[-1])*(1 if before.startswith('controls') else int(before.split()[-2]))
            cpu+=float(after.split()[0])
