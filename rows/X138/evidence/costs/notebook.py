"""Run through the cost preview locally with the repository notebook executor."""
from pathlib import Path
import nbformat
from scripts.execute_notebook import execute_notebook, write_notebook
from tests.notebooks import notebook_execution_stamp
root=Path.cwd()
path=root/"docs/examples/learner-choice.ipynb"
nb=nbformat.read(path,as_version=4)
i=next(i for i,c in enumerate(nb.cells) if c.id=="plan-fits")
later=nb.cells[i+1:]
nb.cells=nb.cells[:i+1]
execute_notebook(nb,timeout=100,repository_root=root)
print(nb.cells[-1].outputs[0].text)
nb.cells.extend(later)
nb.metadata["cleverly_execution"]=notebook_execution_stamp(nb,path)
write_notebook(nb,path)
