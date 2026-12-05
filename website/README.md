# website

Static site built with Vite and TypeScript. build/project_data.py writes public/data.json from the validated results; build/check_projection.py checks that projection; tools/check_export.py checks a case export against data.json.

    npm ci
    npm run build      # writes dist/
    npm run check
    npm run preview    # 127.0.0.1 only

SITE_BASE sets the base path (default "./"). UI-SPEC.md holds the design decisions and UNSLOP_REVIEW.md the design review.
