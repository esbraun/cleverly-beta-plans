from tests.studies import few_cluster_longitudinal_designs as S, clustered_panel_laws as L
D=L.DESIGNS_BY_NAME['k2_l2_censored_end']
f=L.draw(D,20,'equal40',8123)
r,_=S.fit_draw(D,f,20,'ltmle_in_sample','estimated',exclude=('first','rule','adverse','stochastic'))
print(f.columns,vars(r).keys())
a=getattr(r,S.COMPOSITION)
print(type(a),str(a)[:300])
print(r.estimates.keys())
b=a[0][1]['never']
print(vars(b).keys(),[type(t) for t in a[0]],a[1].keys())
for k,v in vars(b).items():
 if isinstance(v,(tuple,list,dict)): print(k,str(v)[:100])
