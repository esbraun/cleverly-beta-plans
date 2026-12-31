from pathlib import Path
import cleverly
print(Path(cleverly.__file__).resolve().relative_to(Path.cwd() / "src").as_posix())
import runpy
import sys
sys.argv.extend(["--worktree", "--base", "f502a4526fe10417bea70ea606877b373c987405"])
runpy.run_path(str(Path(__file__).parents[1] / "repair/impact.py"))
