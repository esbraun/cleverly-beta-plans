"""An excluded minimum at the lower endpoint of the declared interval."""
from check import sample, fit, expit, np
from repair import repair

for i in range(16,19):
    d,_ = sample(i,980)
    r = np.random.default_rng([0x58423421,0x12123456,902,i+1,421])
    a = r.uniform(size=len(d))
    d['A'] = 1+3*(a-a.min())/(a.max()-a.min())
    d['Y'] = r.binomial(1,expit(-1+.5*d.A-.08*d.A**2+.4*d.W))
    d.loc[d.A.idxmin(),'wt'] = 0.
    print(i,d.A.nsmallest(2).tolist())
    for tag,frame in [('base',d),('delete',d[d.wt>0]),('repair',d)]:
        try:
            if tag=='repair':
                with repair():
                    z,w = fit(frame,None,.3,True)
            else:
                z,w = fit(frame,None,.3,True)
            print(tag,w)
            for s in z.pair_support:
                x = z.estimates[s.name]
                print(s.dose,s.kish,x.psi,x.std_error,x.ci,x.inference,x.support.label)
        except ValueError as err:
            print(tag,type(err).__name__,str(err)[:220])

# Isolate the node guard by neutralizing only the excluded observed row.
from unittest.mock import patch
from cleverly.learners.density import ConditionalDensity
original = ConditionalDensity.density_at
def neutral(self,values):
    return np.where(d.wt.to_numpy()>0,original(self,values),1.)
with repair(), patch.object(ConditionalDensity,'density_at',neutral):
    try:
        fit(d,None,.3,True)
    except ValueError as err:
        print('node guard',str(err)[:220])
