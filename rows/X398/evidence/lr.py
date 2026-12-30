import sys,json,collections
from tests.diagnostics.x337_outcome_floor import screen as S
import cleverly
mode=sys.argv[1]; st=S._held('learned-rule-fold-covariance'); L=st.loops[1]
if mode=='why':
    import tests.studies._learned_rule_fold_covariance_law as law
    orig=None
    import cleverly.estimators as e
    k=L.keys[182198]; print(k, L.cells_of(k)); print([ (n) for n in dir(law) if 'fit' in n or 'check' in n])
elif mode=='groups':
    g=collections.OrderedDict()
    for i,k in enumerate(L.keys): g.setdefault(tuple(L.cells_of(k)),[]).append(i)
    for c,v in g.items(): print(v[0],len(v),c[0] if len(c)<2 else (c[0],len(c)))
else:
    a,b,s,o=int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),sys.argv[5]
    with open(o,'a') as f:
        for i in range(a,b,s):
            try: r=S.fit_key(L,L.keys[i])
            except Exception as x: r={'rows':[],'error':'DEFECT '+str(x)[:300],'seconds':0}
            f.write(json.dumps({'i':i,**{k:v for k,v in r.items()}})+'\n'); f.flush()
