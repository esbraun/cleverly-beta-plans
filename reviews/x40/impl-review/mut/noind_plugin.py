"""Mutation: the classifier stack drops the atom indicator columns."""
import cleverly.learners.density_ratio as dr
dr._with_atoms = lambda block, atoms: block
