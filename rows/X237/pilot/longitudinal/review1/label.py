"""Label of one site.py draw with fitted GLM mechanisms (G05.in_sample), no width rule."""
import os,re
s=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"site.py")).read()
s=s.replace('DummyClassifier(strategy="prior")\n','GLM()\n').replace('len(np.unique(g[C==1])),','len(np.unique(g[C==1])),print({k:(e.support.label,e.support.row,e.support.reason[:140]) for k,e in r.estimates.items()}) or ')
exec(s.split('if __name__')[0])
for c in (dict(name="J200-d20-site",J=200,p=20,site=1),dict(name="J400-d40-site",J=400,p=40,site=1)):
    for i in (0,1): print(c["name"], one((c,i)))
