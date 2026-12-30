from base import *
for count in (1,):
    z=d.assign(w=0.)
    for i,(_,j) in enumerate(random_partition(n,5,seed=0)):
        z.loc[j[:count],"w"]=1.
        z.loc[j[:count],"y"]=i+1.
    for cv in (True,False):
        v=fit(z,t="ey_obs",cv_evaluation=cv,g_bounds=(.05,.95)).single().estimates["ey_obs"]
        print(count,cv,v.psi,v.std_error,v.inference,v.ci)
for k in (5,):
    print(k,sum(all(sum(j<k)==1 for _,j in random_partition(n,5,seed=i))
                for i in range(1000)))
