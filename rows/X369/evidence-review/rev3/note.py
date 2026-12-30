from pathlib import Path
src=Path('scratch/fits.py').read_text()
src=src.replace('fits-','note-').replace('J=40','J=40').replace("w=rng.normal(size=J);x=", """from cleverly.learners import random_partition
a=random_partition(J,5,cluster=np.arange(J),seed=0).assignment
while True:
 w=rng.normal(size=J)
 if any(abs(w[a!=l].sum())<1 for l in range(5)):break
x=""")
src=src.replace("rows=S.registered_rows()", """from dataclasses import replace
orig=S._configuration_support
def probe(c,status,df,kind,*args,**kw):
 s=orig(c,status,df,kind,*args,**kw)
 if kind!='point' and dict(c.key.options).get('fitted_policy') and any(t.isdigit() for t in c.key.treatment):
    return replace(s,reason='TIE '+s.reason)
 return s
S._configuration_support=probe
rows=S.registered_rows()""")
exec(src)
