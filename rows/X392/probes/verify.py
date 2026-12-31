from events import *
import inspect
# Only change the matrix total in the oracle. Same leverage and one-value checks.
exec(inspect.getsource(t.trial).replace("w*.5*e","w*oracle*e"),t.__dict__)
ec.score_assessment,tb.effect_modification_coefficients=original
t.install()
def one(d,proj,learner,truth):
    t.oracle=truth
    t.g=.5
    for mode in ("base","safe","truth"):
        t.mode=mode
        history.clear()
        z=fit(d,True,proj,learner)
        print(mode,history[-1],report(slope(z,proj)),flush=True)

for j in (17,80):
    d=events(j)
    v=d.S.to_numpy()
    for proj in (True,False):
        print("event",j,proj)
        one(d,proj,LogisticRegression(),expit(-2.5+.5*v)+expit(-2.3-.1*v))
for proj in (False,True):
    print("scope",proj)
    one(scope(392,24000),proj,Fixed(),.5)
for j in range(150):
    d=scope(5000+j,40)
    t.mode="safe"
    fit(d,True,True,Fixed())
    if history[-1][0]<=0:
        print("nonPD",j)
        one(d,True,Fixed(),.5)
