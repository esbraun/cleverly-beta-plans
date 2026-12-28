"""Plant one error in the fold weights of a source tree: fold_mutants.py <name> <tree>."""
import pathlib,sys
name,root=sys.argv[1],pathlib.Path(sys.argv[2])
p=root/'src/cleverly/longitudinal/unseen_history.py'; s=p.read_text()
def r(a,b):
    global s
    assert s.count(a)==1,(name,s.count(a)); s=s.replace(a,b)
F="return data.n * weights / (plan.folds.n_folds * mass[owner])"
if name=='reversed': r("return LastVisitErrors(index, mass[index], prediction, sd)","return LastVisitErrors(index, mass[index][::-1] if getattr(fit,'fold_estimates',None) else mass[index], prediction, sd)")
elif name=='pooled': r(F,"return weights / weights.mean()")
elif name=='unweighted_in_fold': r(F,"return data.n / (plan.folds.n_folds * np.bincount(owner)[owner]) * np.ones(data.n)")
elif name=='size_not_mass': r(F,"return weights/weights.mean() * data.n / (plan.folds.n_folds * np.bincount(owner)[owner])")
elif name=='wrong_owner': r(F,"return data.n * weights / (plan.folds.n_folds * mass[::-1][owner])")
elif name=='levels_pooled': r("_times(weights[:, None], ends[0])","_times((data.weights/np.mean(data.weights))[:, None], ends[0])")
elif name=='levels_noweight': r("_times(weights[:, None], ends[0])","ends[0]")
elif name=='levels_twice': r("_times(weights[:, None], ends[0])","_times((weights**2)[:, None], ends[0])")
elif name=='always_fold': r("if not plan.fold_average:","if plan.folds is None:")
elif name=='wrong_level': r("return LastVisitErrors(index, mass","return LastVisitErrors(index ^ 1, mass")
else: assert name=='none'
p.write_text(s)
