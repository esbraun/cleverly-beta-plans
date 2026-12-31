from scipy.stats import binom as b
for p in (.5,.8,.9,.92): print(p,b.sf(47,60,p))
for p in (.92,.93,.94,.95,.96,.97,.98,.99):
 q=b.cdf(396,400,p)-b.cdf(367,400,p)
 print(p,q,b.sf(50,60,q),b.cdf(359,400,p))
q=sum((b.cdf(396,400,p)-b.cdf(367,400,p))/2 for p in (.96,.98))
print(q,b.sf(50,60,q))
for p in (.94,.95,.96,.97):
 print(p,b.cdf(134,150,p),b.cdf(359,400,p),b.cdf(369,400,p))
print(b.sf(50,60,.94),b.cdf(359,400,.89),b.sf(47,60,b.cdf(359,400,.89)))
