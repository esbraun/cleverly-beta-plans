from scipy import stats
for R in (5,20):
    nc=stats.norm.ppf(0.975)+stats.norm.ppf(0.8)
    print(f"placebo zbar R={R}: bias/SE detectable with 80% power = {nc/R**0.5:.2f}")
    df=R-1; lo,hi=stats.chi2.ppf([0.025,0.975],df)
    for rho in (2.0,1.5,0.5):
        # (R-1) rho_hat^2 = rho^2 * chi2_df
        p=stats.chi2.sf(hi/rho**2,df)+stats.chi2.cdf(lo/rho**2,df)
        print(f"  subset R={R}: power when true SD/reported-SE-reference ratio rho={rho}: {p:.3f}")
