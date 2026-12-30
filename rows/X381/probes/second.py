from oracle import stats,t,np,warnings
from unit import base,trial,cal
from reproduce import fit,pattern,frame
from cleverly import effect_curves as ec

def audit(f,data,scores,scale):
    for u in (1.,1e-12,1e12):
        sc={k:x*(u if k=="S" else 1/u) for k,x in scores.items()}
        for label,fn in [("old",base),("risk",trial),("cal",cal)]:
            try:
                a=fn(f,data,sc,scale=scale)
                print(scale, u,label, np.round(stats(a,u)[:5],9),a["calibration[S]"].support.label)
            except Exception as err:
                print(scale,u,label,type(err).__name__,str(err)[:100])

if __name__=="__main__":
    f,data,d=t.six()
    old=t.SIX_QI
    try:
        t.SIX_QI=t.SIX_Q
        oracle,_=t.six_fit(d)
    finally:
        t.SIX_QI=old
    for law in (f,oracle):
        audit(law,data,t.six_scores(d,("S",)),"log_ratio")
    for scale in ("difference","log_ratio"):
        audit(f,data,t.six_scores(d),scale)
    from tests.unit.test_targeting_curves import _misspecified
    f,data,w=_misspecified()
    audit(f,data,{"S":w[:,0],"Z":w[:,1]},"difference")
