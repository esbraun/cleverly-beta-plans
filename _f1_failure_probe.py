import sys, warnings, json
from pathlib import Path
WT = Path("C:/Users/erics/Documents/Projects/cleverly-tmle-beta-f1")
sys.path.insert(0, str(WT)); sys.path.insert(0, str(WT / "src"))
warnings.simplefilter("ignore")
from tests.studies import stochastic_categorical_ltmle_properties as props
draws = int(sys.argv[1])
print(json.dumps(props.failure_probe(draws, n_jobs=1), indent=1))
