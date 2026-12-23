# Last Address | UI/UX design
The practical, geographic-first design is intentionally distinct from a CRUD dashboard.

## Information architecture
Explorer is default: parcel search and counts at left, large map + year and layers in center, selected parcel data on right. Registry tab focuses the same map on cadastral polygons and owner reference. Relocation tab compares fictional points as explanatory examples. Method dialog provides imagery dates, threshold, coverage and limitations. No separate account or administrative dashboard in this release.

## Visual direction
Quiet editorial mapping: near-white paper, dark evergreen header, restrained teal actions, blue water, terracotta loss, green gain. Sans-serif system font. Map should occupy most of the available desktop height. Avoid gradients or ornamental badges. Parcel selection is shown by a thick amber outline; text and accessible list complement it. Dark header includes single prototype mark.

## Interactions
Search by demo plot ID or fictional owner alias; click list item to fly to boundary; click polygon to inspect; switch observation year to update all overlays and exposure values. Checkboxes control layers. Boundary sketch toggles click capture, allows undo/clear, computes area, and exports valid GeoJSON. Relocation mode exposes weight controls and sorted candidates. Export adds provenance. Basemap failure leaves a neutral canvas and geographic overlays.

## Screen design
Desktop 1366+: left rail 270px, flexible map, inspector 325px. Top bar ~70px. Timeline below map. Mobile <900px: vertical layout with top nav scroll, map at least 430px high, search and inspector below. At 360px labels wrap; buttons and tabs remain reachable. Use high contrast and visible focus.
