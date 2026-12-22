import sys,glob,json,os
S='<scratch>'
sys.path[:0]=[S+'/diagrun/src',S+'/diagrun']
import numpy as np
from tests.studies import sparse_arm_support as sas
import cleverly; print(cleverly.__file__)
fs=sorted(glob.glob(S+'/ct/**/*.npz',recursive=True)); ds=[np.load(f) for f in fs]
D={f:np.concatenate([d[f] for d in ds]) for f in('reps','lab','c_lab','c_fac','lo','hi','psi')}
E=['ate','ey1','ey0','att']; F=[20,20,20,24]
mis=(D['lab']==1)&(D['c_lab']>=np.array(F))
pick=set()
for j in range(4):
    r=np.where(mis[:,j])[0]; o=np.argsort(D['c_fac'][r,j]); pick|={r[o[0]],r[o[-1]],r[o[len(o)//2]]}
    ok=np.where(D['lab'][:,j]==0)[0]; pick.add(ok[np.argmin(D['c_fac'][ok,j])])
cell=sas.BY_NAME['ct_equal100']; orig=sas.laws.fit; keep={}
def fit(*a,**k): keep['r']=orig(*a,**k); return keep['r']
sas.laws.fit=fit
bad=0
for i in sorted(pick):
    rep=int(D['reps'][i]); rows=sas.one_rep(cell,rep)
    for j,e in enumerate(E):
        x=keep['r'][e]; L=x.leverage; same=abs(rows[e]['lo']-D['lo'][i,j])<1e-6 and rows[e]['lab']==D['lab'][i,j]
        rule=(rows[e]['c_lab']<F[j]) or L.concentrated
        bad+= (rule!=(rows[e]['lab']==1)) or not same
        print(rep,e,'saved=refit',same,'lab',rows[e]['lab'],'c_lab %.2f c_fac %.4f conc %s'%(rows[e]['c_lab'],rows[e]['c_fac'],L.concentrated),'| 1-2A+B',[round(1-2*a.leverage+a.leverage_square,4) for a in L.arms],'|',(x.support.reason[-175:] if rows[e]['lab'] else ''))
print('disagreements',bad)
