# website

Static site for this study (Vite and TypeScript). Summary numbers come from `../claims.json`; per-image values come from the validated `../results/extension/per_image.json`.

- `npm ci`, then `npm run build` (runs `build/project_data.py`, then writes `dist/`).
- `npm run check`: compares the projected data back to the claims and the per-image records.
- `npm run preview`: serves `dist/` on 127.0.0.1.
- `SITE_BASE`: the path the host serves the site under (default `./`).
- `tools/check_export.py`: checks an exported case card.
