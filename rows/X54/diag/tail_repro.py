import warnings, numpy as np, pandas as pd
import tests.studies.few_cluster_floor_tmle as m
for J,rep in [(10,4650),(6,1193),(9,None)]:
    if rep is None: continue
    fit="tmle_stacked_d5_estimated"; law="unequal_informative"
    frame=m.draw(law,J,m.draw_seed(law,J,rep))
    fr=m._frame(fit,law,J,rep,frame,"property")
    for gb in [m.G_BOUNDS,(0.01,0.99),"auto"]:
        est=m.fit_estimate(fit,fr,J,g_bounds=gb)
        print(J,rep,gb,est.psi, est.std_error)
