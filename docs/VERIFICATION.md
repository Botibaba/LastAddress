# Release verification

- TypeScript typecheck, eight automated unit tests and the Next.js production build passed.
- API smoke tests exercised health, bootstrap, 2019/2022/2024 observation data and error handling.
- Chromium smoke checks exercised the map, selected a fictional owner record, changed observation years, completed a boundary sketch and opened relocation view at 360px.
- The external OpenStreetMap tile service could not be reached from the restricted test environment; local geographic overlay rendering was exercised without tiles. Normal internet access is required for the street basemap.
- The default read-only fixture mode was tested. Optional PostgreSQL/PostGIS schema and seed code are supplied but have not been runtime-tested with a PostGIS server.
- Bundled satellite outputs are actual Sentinel-2-derived water-cover classifications, not legal land records or validated erosion predictions. All owner aliases, land parcels and candidate site distances are fictional.
- GitHub Actions workflow and Vercel configuration are included; no repository was created or deployment performed.
