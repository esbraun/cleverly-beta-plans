from scipy.stats import beta
def ci(k,n,a=.01):
    return (beta.ppf(a/2,k,n-k+1) if k else 0),(beta.ppf(1-a/2,k+1,n-k) if k<n else 1)
print(ci(2264,2400),ci(2262,2400),ci(2263,2400),ci(2262,2398))
for lo,hi in ((.92,.98),):
    ok=[k for k in range(2401) if ci(k,2400)[0]>=lo and ci(k,2400)[1]<=hi]
    print('pass range of hits',lo,hi,ok[0],ok[-1])
