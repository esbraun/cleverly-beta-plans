"""B1 of the registered omission study, as a saturated pair of plan indicators."""
from run import save,msm,np
from cleverly.longitudinal import LTMLE
from cleverly.msm import MSM
from tests.studies import cumulative_bound_omission as X

def design(l,h,w):
    return np.tile([float(str(l)==a) for a in ("never","always")],(len(w),1))
def one(s):
    c=X.CELLS["b1"]
    d=X.draw(c,s,"x338-price")
    def fit(b):
        return LTMLE(X._plans(c),reference=None,g_bounds=(b,1.),n_folds=1,
                     msm=MSM(design=design,terms=("never","always"),design_kind="known"),
                     simultaneous=False,random_state=1,**X._learners(c,"bounded")).fit(d,**X.law.roles(c.law))
    f=fit(.4)
    z=fit(1e-6)
    out=msm(f,.4,{"always":X.truth(c)},z)
    if s<3:
        e=X.fit(c,d,"bounded",1)["ey_regimen[always]"]
        print("mean",e.psi,e.bound_ratio,e.omission_reach,"coefficient",out["always"])
    return out
if __name__=="__main__":
    for s in range(160): save("mix",s,one)
