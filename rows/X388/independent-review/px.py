from blipcheck import *
import cleverly.msm as M
def two(k):
    law=b.laws.law_q(); law=replace(law,features={3:law.features[3]})
    for m,s in [(0,1),cases['K'],cases['birth'],cases['year'],(0,1e-12),(0,1e12)]:
        def coding(*a):
            x=phi0(*a); x[:,1]=m+s*x[:,1]; return x
        bl._phi=coding; result=b.fit(law,copies=k); T=np.array([[1,m],[0,s]]); ic=b.curves(result,3)@T.T
        if (m,s)==(0,1): ref=ic
        pf=result.prefix_fits[0]
        print(k,m,s,'beta %.1e curve %.1e'%(max(abs(T@b.reported(result,3)-b.truth(law,3))),np.max(abs(ic-ref))),'prefix' if pf is not None else 'none',flush=True)
warnings.simplefilter('ignore'); two(1); two(2)
