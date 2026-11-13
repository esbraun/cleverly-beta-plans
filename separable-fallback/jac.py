import warnings, pickle, time; warnings.simplefilter('ignore')
import numpy as np
import cleverly.longitudinal.separable as S
cap=pickle.load(open('/tmp/claude-0/-home-user/26855295-e998-5545-aeb6-1f462fe95998/scratchpad/sep/cap.pkl','rb'))
inp, tg = cap['inputs'], cap['targets']
state, rec = S.walk_separable(cap['start'], inp, tg, warn=False, **cap['k'])
M=len(tg)
def jstep(state):
    score,scale=S.scores(state,inp,tg)
    cov=[S._covariates(state, inp, t) for t in tg]
    dirs=[]
    for j in (0,1):
        for m,t in enumerate(tg):
            dd=np.zeros_like(state.lam_d); dy=np.zeros_like(state.h_y)
            (dd if j==0 else dy)[:,:,t.levels[j]] += cov[m][j]
            dirs.append((dd,dy))
    eps=1e-6
    J=np.zeros((2*M,2*M))
    for k,(dd,dy) in enumerate(dirs):
        s2,_=S.scores(state.moved(eps*dd,eps*dy,inp.bounds),inp,tg); J[:,k]=(s2-score)/eps
    c=np.linalg.lstsq(J,-score,rcond=1e-10)[0]
    DD=sum(ci*d[0] for ci,d in zip(c,dirs)); DY=sum(ci*d[1] for ci,d in zip(c,dirs))
    return state.moved(DD,DY,inp.bounds)
t0=time.time()
for i in range(6):
    state=jstep(state); s,sc=S.scores(state,inp,tg); print(i, S.relative_score(s,sc), time.time()-t0)
