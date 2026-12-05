# Environment setup

Needs uv (tested with 0.11.31) and network access once to fetch wheels. No compiler, no Docker.

```
cd environment
uv sync -p 3.12          # creates environment/.venv from uv.lock
.venv/bin/python -m pytest -q -p no:cacheprovider ../tests
```

- pyproject.toml pins in-toto 3.1.0 and pytest 8.3.4; uv.lock pins the rest (securesystemslib 1.6.0, cryptography 50.0.2 and their dependencies).
- Scripts import the toolkit module `prt` from `../../toolkit` relative to the package, for the seal check and write-once outputs.
- The baseline runner is `scripts/run_baseline.py`; the sealed experiment is `scripts/run_extension.py`, which refuses to run unless results/freeze.json matches.
