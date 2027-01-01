"""Compare the changed definitions in the two lean worktrees."""
from pathlib import Path
import ast
def defs(path):
    out={}
    def descend(node,scope=""):
        for child in ast.iter_child_nodes(node):
            if isinstance(child,(ast.ClassDef,ast.FunctionDef,ast.AsyncFunctionDef)):
                key=scope+child.name
                out[key]=child
                descend(child,key+'.')
            else: descend(child,scope)
    descend(ast.parse(path.read_text()))
    return out
for file in Path(__file__).with_name('changed.txt').read_text().splitlines():
    old=defs(Path("base")/file)
    new=defs(Path("tmle")/file)
    print(file)
    for key,node in new.items():
        if key not in old or ast.dump(old[key])!=ast.dump(node):
            print(f'{node.lineno} {key}')
    for key in old.keys()-new.keys(): print('removed',key)
