"""Command line of the audit harness. Run from the audit folder with the cleverly venv's Python:

    cd <plans>/external-review/library-audit-2026-12-06
    <cleverly>/.venv/bin/python -m harness cell spec.json --out $SCRATCH/cell
    <cleverly>/.venv/bin/python -m harness ladder --route point_tmle --groups R0,R1,n,p \\
        --data '{"family": "point", "outcome": "binary"}' --out $SCRATCH/ladder
    <cleverly>/.venv/bin/python -m harness table $SCRATCH/ladder
    <cleverly>/.venv/bin/python -m harness exponent $SCRATCH/ladder --axis n
    <cleverly>/.venv/bin/python -m harness wrappers            # wrapped = unwrapped check
"""

from __future__ import annotations

import argparse
import json
import sys


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python -m harness", description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)

    p_cell = sub.add_parser("cell", help="run one cell spec")
    p_cell.add_argument("spec")
    p_cell.add_argument("--out")
    p_cell.add_argument("--python")

    p_ladder = sub.add_parser("ladder", help="run the plan's cells for one route")
    p_ladder.add_argument("--route", required=True)
    p_ladder.add_argument("--data", required=True, help="generator spec JSON without n and p")
    p_ladder.add_argument("--groups", default="R0,R1")
    p_ladder.add_argument("--options", default="{}", help="route_options JSON")
    p_ladder.add_argument("--extra", default="{}", help="other spec keys JSON (budgets, repeats)")
    p_ladder.add_argument("--prefix")
    p_ladder.add_argument("--out", required=True)
    p_ladder.add_argument("--python")
    p_ladder.add_argument("--rerun", action="store_true", help="rerun cells that have a record")

    p_table = sub.add_parser("table", help="Markdown table of a ladder folder")
    p_table.add_argument("out")

    p_exp = sub.add_parser("exponent", help="growth exponent over a ladder folder")
    p_exp.add_argument("out")
    p_exp.add_argument("--axis", default="n", choices=("n", "p"))
    p_exp.add_argument("--measure", default="overhead", choices=("overhead", "wall", "peak_above_data"))
    p_exp.add_argument("--group", default=None, help="the ladder group (default: the axis, n or p)")

    p_wrap = sub.add_parser("wrappers", help="assert wrapped and unwrapped learners take one route")
    p_wrap.add_argument("--n", type=int, default=1500)
    p_wrap.add_argument("--only", default=None, help="comma-separated composition names")

    p_cross = sub.add_parser("crosscheck", help="support labels against registered evidence")
    p_cross.add_argument("--out", required=True)
    p_cross.add_argument("--fuzz", default=None, help="the fuzzer's fuzz.jsonl, for fitted labels")

    p_fuzz = sub.add_parser("fuzz", help="every composition must fit or refuse cleanly")
    p_fuzz.add_argument("--out", required=True)
    p_fuzz.add_argument("--n", type=int, default=600)
    p_fuzz.add_argument("--only", default=None, help="comma-separated case names")
    p_fuzz.add_argument("--timeout", type=int, default=120, help="seconds per attempt")
    p_fuzz.add_argument("--memory-gb", type=float, default=10.0, help="address-space cap (0: none)")
    p_fuzz.add_argument("--child", action="store_true", help=argparse.SUPPRESS)

    p_one = sub.add_parser("onestep", help="TMLE against one-step ladder (needs its design review)")
    p_one.add_argument("--out", required=True)
    p_one.add_argument("--replicates", type=int, default=200)
    p_one.add_argument("--ladder", default="1000,4000,16000,64000")

    args = parser.parse_args(argv)
    if args.command == "cell":
        from harness.cell import main as cell_main

        return cell_main([args.spec] + (["--out", args.out] if args.out else [])
                         + (["--python", args.python] if args.python else []))
    if args.command == "ladder":
        from harness import ladders

        specs = ladders.cells(args.route, json.loads(args.data), args.groups.split(","),
                              prefix=args.prefix, route_options=json.loads(args.options),
                              **json.loads(args.extra))
        ladders.run(specs, args.out, args.python, skip_done=not args.rerun)
        return 0
    if args.command == "table":
        from harness import ladders

        print(ladders.table(ladders.load(args.out)))
        return 0
    if args.command == "exponent":
        from harness import ladders

        records = ladders.load(args.out)
        result = ladders.exponent(records, args.axis, args.measure, group=args.group)
        print(json.dumps({k: v for k, v in result.items() if k != "points"}, indent=1, default=str))
        return 0
    if args.command == "onestep":
        from harness.onestep_ladder import main as one_main

        return one_main(args.out, args.replicates, tuple(int(x) for x in args.ladder.split(",")))
    if args.command == "fuzz":
        from harness.fuzzer import main as fuzz_main

        return fuzz_main(args.out, args.n, args.only.split(",") if args.only else None, args.timeout,
                         args.memory_gb, args.child)
    if args.command == "crosscheck":
        from harness.support_crosscheck import main as cross_main

        return cross_main(args.out, args.fuzz)
    if args.command == "wrappers":
        from harness.check_wrappers import main as wrap_main

        return wrap_main(n=args.n, only=args.only.split(",") if args.only else None)
    return 2


if __name__ == "__main__":
    sys.exit(main())
