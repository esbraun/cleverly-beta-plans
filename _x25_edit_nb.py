import json
from pathlib import Path

p = Path("docs/examples/longitudinal-tmle.ipynb")
s = p.read_text(encoding="utf-8")
old = '''    "The fit runs in sample, because the design declares the navigator teams. A longitudinal design\\n",
    "with `cluster=` needs `CrossFitting(enabled=False)`. The in-sample fit reports a cluster-robust\\n",
    "variance. A cross-fitted longitudinal fit needs a design without `cluster=`. The subject of this\\n",
    "page is the sequential regression, not the fold layer. The\\n",
    "[cross-fitting tutorial](cross-fitting.ipynb) covers the fold layer at one decision.\\n",'''
new = '''    "The fit runs in sample, because the subject of this page is the sequential regression, not the\\n",
    "fold layer. The in-sample fit reports a cluster-robust variance. A longitudinal design with\\n",
    "`cluster=` also cross-fits, with whole-cluster folds, as\\n",
    "[longitudinal clusters](../technical-reference/longitudinal-tmle.md#clusters) states. The\\n",
    "[cross-fitting tutorial](cross-fitting.ipynb) covers the fold layer at one decision.\\n",'''
assert s.count(old) == 1, "step6"
s = s.replace(old, new)
old2 = '''    "No registered study covers a clustered longitudinal fit. A review probe,\\n",'''
new2 = '''    "No registered study covers this page's clustered fit, which runs in sample with learned\\n",
    "mechanisms. Two registered studies, `clustered-cross-fitted-ltmle` and\\n",
    "`few-cluster-cross-fitted-ltmle`, measure a cross-fitted clustered fit with parametric nuisances\\n",
    "on another law. A review probe,\\n",'''
assert s.count(old2) == 1, "trust"
s = s.replace(old2, new2)
json.loads(s)
p.write_text(s, encoding="utf-8", newline="\n")
print("ok")
