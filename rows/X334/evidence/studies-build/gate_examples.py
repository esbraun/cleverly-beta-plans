"""Gate-specific counterexamples. Rebuild after chance.py, including after boundary merge."""

from pilot import out, pd


def example(name):
    kind = name.split("/")[-1]
    key = name.split("/")[0]
    if kind == "mover":
        return {
            "contrast_interval-rare_tilt": "Replace the lower MOVER limit by the widened limit",
            "contrast_interval-rare_tilt_down": "Replace the upper MOVER limit by the widened limit",
        }.get(key, "Replace MOVER by the reported interval")
    if kind == "floor" and key.endswith(("half_hidden", "two_stochastic")):
        return "Leak the widened limits into the no-addition control"
    if kind == "length":
        return {
            "contrast_interval-small_tilt": "Use MOVER for both lengths",
            "contrast_interval-hidden_side": "Multiply the reach by 1.25",
            "contrast_interval-two_ways": "Multiply the reach by 1.5",
        }.get(key, "Apply twice the baseline SE to every interval")
    if kind == "bias" and ("both_wrong" in key or "__untargeted/bias" in name):
        return "Use a correct targeted estimate in the negative bias control"
    return {
        "failure_bound": "Drop one fit in ten as a numerical failure",
        "se": "Multiply the influence curve SE by 100",
        "coverage": "Report an interval a thousandth of the correct width",
        "bias": "Add one empirical SD of bias to the point estimate",
        "ceiling": "Return the entire parameter space",
        "floor": "Collapse both endpoints to the point estimate",
        "reported": "Collapse the reported interval even on flagged fits",
        "below": "Move both limits up by five SEs",
        "above": "Move both limits down by five SEs",
        "none": "Use the full supplement in the no-addition control",
        "plain": "Use cancellation credit and node SDs in the plain-squares control",
        "wald_above": "Use Wald in the candidate arm too",
        "reverse_above": "Reverse the skew correction in the candidate arm too",
        "flag_share": "Multiply the reach by 1.25",
        "unflagged": "Flag every fit regardless of its factor",
        "supported": "Change every supplied label to experimental",
        "parts_identity": "Multiply the excess variance by two and force the flag on every fit"
        if key.endswith(
            (
                "two_stochastic",
                "none_hidden",
                "half_hidden",
                "policy_pair",
                "multinode",
                "crossfit",
                "tau5",
                "p4",
            )
        )
        else "Double the reported SE without changing the recorded variance",
        "band": "Use a simultaneous critical value of one",
        "band__reported": "Collapse each reported band member to its estimate",
        "band__supported": "Mark all bands experimental",
        "pointwise_control": "Use the family critical value on the pointwise control",
        "efficiency_spread": "Add independent noise of two efficiency-bound units to each estimate",
        "efficiency_reported": "Double every reported SE",
        "power": "Never reject the null under the alternative",
        "noise_control": "Omit the prescribed independent perturbation",
        "shrunken_se_control": "Use the unscaled SE on the shrinkage control",
        "inflated_se_control": "Use one tenth the option SE on the inflation control",
        "coverage_floor_control": "Use a tenfold SE on the narrow control",
        "clause": "Multiply the policy-weighted SE by two",
        "nominal": "Halve the option SE",
        "wald": "Substitute a tenfold option SE for the curve SE",
        "rate_spread": "Keep the spread fixed at the smallest sample size",
        "rate_reported": "Keep the reported SE fixed at the smallest sample size",
        "resolve": "No count can fail this disjunction at 800 complete fits. Omitting enough fits can leave a wide interval but also fails loss accounting",
        "displacement": "Return the untargeted estimate in both arms",
    }[kind]


for file in sorted(out.glob("chance-*.csv")):
    d = pd.read_csv(file)
    d = d[~d.gate.isin(["joint", "available_joint"])].copy()
    d["wrong_rule"] = d.gate.map(example)
    d.to_csv(out / file.name.replace("chance-", "examples-"), index=False, lineterminator="\n")
    print(file.name, len(d))


from scipy.stats import binom
import numpy as np

n = 800
k = np.arange(n + 1)
low = binom.sf(k - 1, n, 0.90) <= 0.005
high = binom.cdf(k, n, 0.95) <= 0.005
print("ladder resolution", k[low].min(), k[high].max(), int((~(low | high)).sum()))
pd.DataFrame(dict(covered=k, lower_at_least_floor=low, upper_below_nominal=high)).to_csv(
    out / "resolution.csv", index=False, lineterminator="\n"
)
