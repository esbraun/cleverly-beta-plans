from pathlib import Path
import cleverly.inference.cluster_jackknife as C
import cleverly.longitudinal.estimator as E
orig=C.refit_folds
def swap(folds,keep):
    x=orig(folds,keep)
    a=x.assignment
    return type(x)(np.where(a<2,1-a,a),x.n_folds)
C.refit_folds=E.refit_folds=swap
s=Path("plans/rows/X369/probes/oracle.py").read_text()
exec(s.split('compare("held.patch")')[0].replace("    print(f", "    global values,mat; values=c.leave_one_out; mat=c.matrix\n    print(f"))
compare("both swap")
bad=values.copy()
E.refit_folds=C.refit_folds=orig
compare("hand only swaps")
z=values-values.mean(0)
print("max change",abs(values-bad).max(),"matrix gap",abs(mat-(J-1)/J*(z.T@z)).max())
