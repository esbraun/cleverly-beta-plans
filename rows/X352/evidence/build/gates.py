import csv
from pathlib import Path
home=Path(__file__).parent
with (home/'gates.csv').open('w',newline='') as f:
    w=csv.writer(f,lineterminator='\n')
    for x in csv.DictReader((home/'cells.csv').open()):
        if x['family']=='root_n_rate' and x['cell'].endswith('empirical_sd'):continue
        if x['family']=='truth' and x['study']=='missingness-tilt-inference':
            w.writerow([x['study'],'withholding',x['cell'],'positive',8400,x['coverage'],x['se_ratio']])
        if x['family'] in ('power','type_i_error','interval_calibration','simultaneous_coverage','submodel_witness','root_n_and_efficiency','root_n_rate') and not any(s in x['cell'] for s in ('theta','clustered','S_cont')):
            w.writerow(x.values())
    for folder,prefix in [('tmle3_stratified','strata__'),('ctmle_oat_per_arm_parametric_extensions','binary_population__')]:
        for x in csv.DictReader((Path('tests/canonical')/folder/'properties.csv').open()):
            if x['property']=='simultaneous_coverage' and x['cell'].startswith(prefix):
                w.writerow([folder,x['property'],x['cell'],x['role'],x['replicates'],x['coverage'],x['se_ratio']])
