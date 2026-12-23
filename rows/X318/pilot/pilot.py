"""X318 pilot: candidate per-estimate cluster dfs on clustered SNMM laws. usage: pilot.py law reps seed out"""
import sys, warnings, json, numpy as np
sys.path.insert(0,'/home/user/x318')
from cleverly.longitudinal import structural as S, StructuralNestedMean
from cleverly.inference.influence import satterthwaite_df
from cleverly.exceptions import CleverlyError
from tests.studies import snmm_near_floor as nf, snmm_cell_floor as fl
cap={}
orig=StructuralNestedMean._estimates
def spy(self,data,nodes,regimens,reference,stage,solution,status,classification=None):
    out=orig(self,data,nodes,regimens,reference,stage,solution,status,classification); cap.update(stage=stage,sol=solution); return out
StructuralNestedMean._estimates=spy
law,reps,seed,out=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
SIZES={'equal':(10,)*200,'unequal':(30,)*40+(5,)*160,'conc3':(10,)*200,'conc321':(10,)*200,'dense':(10,)*200,'dense_u':(30,)*40+(5,)*160,'mirror':(10,)*200,'skew':(10,)*200,'five':(10,)*200,'mid':(10,)*200,'wt':(10,)*200,'small':(50,)*40,'four':(10,)*200,'three':(10,)*200}
if law in('five','mid','small','four','three'): nf._rare_rows=lambda rng,mass,k={'five':12,'mid':15,'small':12,'four':12,'three':12}[law]:k
def draw(rng):
    f=nf._in_class(rng,{'dense':None,'dense_u':None,'mirror':1}.get(law,0))
    sz=SIZES[law]; codes=np.repeat(np.arange(len(sz)),sz); n=len(f)
    if law in('conc3','five','four','three'):
        rare=np.flatnonzero((f.A1==1)&(f.A2==0)); rest=rng.permutation(np.setdiff1d(np.arange(n),rare))
        # rare rows fall in few clusters: three per cluster, or 3,2,1,...
        g=np.arange(len(rare))//{'conc3':3,'four':3,'three':4}[law] if law!='five' else np.repeat(np.arange(5),[4,3,2,2,1])
        slot=np.empty(n,int); used=np.zeros(200,int); taken=[]
        for r,c in zip(rare,g): slot[c*10+used[c]]=r; taken.append(c*10+used[c]); used[c]+=1
        free=np.setdiff1d(np.arange(n),taken); slot[free]=rest
        f=f.iloc[slot].reset_index(drop=True)
    if law=='skew':
        e=f.Y-(f.W+f.L2+f.A1+(.5+.7*f.A1)*f.A2); f['Y']+= -e+(rng.exponential(size=n)-1)
    f['id']=codes; f['Y']+=.5*rng.normal(size=len(sz))[codes]
    if law=='wt': f['weight']=rng.lognormal(0,.5,n)
    return f
cell=nf.CELLS['clustered_equal']
def bm(l,sol,stage,codes,J):
    """Exact Bell-McCaffrey df of sum_g (l'IC*_g)^2 under V_g=M_g V; no centring factor."""
    from cleverly.longitudinal._structural_leverage import _whitened
    G=sol.gram;w=sol.weights;n=len(w);T=len(stage.offsets)-1;P=stage.offsets[-1];Gi=np.linalg.inv(G)
    A=np.zeros((n,T,P));D=np.zeros((n,T,P));o=stage.offsets
    for t in range(1,T+1):
        A[:,t-1,o[t-1]:o[t]]=w[:,None]*stage.z_res[(t,t)]
        for j in range(t,T+1): D[:,t-1,o[j-1]:o[j]]=stage.z_res[(t,j)]
    R=np.column_stack(S._residuals(stage,sol.psi)); Sg=np.cov(R.T)
    Mi=np.einsum('itp,itq->ipq',A,D)/n; M=np.zeros((J,P,P)); np.add.at(M,codes,Mi); M=np.einsum('ab,gbc->gac',Gi,M)
    H=A@Gi.T  # rows t: (Gi A')'
    Vi=np.einsum('itp,ts,isq->ipq',H,Sg,H); V=np.zeros((J,P,P)); np.add.at(V,codes,Vi); Vt=V.sum(0)
    from scipy.linalg import sqrtm
    Rg=np.array([np.linalg.inv(np.real(sqrtm(np.eye(P)-m))) for m in M])
    a=np.einsum('gpq,p->gq',Rg,l)     # R'l
    aM=np.einsum('gpq,gp->gq',M,a)    # M'a
    aV=np.einsum('gpq,gp->gq',V,a)
    # B_gh = d V - aM_g . (V_h a_h) - (V_g a_g).aM_h + aM_g Vt aM_h
    X=np.hstack([aM,aV]); K=np.block([[Vt,-np.eye(P)],[-np.eye(P),np.zeros((P,P))]])
    off=X@K@X.T; d=np.einsum('gq,gq->g',aV,a); B=off+np.diag(d)
    g=np.einsum('q,gqp,p->g',l,V,l)
    return np.trace(B)**2/np.sum(B**2), g.sum()**2/np.sum(g**2)-1
def kish_gamma(curve,sol,stage,codes,J,l):
    """Kish of working variances with own term column: h_i' Sigma h_i."""
    G=sol.gram;w=sol.weights;n=len(w);o=stage.offsets;T=len(o)-1
    h=np.linalg.solve(G.T,l); R=np.column_stack(S._residuals(stage,sol.psi))
    H=np.column_stack([w*(stage.z_res[(t,t)]@h[o[t-1]:o[t]]) for t in range(1,T+1)])
    own=curve-(H*R).sum(1); X=np.column_stack([R,own/w]); H=np.column_stack([H,w])
    Sg=(X-X.mean(0)).T@(X-X.mean(0))/n; q=np.einsum('ia,ab,ib->i',H,Sg,H)
    g=np.bincount(codes,weights=q,minlength=J); p=g/g.sum(); c=p*p/(1-p); return 1/(np.sum(p*p)+c.sum()**2-np.sum(c*c))
rng=np.random.default_rng([318,seed]); tr={**nf._BLIPS,'level_n':1.0,'level_a':4.2}
with open(out,'w') as fh:
  k=0;lost={}
  while k<reps:
    f=draw(rng)
    try:
        with warnings.catch_warnings():
            warnings.simplefilter('ignore'); r=nf.fit(cell,f,int(rng.integers(2**31)))
    except CleverlyError as e:
        kk=str(e)[:60]; lost[kk]=lost.get(kk,0)+1; continue
    k+=1; st,sol=cap['stage'],cap['sol']; codes=f.id.to_numpy();J=codes.max()+1
    Zm=[np.mean(z,0) for z in st.z]; rec={'K':int(((f.A1==1)&(f.A2==(1 if law=='mirror' else 0))).sum())}
    L={'first':[1,0,0],'second':[0,1,0],'modifier':[0,0,1],'contrast':[1,1,1],'level_n':-np.concatenate(Zm),'level_a':np.array([1,1,1])-np.concatenate(Zm)}
    for s,nm in nf.ESTIMATES.items():
        e=r[nm]; c=np.asarray(e.influence_curve); tot=np.bincount(codes,weights=c); nz=tot!=0
        l=np.asarray(L[s],float)
        x=bm(l,sol,st,codes,J) if s in('first','second','modifier','contrast') else (np.nan,np.nan)
        rec[s]=[e.psi-tr[s],float(e.variance**.5),e.reference_df,satterthwaite_df(tot[nz]),x[0],x[1],kish_gamma(np.asarray(sol.psi_curve@l if s in tr and s not in('level_n','level_a') else (sol.mu0_curve if s=='level_n' else sol.mu0_curve+sol.psi_curve@np.ones(3))),sol,st,codes,J,l)]
    fh.write(json.dumps(rec)+'\n'); fh.flush()
  fh.write(json.dumps({'lost':lost})+'\n')
