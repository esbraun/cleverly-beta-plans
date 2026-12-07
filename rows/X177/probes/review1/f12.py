import warnings, numpy as np, pandas as pd
warnings.simplefilter("ignore")
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly.estimators import TMLE
rng=np.random.default_rng(5); n=1200
w1,w2=rng.normal(size=(2,n)); a=(rng.random(n)<1/(1+np.exp(-0.8*w1))).astype(float); y=a+w1+rng.normal(size=n)
f=pd.DataFrame({"W1":w1,"W2":w2,"A":a,"Y":y})
def fit(**kw):
    return TMLE(outcome_learner=LinearRegression(),treatment_learner=LogisticRegression(max_iter=2000),n_folds=3,random_state=0,q_bounds=(-30,30),**kw).fit(f,outcome="Y",treatment="A").single()
r=fit()
for b in ([0.02,(0.05,0.9)], [], [0.01,0.01], [0.02,0.01], (x for x in [0.01,0.02])):
    try:
        c=r.diagnostics.truncation_curve(bounds=b); print(repr(b)[:30], "len", len(c.to_frame()), list(c.to_frame().columns)[:4])
        try: s=c.summary(); print("  summary ok")
        except Exception as e: print("  summary", type(e).__name__, e)
        try: c.plot(); print("  plot ok")
        except Exception as e: print("  plot", type(e).__name__, str(e)[:100])
    except Exception as e: print(repr(b)[:30], type(e).__name__, str(e)[:120])
# asymmetric fitted bounds: default grid includes fitted pair?
r2=fit(g_bounds=(0.02,0.9))
fr=r2.diagnostics.truncation_curve().to_frame(); print(fr.filter(regex="bound|lower|upper|fitted").drop_duplicates().head(12).to_string())
fr=r2.diagnostics.truncation_curve(bounds=[0.02]).to_frame(); print(fr.filter(regex="bound|lower|upper|fitted|delta").to_string())
