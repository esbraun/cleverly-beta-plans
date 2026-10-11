from pathlib import Path

p = Path("C:/Users/erics/Documents/Projects/cleverly-beta-plans/_x12_tail_stage.py")
tail = p.read_text(encoding="utf-8")


def sub(old, new):
    global tail
    assert old in tail, old[:80]
    tail = tail.replace(old, new, 1)


sub('''    min_density : float
        Smallest estimated density at an observed dose, the denominator of the
        density ratio evaluated at the observed dose.''',
'''    min_density : float
        Smallest estimated density at an observed dose, the denominator of the
        density ratio evaluated at the observed dose.  On a categorical treatment it is
        the smallest fitted probability of the observed level.''')
sub('''    capped_fraction : float
        Share of rows the cap held back, which is how much of the population the
        policy leaves at its own dose.
    unsupported : int
        Rows whose shifted dose falls where the estimated density is exactly zero.''',
'''    moved_fraction : float
        Share of rows the policy moves away from their own dose, averaged over a
        randomized policy's components with their known weights.
    unsupported : int
        Rows whose assigned dose falls where the estimated density is exactly zero.''')
sub('''        Concentration of the exact absolute score weights retained for this shift's
        equation''', '''        Concentration of the exact absolute score weights retained for this policy's
        equation''')
sub('''    name: str
    delta: float
    cap: float | None
    min_density: float''', '''    name: str
    policy: str
    min_density: float''')
sub('''    ess_ratio: float
    capped_fraction: float
    unsupported: int''', '''    ess_ratio: float
    moved_fraction: float
    unsupported: int''')
sub('f"capped={self.capped_fraction:.1%}, unsupported={self.unsupported}, {score}\\n"',
    'f"moved={self.moved_fraction:.1%}, unsupported={self.unsupported}, {score}\\n"')
sub('"equal to 1 when the policy preserves support, for capped and uncapped shifts; "',
    '"equal to 1 when the policy preserves support, for capped and uncapped policies; "')
start = tail.index("def check_policy_support(")
NEW = Path("C:/Users/erics/Documents/Projects/cleverly-beta-plans/_x12_check_support.py").read_text(
    encoding="utf-8"
)
tail = tail[:start] + NEW
main = Path("src/cleverly/interventions/policy.py")
main.write_text(main.read_text(encoding="utf-8").rstrip("\n") + "\n\n\n" + tail, encoding="utf-8")
print("ok")
