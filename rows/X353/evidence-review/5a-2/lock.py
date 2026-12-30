from tests.studies import few_cluster_sequential as q
s=.79998
r={'shift':.05,'emin':-.05,'emax':.05,'scmin':.045,'scmax':.055,'sitmax':s*.055,'hits__'+q.fm.POSITIVE_ARM:7998}
for sign in [1,-1]:
 sc=.05+sign*.005
 r=q._with_points(r,3999,sign*.05,sc,s*sc)
for licensed in (False,True):
 d=q.decide(r,look=8000,lost=2,licensed=licensed,heavy=True)
 print(licensed,d.decision,q.ratio_bound(r,q.Z_FINAL,paired=True).toward_pass,q.imputed_bounds(r,8000,2,q.Z_FINAL,q.COMPONENTS))

