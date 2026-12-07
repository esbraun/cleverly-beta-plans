"""X151-F1 rev 3: print a candidate's per-cell readings from cand3.pkl."""
import pickle,sys
A=pickle.load(open('cand3.pkl','rb'))
for c in sys.argv[1:]:
    V,K=c.split("|"); print("==",c)
    for cell,rows in A.items():
        r=rows[(V,K)]
        print(f"  {cell[0]:13s} {cell[1]:5s} rho={cell[2]:<4} f={cell[3]} K~{r['k']:7.1f} sup={r['sup']:.2f} n={r['nsup']:4d} cov_sup={r['cov_sup']:.3f} ratio_sup={r['ratio_sup']:.3f} cov_all={r['cov_all']:.3f}")
