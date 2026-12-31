import numpy as np
from scipy.stats import beta,binom as B,t
from scipy.special import logit
r=np.random.default_rng(412)
for n,s,g,a,b in [(30000,.8,.09,.2,.9),(40000,.75,.094,.1,.8)]:
 p=s*g+(1-s)*.1
 k=np.arange(int(n*p)-650,int(n*p)+651)
 c=t.ppf(.975,k-1)*np.sqrt(k*(k+1)/(k-1)/(.01*n*(n-1)))
 def cov(s,a,b):
  p=s*g+(1-s)*.1
  h=(s*g*a+(1-s)*.1*b)/p
  u=logit(s*a+(1-s)*b)
  def edge(sign):
   l=np.ceil(.035*k)
   z=np.floor(.65*k)
   for _ in range(13):
    j=(l+z)//2
    v=j/k
    left=logit(v)-u<sign*c/np.sqrt(v*(1-v))
    l,z=np.where(left,j+1,l),np.where(left,z,j)
   return l-1
  return (B.pmf(k,n,p)@(B.cdf(edge(1),k,h)-B.cdf(edge(-1),k,h))).item()
 def rows(N,K,J,H,I):
  w=N/n
  q=(J+I)/(K+H)
  L,U=beta.ppf([.025,.975],[J,J+1],[K-J+1,K-J])
  R,T=beta.ppf([.025,.975],[J+I,J+I+1],[K+H-J-I+1,K+H-J-I])
  assert U<q<.5 and w*(q-L)/np.sqrt(1+N*g*q)>max(T-q,q-R)/np.sqrt(1+(N*g+(n-N)*.1)*q)
  return [cov(w,x,q) for x in (L,(L+q)/2,q)]+[cov(w,L,I/H)]
 N=round(n*s)
 K,H=round(N*g),round((n-N)*.1)
 v=rows(N,K,round(a*K),H,round(b*H))
 print(n,np.round([cov(s,a,b)]+v,6),round(1-sum(B.cdf(359,400,v[:3])),5))
 z=[]
 for _ in range(24):
  N=r.binomial(n,s)
  K,H=r.binomial(N,g),r.binomial(n-N,.1)
  z.append(rows(N,K,r.binomial(K,a),H,r.binomial(H,b)))
 z=np.array(z)
 print((z[:,:3].min(1)>=.9).sum(),(z[:,3]<.9).sum(),z.min(0).round(5))
print(B.cdf(179,200,.95))
for j in (379,376,378,272,237):
 print(j,beta.ppf([.025,.975],[j,j+1],[401-j,400-j])*100)
