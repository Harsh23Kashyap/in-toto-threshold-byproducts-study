# tests

test_runners.py: 8 tests: a clean chain verifies, an interposition attack is detected, the cohort has the sealed shape, the extension runner refuses to run without the seal, with a changed sealed file or over an existing output, the baseline runner refuses an existing output, and the summary flags a mixed cell. Run from the package folder:

    environment/.venv/bin/python -m pytest -q -p no:cacheprovider tests
