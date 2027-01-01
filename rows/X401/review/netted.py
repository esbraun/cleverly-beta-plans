"""Early events in the group, silent last visit: does X343's netting hide the one-value node? Visits 1..K, one horizon K.
Everybody: last-visit hazard small for both plans (whole node zero)."""
from rival import *
def dr(i,n,h1,h2,share):
    r=np.random.default_rng([0x401,950,i]); w,a=r.integers(2,size=(2,n)); y=r.random(n)<h1
    b=np.where(y,np.nan,(r.random(n)<share)*1.); z=y|(r.random(n)<np.where(a,h2,.001))
    return pd.DataFrame(dict(W=w,A=a,B=b,Y1=y*1.,Y2=z*1.,wt=1.,late=True,both=True))
if __name__=="__main__":
    warnings.simplefilter("ignore"); n,h1,h2,s,N=int(sys.argv[1]),float(sys.argv[2]),float(sys.argv[3]),float(sys.argv[4]),int(sys.argv[5])
    ok=[]
    for i in range(N):
        d=dr(i,n,h1,h2,s)
        if not d.Y2[d.B==1].sum() : ok.append(i)
    run((lambda i:dr(i,n,h1,h2,s),lambda d:fit(d,SDR)),{"msm_regimen[a]":(1-h1)*(h2-.001),"msm_regimen[intercept]":1-(1-h1)*.999},ok[:120],str(sys.argv[1:]))
