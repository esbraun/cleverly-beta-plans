import parts as PP, pandas as pd, numpy as np, glob, pickle
t=pd.concat([pd.read_pickle(f) for f in ('cut4.pkl','cut5.pkl')]); t=t[t.shown==True]
for f in glob.glob('d4_*.pkl'):
    t=pd.concat([t,pd.DataFrame([dict(law='REG '+f[3:-4],s=q['P'],cov=float(q['cov'])) for q in pickle.load(open(f,'rb'))])])
f=lambda x: f"{len(x)}:{x.mean():.3f}" if len(x) else '-'
o={}
for l,d in t.groupby('law'):
    s=np.array([PP.share(q,'base') for q in d.s]); r={'all':f(d['cov'])}
    for c in (.1,.2,.3,.5): r[f'lost>{c}']=f(d['cov'][s>c]); r[f'kept<={c}']=f(d['cov'][s<=c])
    o[l]=r
print(pd.DataFrame(o).T.to_string())
