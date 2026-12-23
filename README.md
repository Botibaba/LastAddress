# Last Address
**Climate Displacement Intelligence & Land Parcel Explorer** — Bangladesh-focused academic software project.

The app shows historical water-cover observations (when the satellite dataset is bundled), parcel polygons, owner shares, potential spatial overlap, boundary-sketch exports, and an illustrative service-distance ranking. Every parcel, owner and relocation candidate is fictional and **must not be used for legal, disaster-response or relocation decisions**.

## Run (VS Code)
Requires Node.js 22 or later. Extract the source ZIP, open the last-address folder, then:

```bash
npm ci
npm run dev
```

Open http://localhost:3000. No satellite API key, database or account is needed for the bundled read-only demonstration.
The basemap uses OpenStreetMap raster tiles online; if unavailable, a neutral canvas will display geographic overlays.

## Demonstration
1. Start on Explore. Toggle water, change, uncertain-coverage and parcel layers. Select years to compare against 2019.
2. Inspect the Data & methodology panel and show the source, scene dates and comparison coverage.
3. Select a boundary on the map or search by LA-001 / fictional owner alias in Land records. The map zooms to the polygon; inspector shows demo owner shares, dag/reference, geometry area and measured overlap.
4. Click Draw boundary. Click at least three points in the pilot region; Finish validates the polygon and computes approximate area. Export GeoJSON. Drafts are local, not actual land surveys.
5. Switch to Relocation and adjust service weights. The illustrative score changes according to sample distances. It is not real relocation advice.
6. Export the selected parcel and provenance for faculty review.

## Real satellite processing (optional)
If public/data/satellite/manifest.json is present, the app uses those observations. If not, it explicitly uses **synthetic demonstration water geometry** and does not claim measured land loss. Run the reproduction tool to construct actual observation masks:

```bash
python -m pip install rasterio shapely numpy tifffile imagecodecs
python scripts/process_satellite.py
python scripts/generate_demo.py
```

The script queries public Earth Search Sentinel-2 L2A scenes for February in 2019, 2022 and 2024, processes cropped green and NIR COGs and scene classification at 20m in UTM45N, classifies water via NDWI > 0.12, masks invalid pixels, polygonizes comparable land-to-water/water-to-land pixels and saves a source manifest. Network access is needed for reproduction, not for viewing bundled files. Cloud / season / stage differences and threshold uncertainty mean these observations do not establish legal or confirmed geomorphic erosion. Parcel generation uses synthetic geometries; even when placed close to observations, they are not surveyed titles.

## Optional PostgreSQL + PostGIS
Default mode deliberately uses read-only JSON fixtures so faculty can immediately run the prototype. For durable demo land-record storage, create a dedicated PostgreSQL database with PostGIS enabled. Copy .env.example to .env.local, set DATABASE_URL, then run:

```bash
npm run db:seed
npm run dev
```

Schema uses valid WGS84 Polygon geometry, spatial index, separate owner shares. The public API only exposes demo records. Do not import real personal data into this version; access control and official record validation are future requirements.

## Build and test
```bash
npm run typecheck
npm test
npm run build
npm start
```
GET /api/health, /api/bootstrap, and /api/year?year=2024 expose read-only data. Invalid years return errors.

## Deployment
Use one new GitHub repository created by your own account. Push the source, excluding .env.local and node_modules. Import into Vercel, select Next.js, Node 22+, and run the provided build. DATABASE_URL is optional and should only point to a dedicated demo database. The source includes CI. No live deployment or repository is claimed.

## Data sources and limitations
See docs/SRS.md and docs/UI_UX.md. Copernicus Sentinel-2 L2A / Element 84 Earth Search for public scene provenance, OpenStreetMap contributors for basemap. Prototype uses sample owner aliases, no actual names, contacts or owner addresses. Not a verified cadastral system, future-erosion forecast, evacuation plan or real relocation recommendation.
