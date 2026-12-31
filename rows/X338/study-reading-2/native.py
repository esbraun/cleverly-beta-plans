from pathlib import Path
import cleverly
assert Path(cleverly.__file__).resolve()==Path('tmle/src/cleverly/__init__.py').resolve()
try: from tests.studies import msm_cumulative_bound_pilot
except ImportError as error: print(type(error).__name__,str(error))
else: print("imported")
