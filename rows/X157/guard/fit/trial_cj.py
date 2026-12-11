"""Trial: c = c0 + k c1 against c fixed (review finding 5). Prints stage-1 largest ratio."""
import sys; sys.path.insert(0, 'fit')
import numpy as np, fitshare as f
from scipy.optimize import linprog
from pathlib import Path
rs = f.rows([Path('records/records.jsonl'), Path('records-run3/current.jsonl')])
def t(group, F, perj):
    A, B = [], []
    for r in group:
        k = min(r['jobs'], F)
        coef = [k*r['draw']/r['G'], r['draw']/r['G'], f.GIB/r['G'], (k*f.GIB/r['G'] if perj else 0)]
        fixed = (r['jobs']*f.WORKER+f.HELPER+r['band'])/r['G']
        A.append([-x for x in coef]+[0]); B.append(fixed-max(f.FLOOR*r['G'],r['P'],r['G'])/f.MARGIN/r['G'])
        if not r.get('check'): A.append([f.MARGIN*x for x in coef]+[-1]); B.append(-f.MARGIN*fixed)
    for k, s in f.slopes(group):
        A.append([-f.MARGIN*k,-f.MARGIN,0,0,0]); B.append(-s)
    res = linprog([0,0,0,0,1], A_ub=A, b_ub=B, bounds=[(0,None),(1,None),(0,None),(0,None if perj else 0),(0,None)])
    return res.x
for fam in f.FAMILIES:
    for F in f.GRID:
        g=[r for r in rs if r['family']==fam and r['folds']==F]
        if not g: continue
        a=t(g,F,False); b=t(g,F,True)
        print(fam,F,'fixed c t=%.3f'%a[-1],'c0+k c1 t=%.3f c0=%.2f c1=%.2f GiB'%(b[-1],b[2],b[3]))
