"""The booster signature control at e3c42ffa on the design stream's first 12 draws: which draws
breach (error above 1.0) under the broken reading (occupancy from the wrong sample), and
whether each breach fails at least one mark."""
import warnings
warnings.simplefilter("ignore")
from tests import mtp_density_tails_law as law
from tests.studies import canonical_mtp_density_tails as study
from tests.studies import mtp_density_tails_fits as fits
from tests.studies.evidence.seeds import stream_seed
for draw in range(12):
    frame = law.draw("G", 2_000, stream_seed(study.STUDY, "design_signature", draw))
    other = law.draw("G", 2_000, stream_seed(study.STUDY, "design_signature_other", draw))
    fitted = fits.learned_density("G", frame, "boosting", occupancy_from=other)
    sig = fits.signature("G", frame, fitted)
    print(f"draw {draw}: error {fitted.error:.3f} breach {fitted.error > 1.0} marks {sig.marks} "
          f"(exact {sig.exact_error:.3f}, top5 {sig.worst_share:.2f}, logp {sig.log_gap:.2f})", flush=True)
