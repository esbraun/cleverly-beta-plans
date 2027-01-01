set -eu
cd tmle
grep -El 'walk_curve|_TermRule|HazardFit|_full_metric|hazard\.py|_hazard_lines|_score_item|score_equations|LTMLE|reviewed functions|reviewed_functions' tests/unit/test*.py
