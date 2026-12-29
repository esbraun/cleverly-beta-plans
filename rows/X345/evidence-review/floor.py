from scipy.stats import beta,norm
for n,h,z in [(100,100,3.89),(1000,950,3.89),(1000,930,3.89),(3000,2790,3.89),(3000,2520,3.29)]:
 a=norm.sf(z)
 print(n,h,round(beta.ppf(a,h,n-h+1),5),round(beta.isf(a,h+1,n-h),5) if h<n else 1)
