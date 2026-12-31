from edge import *
for k in (2,3):
 u,a,b,r=np.tile(np.indices((k,2,2,2)).reshape(4,-1),80).astype(float)
 s=1+u*.5
 b=2*b-1
 y=.5+(2*a-1)*(.07*u+.10*b)+.05*(2*r-1)
 d=pd.DataFrame(dict(S=s,A=a,Y=y,W=b,psu=np.arange(s.size)//(8*k)))
 for name,z in [('linear',-s),('offset',s+.25),('tiny',s+2**-30),
       ('one',-s+1e-11*(np.arange(s.size)%(8*k)==4)),
       ('two',1+(u>0).astype(float)),('three',u+b),('under',-s+7e-15*b),
       ('over',-s+8e-15*b),('real',-s+1e-11*b)]:
  for scale in SCALES:
   axes=[ec._axis('x',x,np.ones_like(s)) for x in (s,z)]
   n=ec._score_directions(axes,scale,s>0)
   print(k,name,scale,n,end=' ')
   try:
    q=assess(d.assign(Z=z),scale,cluster='psu',q_bounds=(0.,1.))
    print(q.span['rank'],q.status,q[key].psi,q[key].plugin_std_error)
   except Exception as e:print(str(e)[:50])
