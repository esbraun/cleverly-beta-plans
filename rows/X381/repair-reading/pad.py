exec(open('scratch/bias.py').read().split('for scale')[0])
d.loc[9,'Y']+=1e-11
for scale in SCALES:
 for weight in (1.,1000.):
  d.wt=np.where(s,1.,weight)
  g=(1+1e-15)-1
  row=d.assign(Z=s*(1+g)+g*8e-13/weight*b)
  for pad in [False,True]:
   t=pd.concat([row,row.assign(wt=0.)],ignore_index=True) if pad else row
   print(scale,weight,len(t))
   try:
    q=assess(t,scale,cluster='psu',q_bounds=(0.,1.),weights='wt')
    print(q.status,q[key].psi,q[key].plugin_std_error)
   except Exception as e:print(type(e).__name__,str(e)[:90])
