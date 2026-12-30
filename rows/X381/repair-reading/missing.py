from common import *
for s in SCALES:
 d=frame(pattern(600,0.,1.)).assign(S=lambda x:.15+.25*x.W)
 mask=np.arange(600)%7==0
 d=d.assign(D=1-mask)
 d.loc[mask,'Y']=np.nan
 for h in (1e-12,.3):
  with pytest.MonkeyPatch.context() as m:
   if hasattr(ec,'_pair_lost'):
    f=ec._pair_lost
    def spy(*a):
     r=f(*a);print('lost',r);return r
    m.setattr(ec,'_pair_lost',spy)
   try:
    a=assess(d.assign(Z=d.S+h*mask*np.sign(d.W)),s,missingness='D')
    print(s,h,a.span,a[key].psi,a[key].plugin_std_error)
   except Exception as e:print(s,h,type(e).__name__,str(e)[:85])
