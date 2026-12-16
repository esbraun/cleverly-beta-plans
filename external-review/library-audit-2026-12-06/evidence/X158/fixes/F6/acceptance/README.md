# X158-F6 acceptance study

Decides the provisional node-Kish floor 60 for the fixed dose-curve TMLE (`../plan.md` Rev 5).
The design, cells, seeds and rules are in [declaration.md](declaration.md).

| file | what |
| --- | --- |
| `law.py` | laws, learners, the ten cells, seeds (`Cell.seeds`), smoke seeds |
| `truths.py` | true curve values, population node Kish, true densities |
| `driver.py` | fits and records; validity checks; `--smoke`; `--confirm` (only if 60 fails) |
| `read.py` | every rule and reading; `python read.py --results <dir>` |
| `test_read_rules.py` | unit checks of the band merge, the clustered MCSE and the pooled clause |
| `smoke/` | the passing smoke at `dd485959` |

Run (from a cleverly-tmle checkout at `dd485959` with its venv active; `law.TMLE_ROOT` points
at it):

    python driver.py --smoke --out <dir>
    python driver.py --list-chunks <size>
    python driver.py --cell <name> --start <r0> --count <k> --out results
    python read.py --results results
