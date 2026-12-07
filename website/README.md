# website

A static Vite and TypeScript site. Claim sentences are written into the HTML at build time from ../claims.json; per-network data is projected from ../results/ by build/project_data.py after it checks the validation hashes and the rerun match.

```
npm ci
npm run build      # writes dist/
npm run check      # build/check_projection.py, prints "projection check PASS"
npm run preview    # serves dist/ on 127.0.0.1
```

- `SITE_BASE` sets the base path (default `./`).
- `tools/check_export.py <file>` checks a JSON export from the bench against dist/data.json: `python3 -B tools/check_export.py ../qa/exports/das-networks-5-8.json` prints `export check PASS: networks 5, 8`.
- UI-SPEC.md is the design spec; UNSLOP_REVIEW.md records the design review and fixes.
