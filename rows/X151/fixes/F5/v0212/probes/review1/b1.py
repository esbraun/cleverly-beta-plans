import math
from scipy import stats
from tests.studies import sparse_arm_support as s
def pt(n,k,r,sb,N,share=1.0):
    Ns=int(round(N*share)); p=stats.binom.sf(s.xstar(Ns)-1,Ns,k/n); return p*stats.norm.cdf((r-0.92)/(sb*math.sqrt(n/Ns))-2.5758)
def pr(n,k,r,sb,N,share=1.0):
    Ns=N*share; return s.p_coverage(k,n,Ns)*s.p_ratio(r,sb,n,Ns)
def size(f,*a,tgt=0.9,start=2000,nmax=12000):
    for N in range(start,nmax+1,400):
        if f(*a,N)>=tgt: return N
cases={"A3_0.12 ate10 dev":(600,561,0.979,0.0273,9200),"A3_ATT att10 dev":(600,568,0.9692,0.0303,2000),"A3_ATT att20 dev":(600,564,1.0256,0.029,2000)}
for k,(n,c,r,sb,N) in cases.items():
    print(k, "pt@N",round(pt(n,c,r,sb,N),3),"pred@N",round(pr(n,c,r,sb,N),3),"Npt",size(pt,n,c,r,sb,start=N),"Npred",size(pr,n,c,r,sb,start=N))
# A3_ATT pooled dev+held: dev 568/600 r .9692 sb .0303 ; held 565/600 r .9709 sb .0278
n=1200;k=568+565; w1,w2=1/.0303**2,1/.0278**2; r=(w1*.9692+w2*.9709)/(w1+w2); sb=math.sqrt(1/(w1+w2))
print("pooled A3_ATT", k/n, round(r,4), round(sb,4))
for tgt in (0.9,0.95,0.98):
    print(tgt,"Npt",size(pt,n,k,r,sb,tgt=tgt),"Npred",size(pr,n,k,r,sb,tgt=tgt,nmax=40000))
for N in (2000,3600,8400,12000):
    print(N, round(pt(n,k,r,sb,N),3), round(pr(n,k,r,sb,N),3))
# if truth were r=0.970 exactly & cov 0.944: P(pass) at N
