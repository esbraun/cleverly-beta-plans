from pathlib import Path
eps=[]
src=Path('scratch/rare.py').read_text().split('for J,p in')[0]
exec(src.replace('rare-','edge-').replace('if not r.converged:',"""eps.append(abs(float(next(iter(r.repeats[0].fits.values())).steps[0].fluctuation.epsilon[0])))
 if not r.converged:""").replace('dict(max_iter=it)','dict(max_iter=it,step_bound=bound)'))
rng=np.random.default_rng(391);n=80
d=pd.DataFrame(dict(id=np.repeat(np.arange(10),8),W=rng.normal(size=n),A=rng.integers(2,size=n),Y=rng.binomial(1,.15,n)))
print('default',run(0))
bound=max(eps)/3-1e-8
for i in [3,4]: print(i,bound,run(i))
