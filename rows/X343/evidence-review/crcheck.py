"""The competing-risk probe (oth.compzone) as it is, and with its silent directions corrected.
usage: crcheck.py <probes dir> <draws> <law,...>; one line of counts for each law and variant.
  probe : oth.compzone unchanged: the cells observed at the last node only
  cells : the cells of msm.cell_outcomes, each at the node that shows it, with the quotient of plan 2.2
"""
import sys; sys.path.insert(0,sys.argv[1])
import oth,surv,sim,numpy as np,pandas as pd,warnings
import cleverly.longitudinal.msm as M
from joblib import Parallel,delayed
def fixed(o):
    # reads the fit that oth.compzone has just captured
    (pc,_),jac,data=oth.HC['h']; r=np.arange(data.n); g=np.linalg.inv(jac).T@np.eye(6)[2]
    U=(pc.design(r)*np.asarray(pc.score(r))[:,:,None])@g; res=np.asarray(pc.residual)
    d2,model,fits=oth.CAP2['a']; w=np.asarray(data.weights); n=data.n; J=2; T=U.shape[1]//J; rep=(o['se']*n)**2
    obs,_=M.cell_outcomes(d2,fits); obs=obs&(w[:,None]*model.weights>0)
    last=np.stack([f.scored_nodes[-1].trained_on for f in fits],1)
    hid=np.zeros(len(sim.CUTS)); hs=hid.copy()
    for j,c in enumerate('RD'):
        end=np.nan_to_num(np.asarray(data.event_by(T,c),float)); B=[]
        F=np.zeros(obs.shape); F[obs]=sim.part(model.design[obs],np.repeat(end[:,None],len(fits),1)[obs],g[:3])
        for t in range(1,T+1):
            l=np.zeros(n); lp=np.zeros(n); shows=(np.asarray(data.event_by(t),float)>0)|(t==T)
            for k,f in enumerate(fits):
                m=f.scored_nodes[t-1].trained_on; z=w*model.weights[:,k]*m
                l+=z*(model.design[:,k]@g[:3]); lp+=z*F[:,k]*shows
            e=U[:,(t-1)*J+j]; ev=np.nan_to_num(np.asarray(data.event_by(t,c),float)); m=l!=0
            B.append((l[m],e[m],np.divide(e*lp,l,out=np.zeros(n),where=m)[m],ev[m],np.mean(res[m,(t-1)*J+j]**2)))
        q=np.array(sim.share2(B,rep)); hid+=rep*q/(1-q)
    s=(hid/(hid+rep))[-1]
    return dict(omitted=int((obs&~last).sum()),seen=int(obs.sum()),s_cells=s,g_other=float(np.abs(g[3:]).max()))
def one(name,seed):
    warnings.simplefilter('ignore')
    try: a=oth.compzone(name,seed)[0]
    except Exception as e: return dict(law=name,err=repr(e)[:80])
    if a['coef']<0: return dict(law=name,err=a['err'][:80])
    return dict(law=name,seed=seed,shown=bool(a['shown']),cov=float(a['cov']),s_probe=a['c0.9'],**fixed(a))
if __name__=='__main__':
    N=int(sys.argv[2]); L_=sys.argv[3].split(',')
    t=pd.DataFrame(Parallel(4)(delayed(one)(l,s) for l in L_ for s in range(N)))
    t.to_csv(sys.argv[4],index=False)
    if 'err' in t: print(t.err.value_counts().to_string()); t=t[t.err.isna()]
    q=lambda d:f"{len(d)}: {d['cov'].mean():.3f}" if len(d) else '0'
    for l,d in t.groupby('law',sort=False):
        d=d[d.shown.astype(bool)]; a=d.s_probe>.1; b=d.s_cells>.1
        print(l,'| shown',q(d),'| probe withholds',q(d[a]),'| corrected withholds',q(d[b]),'keeps',q(d[~b]),'| changed',int((a!=b).sum()),
              '| labels',int(((d.s_probe>.01)&~a).sum()),int(((d.s_cells>.01)&~b).sum()),'| max ds %.4f'%(d.s_cells-d.s_probe).abs().max(),
              '| omitted %.0f%%'%(100*d.omitted.sum()/d.seen.sum()),'g_other',d.g_other.max())
