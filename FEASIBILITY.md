# Feasibility

Checked 2026-12-01 on a CPU-only Apple laptop (macOS, Darwin 25.6.0).

## Tools

- uv 0.11.31 (Homebrew), CPython 3.12.13 provisioned by uv.
- in-toto 3.1.0 (wheel in_toto-3.1.0-py3-none-any.whl, Apache-2.0), securesystemslib 1.6.0 (MIT), cryptography 50.0.2, pytest 8.3.4. Full pins: environment/uv.lock (sha256 748f4e28d0e1045bb6303ab87eb8202775633346d88e72124ef93ae214f1f7e4).
- Code read against the source tree at tag v3.1.0, commit c82fe5d21aaa61c7f1a213db20a46f10bb3f411a (shared cache clone).

## Install commands used

```
cd environment
UV_CACHE_DIR=<research root>/cache/uv uv lock -p 3.12
UV_CACHE_DIR=<research root>/cache/uv uv sync -p 3.12
```

## Inputs

- No external data. Every case builds its own files and ed25519 keys in a fresh temporary directory and deletes it afterwards. No network access is made by the scripts.

## Preflight

- Import check: in_toto 3.1.0, securesystemslib 1.6.0 import under the uv environment.
- Unit tests: 8 of 8 passed (results/logs/tests-preseal.log). They run the clean and interposition cases and the runner guards, not any Table 1 case.
- Baseline development slice: 6 cases in one run, all within tolerance (BASELINE_FIDELITY.md).
- Cost estimate for the sealed run: 30 cases, each a handful of signatures and hashes; the 6 baseline cases plus 8 tests ran in under 1 second of pytest time. No timing claim is made from this.
