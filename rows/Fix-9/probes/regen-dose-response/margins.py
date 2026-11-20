"""Tightest gate margins of the regenerated dose-response rows, beside main's."""
import pandas as pd
for side in ("main", "regen"):
    p = pd.read_csv(f"{side}/performance-tests.csv")
    print(side, "performance-tests: min coverage_ci_upper-floor",
          round((p.coverage_ci_upper - p.coverage_floor).min(), 4),
          "| min ci_lower", round(p.coverage_ci_lower.min(), 4),
          "| se_ratio ci range", round(p.se_ratio_ci_lower.min(), 4), round(p.se_ratio_ci_upper.max(), 4),
          "| max |bias|/margin", round((p.bias.abs() / p.bias_margin).max(), 3),
          "| over_covered", int(p.over_covered.sum()))
    q = pd.read_csv(f"{side}/properties.csv")
    print(q[["property", "cell", "role", "coverage", "coverage_ci_lower", "coverage_ci_upper", "se_ratio_ci_lower", "se_ratio_ci_upper",
             "efficiency_empirical_ratio", "efficiency_reported_ratio", "targeting_gain", "targeting_gain_past_truth", "passed"]].round(4).to_string())
