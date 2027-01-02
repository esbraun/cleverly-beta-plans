set -eu
# From the work directory, use a copy for Sphinx autogeneration.
mkdir -p site
cp -r tmle/docs site/
cp tmle/README.md site/
ln -sfn ../tmle/src site/src
printf '\nintersphinx_mapping = {}\n' >>site/docs/conf.py
sphinx-build -W --keep-going -b html site/docs html
