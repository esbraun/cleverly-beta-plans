import sys,warnings; warnings.simplefilter('ignore'); sys.argv=['x','none','0']
exec(open('/tmp/acc/sim_binned.py').read().split("if __name__")[0])
sys.path.insert(0,'/home/user/plans/external-review/library-audit-2026-12-06/evidence/X158/fixes/F6/acceptance')
import law as A, cleverly.estimators.dose_response as D
cap={}; o=D._CellRows.of.__func__
D._CellRows.of=classmethod(lambda c,cell,cur,data,codes,g:(cap.update(g=g,a=data.treatment,y=data.outcome),o(c,cell,cur,data,codes,g))[1])
d=L.sample(2000,9800000); a=d['A'].to_numpy(); W=d[['W1','W2','W3']].to_numpy(); e=bin_edges(a,26)
f=D.DoseResponseTMLE(DoseResponse(doses=(.1,.25),bandwidths=(.5,1.),support=S),outcome_learner=A.ContrastQ(),treatment_learner=A.ContrastHazard(edges=e),random_state=0).fit(d,outcome='Y',treatment='A',covariates=['W1','W2','W3'])
m=L.dose_mean(W); b=np.clip(np.searchsorted(e,a,side='right')-1,0,len(e)-2); w=np.diff(e)
lo=np.where(b==0,-np.inf,e[b]); hi=np.where(b==len(e)-2,np.inf,e[b+1]); go=(norm.cdf((hi-m)/1.5)-norm.cdf((lo-m)/1.5))/w[b]
print('data same',np.array_equal(cap['a'],a),np.allclose(cap['y'],d['Y'])); r=cap['g']/go
print('nbins',len(e)-1,'ratio quantiles',np.quantile(r,[0,.01,.25,.5,.75,.99,1]).round(4))
for k in range(len(e)-1):
    j=b==k
    if j.any() and abs(r[j]-1).max()>1e-6: print(k,'edges',e[k:k+2].round(3),'n',j.sum(),'ratio',r[j].min().round(4),r[j].max().round(4))
true=norm.pdf((a-m)/1.5)/1.5; q=cap['g']/true; j=(a>0)&(a<5)
print('lib/true on [0,5]',np.quantile(q[j],[0,.01,.05,.5,.95,.99,1]).round(4),'step/true',np.quantile((go/true)[j],[0,.01,.05,.5,.95,.99,1]).round(4))
