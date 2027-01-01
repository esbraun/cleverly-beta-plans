from more import *
def t(name,fn):
    try: f,b,l=cap(fn); show(name,f,b,l); return f
    except Exception as e: print(name,repr(e)[:400])
t("repeats",lambda:TMLE(cross_fit=True,n_folds=5,repeats=3,estimands=("ey1","ey0","ate"),**opt).fit(d,**kw).single())
ds=d.assign(st=np.arange(len(d))%2)
t("strata",lambda:TMLE(cross_fit=False,estimands=("ey1","ey0","ate"),**opt).fit(ds,strata="st",outcome="Y",treatment="A",covariates=["X","st"]).single())
