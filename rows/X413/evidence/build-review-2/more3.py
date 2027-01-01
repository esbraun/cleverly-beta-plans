from more import *
from sklearn.linear_model import LinearRegression
def t(name,fn):
    try: f,b,l=cap(fn); show(name,f,b,l); return f
    except Exception as e: print(name,repr(e)[:400])
LR=LinearRegression
t("DRTMLE",lambda:Es.DRTMLE(cross_fit=False,estimands=("ey1","ey0","ate"),reduced_outcome_learner=LR(),reduced_mechanism_residual_learner=LR(),**opt).fit(d,**kw).single())
t("repeats",lambda:TMLE(cross_fit=True,n_folds=5,n_repeats=3,estimands=("ey1","ey0","ate"),**opt).fit(d,**kw).single())
ds=d.assign(st=np.arange(len(d))%2)
t("strata",lambda:TMLE(cross_fit=False,estimands=("ey1","ey0","ate"),**opt).fit(ds,strata="st",**kw).single())
r=np.random.default_rng(2); dy=d.assign(Y=d.Y*3+r.normal(size=len(d)))
t("continuous",lambda:TMLE(cross_fit=False,estimands=("ey1","ey0","ate","att","atc"),**{**opt,"outcome_learner":LR()}).fit(dy,**kw).single())
t("policies dynamic",lambda:TMLE(cross_fit=False,estimands=("ey1","ey0","ate"),**opt).fit(d,**kw).ratio("ey1","ey0",kind="rr"))
