exec(open("/home/user/cleverly-beta-plans/rows/X153/probes/p03_ctmle_refusals.py").read().split('attempt("')[0])
sp = tuple(int(i) for i in np.arange(len(frame)) % 3)
attempt("labels 1..3 with folds 4", st, ATE(), lambda: C(cross_fitting=IN, selection_split=tuple(x + 1 for x in sp), selection_folds=4))
