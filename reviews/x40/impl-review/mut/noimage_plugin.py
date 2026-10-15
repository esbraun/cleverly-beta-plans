"""Mutation M-b5: the atom-image check (R-b3) removed."""
import cleverly.interventions.policy as pol
pol._check_atom_images = lambda *args, **kwargs: None
