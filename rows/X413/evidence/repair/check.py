import runpy, sys, types, warnings
from pathlib import Path
from sklearn.linear_model import LogisticRegression
import cleverly
from cleverly.inference import _readings
root = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(root/'build-review-2'), str(root/'rev3')]
S = types.SimpleNamespace(LogisticRegression=LogisticRegression, logistic=lambda: LogisticRegression(C=1e6))
sys.modules['cross'] = types.SimpleNamespace(S=S, R=_readings)
warnings.filterwarnings('ignore')
if __name__ == "__main__": sys.argv.pop(0)
if __name__ == "__main__": runpy.run_path(str(root/'build-review-2'/sys.argv[0]),run_name='__main__')
