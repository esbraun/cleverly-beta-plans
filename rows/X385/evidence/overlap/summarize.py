from pathlib import Path
import ast
import numpy as np
import pandas as pd
from collections import Counter,defaultdict
root=Path(__file__).parent
def fmt(d):
    if not len(d):return '-'
    p=d.cover.mean()
    return f'{d.cover.sum()}/{len(d)}={p:.4f}({np.sqrt(p*(1-p)/len(d)):.4f})'
def summary():
    for f in sorted(root.glob('*.csv')):
        d=pd.read_csv(f)
        if 'cover' not in d or not len(d):continue
        k=d[d.keep==1]
        sd=(k.psi-k.get('t',0)).std()
        se=k.se.mean()
        late=f' disagree={(d.agree==0).sum()} late={d.late.sum()}' if 'late' in d else f" disagree={(d.agree==0).sum()}" if 'agree' in d else ""
        print(f.stem,fmt(k),f'SE={se:.7f} SD={sd:.7f} ratio={se/sd:.4f}', 'clean',fmt(k[k.clean==1]),'restored',fmt(k[k.hit==1]),dict(Counter(d.reason)),late)
    counts=defaultdict(Counter)
    for line in (root/'registered.out').read_text().splitlines():
        name,idx,c=line.split(' ',2)
        counts[name].update(ast.literal_eval(c))
    for k,c in counts.items():print(k,c.total(),dict(c))
if __name__=='__main__':summary()
