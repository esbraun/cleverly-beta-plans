"""Run the supplied probes unchanged. Isolate expected declaration failures."""

from pathlib import Path
import runpy, sys, warnings
import cleverly

row = Path(__file__).resolve().parents[2]
print(Path(cleverly.__file__).relative_to(Path.cwd()).as_posix())
sys.argv = [sys.argv[0], Path.cwd().name]
sys.path.insert(0, str(row / "probes"))
for script in (
    "collision",
    "probes/attack",
    "probes/ordinary",
    "probes/oracle",
    "review-probes/contrast",
    "review-probes/ipsi",
    "review-probes/plasmode",
):
    print("##", script, flush=True)
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            runpy.run_path(str(row / (script + ".py")), run_name="__main__")
    except Exception as err:
        print(type(err).__name__, str(err)[:500])
