"""New-code pilot of the registered dr_known_4k arms on the pilot stream; nothing committed is overwritten."""
import sys; from pathlib import Path; from tests.studies import projection_methods as study, projection_methods_pilot as p, repeated_sizing as rs
n=int(sys.argv[1]); rows=p.pilot_rows(replicates=n,n_jobs=int(sys.argv[2]),groups=[study.PRIMARY_GROUP],stream="pilot"); rows.to_parquet("/home/user/runs/x359/known-pilot.parquet"); s,c=p.summarize(rows); print(s.to_string()); print(c.to_string())
g=rs.calibration_groups(dict(zip(s.cell,s.se_ratio)),n,p.label_correlations(c)); print("joint pass at",study.DECLARED_R,rs.calibration_family_pass_probability(study.STUDY.margins,study.DECLARED_R,g,rs.heterogeneity_bound(g))); print("plug-in arm pass",p.arm_pass(s,study.DECLARED_R))
