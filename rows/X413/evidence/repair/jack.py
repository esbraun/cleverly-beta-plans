import check
from more import *
from dataclasses import replace
from cleverly.inference.cluster_jackknife import jackknife_estimates
f=TMLE(cross_fit=False,estimands=('ey1',),**opt).fit(d.assign(cl=np.arange(len(d))//10),id='cl',**kw).single()
e=f['ey1']
def show(e): print('SE',e.plugin_std_error,[(c.code,c.count) for c in e.cautions if c.code in ('limits_bind','poor_overlap')])
show(e)
for scale in (1e-6,.05):
    refits=[(i,{'ey1':replace(e,psi=e.psi+scale*i)},'') for i in range(4)]
    show(jackknife_estimates({'ey1':e},refits)['ey1'])
