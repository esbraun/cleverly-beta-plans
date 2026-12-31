from edge import *
h,a,b,r=balanced(80)
s=-.5*h
z=s+1e-7*h+3e-15*b*(r>0)
y=.5+.15*(2*a-1)*b+.05*r
d=pd.DataFrame(dict(S=s,Z=z,A=a,Y=y,W=b,psu=np.arange(len(y))//16))
for seed in range(6):
 t=d.sample(frac=1,random_state=seed).reset_index(drop=True)
 print(seed,t.Z[t.S.idxmax()],end=' ')
 try:print(assess(t,cluster='psu',q_bounds=(0.,1.)).status)
 except DataError as e:print(str(e)[:49])
