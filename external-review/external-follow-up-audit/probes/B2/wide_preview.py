"""Add two public refit previews to the larger ATE run. See B2-wide-release.sh."""
import sys

import pilot_cell as cell

original_report = cell.report


def report_with_cost(r):
    original_report(r)
    cell.refit_plans(r)


if __name__ == "__main__":
    if cell.STAGE != "ate" or cell.N <= 10000:
        raise ValueError("larger ATE only")
    cell.report = report_with_cost
    try:
        sys.exit(cell.main())
    except cell.cl.CleverlyError as exc:
        cell.emit("stopped", status="library_refusal", error=type(exc).__name__,
                  detail=str(exc)[:2000])
        sys.exit(2)
