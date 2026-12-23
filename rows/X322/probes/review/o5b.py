import sys; sys.path.insert(0,'/tmp/x322-review'); sys.argv=['x','none']
exec(open('/tmp/x322-review/others.py').read())
f,_=O.draw_from_seed("O5",2600,5); pol=[Shift(0.,cap=3.,name="natural course"),Shift(1.,cap=3.,name="+1")]
g=f.copy(); rng=np.random.default_rng(1); g["A"]=g.A+rng.uniform(-.5,.5,len(g))
for b in (4,20):
    for kw in ({},{"ratio":"classifier"}):
        try: r=O._estimator(policies=pol,density_bins=b,**kw).fit(g,**com).single(); lim(f"continuous dose, no atoms, bins={b} {kw}",r,"ey_policy[+1]"); print([point(r,p) for p in r.estimator.policies], "estimate rung" )
        except Exception as e: print("noatoms",b,kw,type(e).__name__,str(e)[:300])
# known/declared response
f,_=O.draw_from_seed("O1",2600,5); f["r"]=0.8
try:
    r=O._estimator(estimands=("ey1","ate")).fit(f,delta="D",missingness_probabilities="r",**com).single(); c=fit_configuration(r,"ate"); print("O1 declared response known=",c.known_mechanism); lim("O1 declared response",r,"ate")
except Exception as e: print("O1",type(e).__name__,str(e)[:300])
for kw in ({"targeting":"one_step"},{"fluctuation":"linear"},{"target_weights":True},{"targeting_scheme":"separate"}):
    try: r=O._estimator(estimands=("ey1","ate"),**kw).fit(f.drop(columns="r"),delta="D",**com).single(); lim(f"O1 {kw}",r,"ate")
    except Exception as e: print("O1",kw,type(e).__name__,str(e)[:160])
