from scipy.stats import beta, binom
def ub(k,R,c=0.99): return 1.0 if k==R else beta.ppf(c,k+1,R-k)
def lb(k,R,c=0.99): return 0.0 if k==0 else beta.ppf(1-c,k,R-k+1)
def p_upper(R,ceil,p):
    return sum(binom.pmf(k,R,p) for k in range(R+1) if ub(k,R)<=ceil)
def p_lower(R,floor,p):
    return sum(binom.pmf(k,R,p) for k in range(R+1) if lb(k,R)>=floor)
for R,c,ps in [(2400,0.075,(0.05,0.055,0.06)),(2000,0.075,(0.05,0.055,0.06)),(2400,0.05,(0.025,0.03,0.035)),(2000,0.05,(0.01,0.025,0.03))]:
    print("upper",R,c,[(p,round(p_upper(R,c,p),4)) for p in ps])
for R,f,ps in [(1000,0.8,(0.85,0.88,0.90,0.93)),(2000,0.8,(0.95,0.99))]:
    print("lower",R,f,[(p,round(p_lower(R,f,p),4)) for p in ps])
