from tests.studies import few_cluster_point_estimands as s, _two_phase_tmle_law as L
import numpy as np
f,_=s.draw_scenario(s.SCENARIO,100,1241)
print(f.groupby("A").Y.agg(["size","min","max"]))
r=s.fit_result(s.PRIMARY_FIT,"plain",s.PRIMARY_LAW,f,10)
print([(k,e.inference,e.support.label) for k,e in r.estimates.items()])
for j in (0,1):
 def p(x,w,a):return L.case_outcome(L.CASE_GAMMA,a,x,w)
 u=L._case_expect(lambda x,w,a:(a==j)*p(x,w,a))
 t=L._case_expect(lambda x,w,a:(a==j)*(1-p(x,w,a))*L.case_control_sampling(L.CASE_ALPHA,x))
 print("case cohort",j,u,t,[(1-u)**n+(1-t)**n-2*(1-u-t)**n for n in [1000,4000]])
