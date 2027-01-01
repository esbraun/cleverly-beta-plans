from check import repaired, settings, fit, np
from cleverly.estimators.serialize import dumps, loads

def run(i=2,rule='scaled_var',**kw):
    args=settings(i,'external')|kw
    def call(mode):
        return fit(837409100+i,rule,mode,**args)
    f,r,_=call('best')
    g,s,_=call('last')
    with repaired():
        h,t,_=call('best')
    print(i,rule,kw,f.n_iter,f.best_iterate,f.failure,f.rule_ratio,g.rule_ratio,
          h.best_iterate,h.converged)
    if 'repeats' not in kw and 'targeting_scheme' not in kw:
        ref=s if g.converged else r
        for a,e in t.estimates.items():
            assert (e.psi,e.ci)==(ref.estimates[a].psi,ref.estimates[a].ci)
    if not kw:
        for obj in [r,t,loads(dumps(t))]:
            c=obj.contrast(lambda p:p[1]-p[0],['msm[c]','msm[f]'])
            print(c.psi,c.ci)
    return f,g,h

if __name__=='__main__':
    run()
    for kw in [dict(cols={'weights':'W'}),dict(cols={'id':'C'}),dict(reverse=True),
               dict(alpha=.9),dict(max_iter=3),dict(repeats=2),
               dict(targeting_scheme='fold'),dict(risk=0.),dict(n_bootstrap=3)]:
        try:
            run(**kw)
        except (ValueError,TypeError,RuntimeError) as e:
            print(type(e).__name__,str(e)[:160])
    for i in range(30):
        f,g,h=run(i,'relative',max_iter=500)
        if g.converged and not f.converged:
            break
    run(max_iter=4,i=65)
    try:
        run(rule='relative',max_iter=500,n_bootstrap=3)
    except (ValueError,RuntimeError) as e:
        print(type(e).__name__,str(e)[:160])
