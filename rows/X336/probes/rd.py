"""Risk difference: today vs corrected as a further coordinate of the calibration's vector. k untreated among m rows at S=1."""
import os; os.environ["OMP_NUM_THREADS"]="1"; os.environ["OPENBLAS_NUM_THREADS"]="1"
import sys; sys.path.insert(0,"/tmp/x336")
from law import *
import cleverly.effect_curves as ec
from cleverly.inference._projection_leverage import correct,PointLeverage,ScorePiece,pooled_covariance,DecidingCombination
from cleverly.inference.influence import deciding_reference
from scipy import stats
from multiprocessing import Pool
ORIG=ec._corrected_calibration; HOLD=[]
def spy(fit,data,pooled,phi,at_t,at_r,w,residual,slope,jac,sign):
    s=phi[:,1]; tau=pooled.q_t-pooled.q_r; n=w.size; ate=np.mean(w*tau)
    bt,br=pooled.numerators_t,pooled.numerators_r; metric=bt.T@bt+br.T@br
    om=(-2*s+2*ate)[:,None]                    # the weight function of the risk difference
    T=np.hstack([at_t,om]); R=np.hstack([at_r,-om])
    load=np.linalg.solve(metric,bt.T@T+br.T@R).T
    rec=pooled.weight_t>0; fitted=np.where(rec,pooled.q_t,pooled.q_r); obs=np.ones(n,bool)
    sp=fit.config.targeting_spec
    lev=PointLeverage(binary=(fit.nuisance.scaler.range==1.0),linear=sp.fluctuation=="linear",target_weights=sp.target_weights)
    plug=s**2-2*s*tau+2*ate*tau; plug=plug-np.mean(w*plug)
    K=np.vstack([np.eye(2),np.zeros((1,2))])
    J=np.eye(3); J[:2,:2]=jac
    pieces=[lev.fluctuation(bt*pooled.weight_t[:,None]+br*pooled.weight_r[:,None],w,(fitted-float(fit.nuisance.scaler.lower))/float(fit.nuisance.scaler.range),pooled.y-fitted,obs,loading=load,metric=metric/n),
      ScorePiece(phi[:,None,:],w[:,None],slope[:,None],residual[:,None],pooled_covariance(residual[:,None],np.ones((n,1)),w),K),
      ScorePiece(np.ones((n,1,1)),w[:,None],np.ones((n,1)),plug[:,None],pooled_covariance(plug[:,None],np.ones((n,1)),w),np.array([[0.],[0.],[1.]]))]
    HOLD.append(correct(pieces,J,n,cross_fitted=False)); return ORIG(fit,data,pooled,phi,at_t,at_r,w,residual,slope,jac,sign)
ec._corrected_calibration=spy
def one(x):
    k,m,seed=x; f=frame(5000+seed,k=k,m=m,Jk=False); HOLD.clear()
    top=(f.S==1)&(f.A==0)
    if f.Y[top].nunique()<2: return []
    p=m/2000; ATE=(1-p)*T0+p*T1; truth=p-2*p*T1+ATE**2
    e=assess(f); c=HOLD[0]; r=e["risk_difference"]; b=r.psi-truth; se0=np.sqrt(r.variance)
    comb=DecidingCombination(c.design,np.array([0,0,1.])); st,df=deciding_reference((comb,))
    se=np.sqrt(np.var(c.curve[:,2],ddof=1)/2000); q=stats.norm.ppf(.975) if df is None else stats.t.ppf(.975,df)
    chk=abs(np.var(c.curve[:,1],ddof=1)/2000-e["calibration[S]"].variance)/e["calibration[S]"].variance
    return [(k,m,b,se0,abs(b)<=1.96*se0,se,comb.deciding_df,comb.sparse,st is None,st is None and abs(b)<=q*se,chk)]
if __name__=="__main__":
    R=int(sys.argv[1])
    with Pool(4) as p: rows=sum(p.imap_unordered(one,[(k,m,s) for k,m in ((2,1000),(3,1000),(5,1000),(10,1000),(30,1000),(100,1000),(500,1000),(30,60)) for s in range(R)],8),[])
    d=pd.DataFrame(rows,columns="k m err se0 cov0 se K1 sparse shown cov chk".split())
    g=d.groupby(["m","k"]).agg(n=("err","size"),sd=("err","std"),se_now=("se0","mean"),cov_now=("cov0","mean"),se=("se","mean"),df=("K1","median"),sparse=("sparse","mean"),shown=("shown","mean"),cov=("cov","sum"),chk=("chk","max")); g["cov"]=g["cov"]/(g.shown*g.n); print(g.round(3).to_string())
