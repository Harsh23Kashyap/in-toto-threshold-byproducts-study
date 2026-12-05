# Data and licenses

## Data

- All study data is synthetic. Each case builds a toy Python source file, throwaway ed25519 keys, signed in-toto links and a gzip tarball in a fresh temporary directory, then deletes it. No real keys, packages or third-party data are used.
- Saved outputs in results/ (progress.jsonl and summary.json per run, receipts, logs, validation and rerun records) were produced on 2026-12-01 by this package's code and are released under MIT with the code.
- The paper (USENIX Security 2019) is cited, not redistributed. The local copy used for reading stays private.

## Code and dependencies

| Item | License | How it is used |
|---|---|---|
| This package's code, text, results and site | MIT (LICENSE) | Ours |
| in-toto 3.1.0 (PyPI wheel) | Apache-2.0 | Verifier, unmodified dependency |
| securesystemslib 1.6.0 | MIT | Dependency of in-toto, signing |
| pytest 8.3.4 | MIT | Tests only |
| Vite, TypeScript | MIT, Apache-2.0 | Site build tools, not shipped beyond the bundled output |
| Unslop signs list | CC BY 4.0 | Checklist for the design review; no text reproduced |

Exact versions of every Python dependency are in environment/uv.lock and of every npm dependency in website/package-lock.json. Notices are in THIRD_PARTY_NOTICES.md.
