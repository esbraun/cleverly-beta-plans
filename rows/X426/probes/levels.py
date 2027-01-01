"""Probe the proposed marginal interval floor on the review draws."""
from repro import *
from oracle import check
from scipy.special import logit
from scipy.stats import norm

def test(law,i):
    d,t=sample(law,i)
    f=c.TMLE(outcome_learner=c.ix(),treatment_learner=c.lr(),missingness_learner=c.ix(),
             cross_fit=False,simultaneous=False,random_state=1,
             estimands=("ate","ey0","ey1")).fit(
             d,delta="R",outcome="Y",treatment="A",covariates=["W"]).single()
    q=np.asarray(pole.LAWS[law]["q"])@pole.LAWS[law]["pw"]
    for k,key in enumerate(("ey0","ey1","ate"),4):
        e=f[key]
        truth=(*q,q[1]-q[0])[k-4]
        ci,ex=check(f,d,law,k,e)
        lo,hi=e.ci
        print(law,i,key,e.support.label,int(lo<=truth<=hi),int(ci[2,0]<=truth<=ci[2,1]),
              int(ex[2]>1e-12),int(ci[3,0]<=truth<=ci[3,1]))
if __name__=="__main__":
    warnings.simplefilter("ignore")
    for law in sys.argv[2:]:
        if law=="review": continue
        for i in range(int(sys.argv[1])): test(law,i)
if __name__=="__main__" and len(sys.argv)==2:
    from tests.studies import _design_width_law as dw
    z=dw.DESIGNS["missing_2k"]
    changes=[]
    for i in range(int(sys.argv[1])):
        d=dw.draw(z,[426870119,97,i,12,3])
        f=dw.fit(z,d)
        d["W"]=0  # unused oracle coordinate
        e=f["ate"]
        ci,v=check(f,d,"ordinary",6,e)
        changes.append(np.sqrt(e.plugin_std_error**2+v[2])-e.plugin_std_error)
    print(sum(x>1e-12 for x in changes),np.mean(changes),max(changes))
