# LAST ADDRESS
## Climate Displacement Intelligence & Land Parcel Explorer
Software Requirements Specification | v1.0 | 23 December 2026

### 1. Purpose and scope
Last Address is a Bangladesh-focused academic geospatial decision-support prototype. It visualizes historical water-cover change in a selected Jamuna River study window near Sirajganj, links map parcels to fictional ownership records, measures geographic overlap and provides a transparent, illustrative relocation comparison. It does not issue legal ownership certificates, determine title, forecast disasters, or recommend physically safe relocation sites.

### 2. Users and permissions
- Public / Faculty viewer: browse public remote-sensing observations, synthetic parcel boundaries and masked fictional ownership references; switch years; inspect exposure; export non-sensitive prototype data.
- Project surveyor (future authenticated role): import authorized cadastral surveys and verify geometry/source accuracy. No unauthorized real owner information is collected.
- Authorized records officer (future role): independently verify title records and maintain versioned access-controlled ownership history.
- Analyst: reproduce Sentinel-2 processing from the provided script. No real identity or precise private household records are stored.

### 3. Functional requirements
| ID | Requirement | Acceptance criteria |
| --- | --- | --- |
| F01 | Interactive map | Pan, zoom, select parcel by click and search; geographic layers remain aligned using WGS84. |
| F02 | Historical water timeline | Compare annual observation layers against a documented baseline; dates and coverage visible; show unavailable data rather than inventing observations. |
| F03 | Change detection | Compute NDWI from Sentinel-2 green and NIR bands, mask invalid scene classification, compare common clear observations, calculate newly water-covered and newly exposed land area; distinguish screening indicators from confirmed erosion. |
| F04 | Map-linked parcel register | Render selectable polygon boundaries. Display demo parcel ID, mouza/dag reference, fictional owner aliases/shares, recorded tenure, measured geometry area and provenance. No legally valid land record is implied. |
| F05 | Spatial exposure calculation | Intersect parcel polygons with water-change polygons. Calculate overlap area and percentage; report unknown observation coverage rather than claiming no change. |
| F06 | Boundary sketch | Draw a polygon using map clicks; require 3 distinct vertices, closed valid ring, no self-intersection, supported bounds; calculate area and export GeoJSON. Local drafts are not official property surveys. |
| F07 | Relocation comparison | Compare explicitly fictional candidate points using configurable weights for distance to sample school, clinic and road-access point. Show scores and components; ranking is not a safety or legal recommendation. |
| F08 | Export | Export selected parcel and its screening statistics, or geometry-only draft GeoJSON. Include year, source and limitation. |
| F09 | UI/UX | Responsive map-first application with recognizable layer legend, year control, search, selectable records, clear provenance and visible empty/error states. |
| F10 | Data storage | Bundled, immutable academic fixtures enable a zero-setup demo; optional PostgreSQL/PostGIS schema and seed support persistent parcel registry readings. Sensitive production owner data requires future authentication / authorization. |

### 4. Data architecture and geospatial model
- Public satellite observations: GeoJSON water, potential land-to-water change, potential water-to-land change, unknown-data mask, manifest of scene IDs, date, scene coverage and sources.
- Parcel: unique parcel ID, demo mouza and dag, Polygon geometry in WGS84 (EPSG:4326), status, non-authoritative source note, owner associations.
- Owner association: fictional alias and share percentage, sum is 100%, not private contact details.
- Candidate site: fictional Point plus sample school/clinic/access distances; no real safety designation.
- Optional database: PostGIS geometry columns with SRID 4326, spatial index, relational owner-share table. Store no real identity in this release.
- All geodesic browser/server parcel measurements use square metres and hectares; remote-sensing aggregates are calculated on the 20 m projected analysis grid.

### 5. Method and validation
Satellite processing: use February Sentinel-2 L2A observations within the pilot bounding box, select low-cloud candidate scenes, align to a common UTM Zone 45N grid, use the green and NIR surface reflectance bands with scale/offset (do not reapply a BOA offset already applied by Earth Search), NDWI=(green-NIR)/(green+NIR), mask SCL classes other than vegetation, bare ground, and water. Use threshold 0.12 as an uncalibrated screening default. Where multiple valid observations exist, require agreement. Mask uncertain and unmatched pixels. Compare every year against the earliest baseline. Export GeoJSON and provenance manifest. Test spatial area and intersection with deterministic polygons. Single-season water-cover change can reflect water levels, sediment or misclassification, not only erosion. Validation against surveys, hydrological levels and ground truth is required before operational use. No predicted exact future collapse dates.

### 6. UI/UX specification
Desktop: narrow left navigation and explorer controls; large pan/zoom map; right parcel inspector; map timeline, active observation and layer legend visible. Main colors: deep forest #173B37, teal #147E76, paper #F5F7F5; water #4B96C1, potential land-to-water change #D75C4B, newly exposed land #60A56C. Distinct text labels accompany color. Responsive mobile: stacking map and inspector with large tap targets. Parcel owner details include demo badge and fictional-only provenance. Use a clearly distinct neutral fallback map if external basemap tiles are unavailable.

### 7. Nonfunctional requirements
- Read-only public demo does not accept personal information or private credentials.
- No public owner edit endpoint, no production claims, no legal-title adjudication.
- Server-side validation of identifiers, year and geometry; use parameterized SQL if database selected.
- Keyboard-accessible controls and alternative list selection; map itself supports MapLibre navigation.
- Keep API keys and database URLs out of source control. Use attribution for open basemap and satellite data.
- Render bundled geodata without live satellite processing; external public basemap availability is not guaranteed.
- Target desktop 1366 px and mobile 360 px; manual visual checks required when browser runtime unavailable.

### 8. Testing and delivery
Unit tests: change overlap, no-overlap, partial coverage, invalid polygon, distance weight normalization, shares and synthetic provenance. Production build and API smoke tests. Deliver source archive, reproduction script, SRS, data provenance, README and CI workflow. GitHub/Vercel-ready; actual deployment and authenticated records integration are separate steps. Obtain authorized cadastral source and privacy review before handling real owner records. Provide clear distinction between public satellite-derived data and demo parcel/owner/candidate data.

Satellite processing provenance: six selected Sentinel-2 L2A scenes, two in February of each of 2019, 2022 and 2024. Results are bundled as 20 m water/change geometry. Data provider offset-applied metadata is respected to avoid double correction.

### 9. Reference sources
- Element 84 Earth Search v1: https://earth-search.aws.element84.com/v1
- Copernicus Sentinel-2 processing and SCL: https://sentiwiki.copernicus.eu/web/s2-processing
- JRC Global Surface Water: https://developers.google.com/earth-engine/datasets/catalog/JRC_GSW1_4_MonthlyHistory
- MapLibre GeoJSON layers: https://maplibre.org/maplibre-gl-js/docs/examples/add-a-geojson-polygon/
- Earth Search offset correction note: https://github.com/Element84/earth-search/issues/9
- OpenStreetMap tile usage policy: https://operations.osmfoundation.org/policies/tiles/
