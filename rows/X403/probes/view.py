"""A scalar projection. No reference to its input."""
from dataclasses import dataclass, field

@dataclass(frozen=True, slots=True)
class SplitPoint:
    psi: float
    plugin_spread: float
    context: str = field(default="one split", init=False)

def view(record):
    if record.estimates is None:
        return None
    return {name: SplitPoint(float(e.psi), e.plugin_std_error) for name, e in record.estimates.items()}
