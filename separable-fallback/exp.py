import warnings, pickle; warnings.simplefilter('ignore')
import numpy as np
import cleverly.longitudinal.separable as S
cap=pickle.load(open('/tmp/claude-0/-home-user/26855295-e998-5545-aeb6-1f462fe95998/scratchpad/sep/cap.pkl','rb'))
inp, tg = cap['inputs'], cap['targets']
state, rec = S.walk_separable(cap['start'], inp, tg, warn=False, **cap['k'])
print(rec.failure, rec.trace[-1])
score, scale = S.scores(state, inp, tg)
print("score/scale", np.round(np.abs(score)/scale,6))
dd, dy = S._newton_direction(state, inp, tg, score)
for f in (1,0.5,0.25,0.1,0.01,1e-3,1e-4,-1e-4):
    c=state.moved(f*dd,f*dy,inp.bounds); s2,sc2=S.scores(c,inp,tg)
    print(f, S.relative_score(s2,sc2), np.linalg.norm(s2), np.round(np.abs(s2)/sc2,6)[:6])
for m,t in enumerate(tg): print(m, t.label, t.levels, t.role, t.cause, t.horizon, score[2*m:2*m+2], scale[2*m:2*m+2])
# Jacobian of score wrt coefficient along each target's own covariate, numerically
cov=[S._covariates(state, inp, t) for t in tg]
rows, observed = inp.rows, inp.observed
for j in (0,1):
    J=np.zeros((len(tg),len(tg)))
    for m,t in enumerate(tg):
        dd=np.zeros_like(state.lam_d); dy=np.zeros_like(state.h_y); eps=1e-6
        (dd if j==0 else dy)[:,:,t.levels[j]] += eps*cov[m][j]
        c=state.moved(dd,dy,inp.bounds); s2,_=S.scores(c,inp,tg)
        J[:,m]=(s2[j::2]-score[j::2])/eps
    print("factor",j,"svals",np.round(np.linalg.svd(J,compute_uv=False),8))
