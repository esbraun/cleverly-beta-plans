import warnings
warnings.simplefilter("ignore")
import numpy as np
import importlib.util, sys
spec = importlib.util.spec_from_file_location("p1", "C:/Users/erics/Documents/Projects/cleverly-beta-plans/_x13_impl_review_probe1.py")
src = open("C:/Users/erics/Documents/Projects/cleverly-beta-plans/_x13_impl_review_probe1.py").read().split("case = sys.argv")[0]
ns = {}
exec(src, ns)
r = ns["fit"](ns["panel"](censored_ids_at_2=[5]), n_folds=2)
rep = r.diagnostics.nuisance_models()
frame = rep.to_frame()
print(frame[frame["role"] == "censoring"].T.to_string()[:3000])
