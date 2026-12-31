"""Durable study stops. STOP in the output root is reserved for the shared cap."""

import json


class BudgetStop(RuntimeError):
    pass


def record(out, slug, stage, error):
    path = out / (slug + ".stop")
    if not path.exists():
        temp = path.with_suffix(".stopping")
        temp.write_text(
            json.dumps({"study": slug, "stage": stage, "error": str(error)}) + "\n",
            encoding="utf8",
            newline="\n",
        )
        temp.replace(path)
    print("STUDY STOP", path.read_text(encoding="utf8").strip(), flush=True)


def stopped(out):
    return {
        p.stem: json.loads(p.read_text(encoding="utf8")) for p in out.glob("*.stop")
    }


def report(out):
    stops = stopped(out)
    print("STOPS", len(stops))
    for slug in sorted(stops):
        print(json.dumps(stops[slug]))
    return stops
