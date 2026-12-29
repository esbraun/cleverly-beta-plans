"""Combine the completed seed screens with the complete registry index at the stop."""

import ast
import json
from collections import defaultdict
from pathlib import Path

tmp = Path("../tmp")
records = json.loads((tmp / "catalog.json").read_text())
screened = defaultdict(dict)
for line in (tmp / "arms.txt").read_text().splitlines():
    k, scenario, *tail = line.split()
    if len(tail) >= 4 and tail[2:4] == ["0", "[]"]:
        screened[k][scenario] = int(tail[1])
text = """# X345 study screen at the section 5 stop

## Gated property lost

The registered **longitudinal-repeated-sdr** study gates correction_necessity. Its 10 committed cells all pass with zero failures. Rev 5 would withhold the rule mean and its contrast at visit 3 on 16 of the 1,000 draws. The control asks for the corrected estimate's public standard error, so the registered reader cannot produce that verdict.

Run evidence/gate.py from base with base/src and base first on PYTHONPATH. It draws the unchanged property seeds and reads only that property's committed rows. The first witness is replicate 8, seed 608841307. Of 2,000 rows, keep observed Y3 with A1 = 1, A2 = 1{Y1 > 0} and A3 = 1{Y2 > 0}. Missing visits cannot qualify. The deterministic rule has numerator one and a positive bounded denominator, so these are exactly the nonzero clever rows (longitudinal/sequential.py 4629–4662 and longitudinal/sdr.py 375–395).

| A3 | Y3 = 0 | Y3 = 1 |
| --- | --- | --- |
| 0 | 210 | 86 |
| 1 | 30 | 0 |

The pooled node varies. Its treated level does not. SDR is outside supplement reach regardless of count. The same pattern occurs on draws 8, 94, 217, 460, 493, 554, 585, 648, 712, 774, 778, 783, 815, 844, 964 and 965. The affected visit has **16 withheld draws, 0 widened**. The study records no support labels. The label change on the live results was not measured.

The witness substitutes committed estimates and control values for fitting, with synthetic centred curves for the accessor check. The original reader returns ten rows on each witness before the status substitution. With constant_node_plugin on just those two estimates it raises CapabilityError at tests/studies/sdr_repeated_properties.py 731 in all 16 cases. This is fatal under validation/_failures.py 31–35 and evidence/replication.py 407–409. The positive row reads a plug-in diagnostic, but the control reads .std_error directly. Even a hypothetical recorded loss costs the whole group (896–908) and exceeds the bound (989, 10 per 1,000). The actual projected outcome is a stopped run, not a recomputed red p-value. No study was run.

## Other observations before stopping

Counts below refer to draws, not numbers of estimates. Primary dynamic survival and repeated means each have one affected contrast. Only the six widened draws were refitted, to read the coefficient and existing label. wide.py applies h(1−h) sum(C²)/n² with h = 1−.025^(1/m) to committed variances. The mean SE divided by empirical SD stays within the primary sanity band [0.8, 1.2].

| Primary stream | Withheld | Widened | Label changes | Mean SE / SD before → after, level then contrast |
| --- | --- | --- | --- | --- |
| canonical-ltmle-survival, 1,600 | 0 | 2 | 2 | 1.010448 → 1.010528, .992257 → .992288 |
| canonical-ltmle-survival-crossfit, 1,600 | 0 | 2 | 2 | .986981 → .987062, .987668 → .987698 |
| longitudinal-repeated-outcome, 2,400 | 0 | 2 | 0 | t2 1.008926 → 1.008934, 1.026636 → 1.026639. t3 .964678 → .964700, .962521 → .962530 |
| longitudinal-sdr, survival, 1,000 | 2 | 0 | unknown | draws 436 and 574, 46 and 50 units. result_rows reads .ci directly at line 630. This study is reporting. |
| longitudinal-sdr, end of study, both folds settings, 2,000 total | 0 | 0 | 0 | no hit |
| canonical_ltmle and canonical_ltmle_crossfit, 1,600 each | 0 | 0 | 0 | no hit |
| canonical_longitudinal_msm, 800 | 0 | 0 | 0 | no hit |

The exploratory sdr.py treats those two primary losses as recordable to test worst-case accounting. Both tables have no red rows under that assumption. The actual harness treats CapabilityError as fatal, so that calculation cannot clear a gate.

## Repeated property screens

The table counts draws with a constant level in the ordinary rule or its reversed control, before selection of the reported horizons and before status precedence. These are candidate draws, not extra lost replicates. The paired correction stream includes 10 draws at visit 2 only, which the gate does not read. The 38,000-draw calibration streams are outside this partial scan.

| Study | Property | Configuration | Draws | Any visit | Visit 3 |
| --- | --- | --- | --- | --- | --- |
"""
for line in (tmp / "repeated.txt").read_text().splitlines():
    if not line.startswith("longitudinal-"):
        continue
    key = line.split()[0]
    family, config, n = ast.literal_eval(line[line.index("(") : line.index(")") + 1])
    hits = ast.literal_eval(line[line.index("[") : line.rindex("]") + 1])
    text += f"| {key} | {family} | {config} | {n} | {len({t[0] for t in hits})} | {len({t[0] for t in hits if t[1] == 3})} |\n"
text += """
## Registry index at the stop

catalog.py enumerates every registration, including routes outside X345. A dash means this screen makes no finding. It never means zero. The arms.py column counts primary scenario draws with zero constant whole-arm hits in the completed scan. It conditions on Delta, fixed Z or trial S as applicable and stratifies st_ pairing draws by V. This does not clear other strata, modifier or score cells, refits, labels or property streams. Five categorical pairing scenarios could not use the numeric finite-value mask. The register is included to distinguish unfinished counts from studies found unaffected. Section 5 stopped the build before a full route classification, exact law audit or the remaining verdict checks.

| Registration | Primary arm draws screened with zero hits | Scope of other checks |
| --- | --- | --- |
"""
notes = {
    "sdr_repeated": "gated stop above",
    "ltmle_repeated": "primary and partial properties above",
    "longitudinal_sdr": "three primary streams above",
    "ltmle_survival": "primary above",
    "lmtp_ltmle_survival": "primary above",
    "ltmle": "primary above",
    "lmtp_ltmle": "primary above",
    "ltmle_msm": "primary above",
    "boundary_node_ltmle": "0 withheld, 0 widened, 0 label changes. Static or hazard only",
    "adaptive_iptw_pairing": "partial numeric screen only",
}
for key, r in sorted(records.items()):
    note = notes.get(key, "—")
    if key.startswith("hazard_") or key == "point_survival_hazard":
        note = "Hazard route excluded. 0 withheld, 0 widened, 0 label changes on that route"
    text += f"| {r['slug']} | {sum(screened[key].values()) or '—'} | {note} |\n"
Path(__file__).resolve().parents[1].joinpath("studies.md").write_text(
    text, encoding="utf8"
)
print(len(records), "registrations")
