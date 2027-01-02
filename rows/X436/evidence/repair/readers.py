"""Inventory variance calls and constructors without an explicit count."""
import ast
from pathlib import Path
for path in sorted(Path('src/cleverly').rglob('*.py')):
    tree=ast.parse(path.read_text())
    for node in ast.walk(tree):
        if not isinstance(node,ast.Call):continue
        fun=ast.unparse(node.func).split('.')[-1]
        if fun not in {'influence_variance','influence_covariance','make_estimate','ParameterEstimate'}: continue
        if 'positive_count' in [k.arg for k in node.keywords] or len(node.args)>=4 and fun.startswith('influence_'):continue
        print(path,node.lineno,fun)
