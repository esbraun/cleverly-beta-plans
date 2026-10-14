#!/bin/sh
# X46 rev 2.1 (review2 m8): every docs sentence that ties repeats to covariance, contrasts or bands.
grep -rn -i -E "repeat(ed|s)?[^|]{0,80}(covarian|contrast|band)|(covarian|band)[^|]{0,60}repeat" "${1:-docs}" --include=*.md --include=*.rst --include=*.ipynb | grep -v "_build/"
