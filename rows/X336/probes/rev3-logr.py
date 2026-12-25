"""Does correct() itself record an unread direction for a risk row on the log-ratio scale, for a rare value that lacks an arm? And the continuous score's own row beside a binary score with an empty arm."""
import os; os.environ["OMP_NUM_THREADS"]="1"
import sys; sys.path.insert(0,"/tmp/x336")
from law import *
import cleverly.effect_curves as ec
O=ec._corrected_calibration
def spy(fit,data,pooled,phi,at_t,at_r,w,*r):
    bt,br=pooled.numerators_t,pooled.numerators_r; rec=pooled.weight_t>0
    H=np.where(rec[:,None],bt,br); ev=np.linalg.eigvalsh(H.T@H); m=np.linalg.eigvalsh(bt.T@bt+br.T@br)
    c=O(fit,data,pooled,phi,at_t,at_r,w,*r); print("   span terms",bt.shape[1],"smallest eigenvalue on received rows %.2e, on both arms %.2e"%(ev[0],m[0]),"unread entries",[ (u.read.shape, u.loads(np.eye(u.read.shape[0])).tolist()) for u in c.design.unread]); return c
ec._corrected_calibration=spy
rng=np.random.default_rng(1); n=2000
for scale,vals in (("difference",(.1,.4)),("difference",(.1,.3,.6)),("log_ratio",(.1,.4)),("log_ratio",(.1,.3,.6)),("log_ratio",(.1,.2,.3,.6))):
    k=len(vals); g=rng.integers(0,k-1,n); g[:3]=k-1; s=np.array(vals)[g]; w=rng.normal(size=n); a=rng.binomial(1,.5,n); a[:3]=1
    y=rng.binomial(1,expit(-.7+.5*w+a*s)); f=pd.DataFrame(dict(Y=y,A=a,S=s,W=w))
    print(scale,vals)
    try:
        r=CausalStudy(f,design=PointTreatment(outcome="Y",treatment="A",adjustment=("W","S"))).identify(ConditionalContrast(Modifiers(["S"]))).assess_score("S",computed_from=["S"],score_kind="external",scale=scale,outcome_learner=LogisticRegression(),treatment_learner=LogisticRegression(),cross_fit=False,random_state=0,g_bounds=(.05,.95))
        print("  ",{k:(round(e.psi,3),e.inference) for k,e in r.estimates.items()})
    except Exception as x: print("  ",type(x).__name__,str(x)[:300])
