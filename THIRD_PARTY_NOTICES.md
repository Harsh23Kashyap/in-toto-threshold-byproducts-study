# Third-party notices

## in-toto 3.1.0

- Source: https://github.com/in-toto/in-toto, tag v3.1.0, commit c82fe5d21aaa61c7f1a213db20a46f10bb3f411a; installed as the PyPI wheel.
- License: Apache-2.0, "Copyright 2018 New York University". Used unmodified as the verifier; no in-toto code is copied into this package.

## securesystemslib

- Source: https://pypi.org/project/securesystemslib/ (1.6.0 in environment/uv.lock).
- License: MIT per PyPI metadata. Used as a dependency only.

## Unslop

- Unslop by Damir Sokolovsky (https://heydamir.design/unslop), commit 620163e, licensed CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/).
- Used: its signs list (references/signs.md) as the checklist for the website design review in website/UNSLOP_REVIEW.md. No Unslop text is reproduced on the site.

## Site build tools

- Vite and TypeScript (MIT and Apache-2.0), installed from npm as development dependencies and listed in website/package-lock.json. They are not shipped in website/dist/ beyond the bundled output of this package's own code.

## pytest

- pytest 8.3.4 (https://pypi.org/project/pytest/), MIT. Used to run tests/ only; not shipped.
