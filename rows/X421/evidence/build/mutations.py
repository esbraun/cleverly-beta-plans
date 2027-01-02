"""Run from library root. Restore exact source bytes after each challenge."""
import subprocess,sys
from pathlib import Path
D="estimators/dose_response"
L="learners/density"
J="interventions/joint_density"
tile="dose_response_tiles"
gap="density_bins_consistency"
cases=[
("window",D,"rows.weight_obs[inside],","np.ones(inside.sum()),",tile,"density_zero_only"),
("N",D,"int(inside.sum()), weights","int((codes == cell.stratum).sum()), weights",tile,"density_zero_only"),
("J",D,"tile_codes, weights=inverse_block","np.minimum(tile_codes,n_strata-1), weights=inverse_block",tile,"density_zero_only"),
("minimum",D,"chosen = tile_codes == s","chosen = (tile_codes == s) | (tile_codes == n_strata)",tile,"density_zero_only"),
("observed zero",D,"(data.weights > 0) & (g_obs <= 0.0) & (rows.weight_obs != 0.0)","(g_obs <= 0.0) & (curve.weight(cell.h,cell.a0,data.treatment) != 0.0)",tile,"density_zero_only and observed"),
("node zero",D,"g_block[tile_codes < n_strata]","g_block",tile,"density_zero_only and nodes"),
("occupancy",L,"bin_occupancy(grid_values, grid)","bin_occupancy(treatment, grid)",gap,"zero_mass_gap and edges1"),
("training grid",J,"natural_doses[rows & (natural_atoms[k] < 0), k]","natural_doses[train & (natural_atoms[k] < 0), k]","vector_density_route","restricted_joint_density"),
("tail",L,"grid_values = treatment if mask is None else treatment[mask]","grid_values = treatment",gap,"only_positive_hazard"),
("union","data/weighting","else rows & positive","else rows | positive",tile,"density_zero_only"),
("preview",L,"mask = positive_rows(np.asarray(weights, dtype=float).reshape(-1), mask)","mask = None",gap,"only_positive_hazard"),
]
for name,module,old,new,test,pattern in cases:
    p=Path("src/cleverly/"+module+".py")
    s=p.read_text()
    assert old in s,name
    try:
        p.write_text(s.replace(old,new))
        r=subprocess.run([sys.executable,"-B","-m","pytest","-qx","--tb=short","tests/unit/test_"+test+".py","-k",pattern],capture_output=True,text=True)
        print(name,r.returncode,*(line for line in r.stdout.splitlines() if line.startswith(("E   ","FAILED ","1 failed"))),flush=True)
    finally:
        p.write_text(s)
    assert p.read_text()==s and r.returncode==1 and "FAILED " in r.stdout,name
