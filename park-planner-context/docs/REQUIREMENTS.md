# Product requirements

## Core workflow
Select a park, discover activities on a map or searchable list, select desired experiences, specify trip constraints, generate and edit an itinerary, then record what actually happened. Future plans may use historical experience and preferences.

## Planner
- Park-specific catalog: hikes, viewpoints, scenic drives, wildlife areas, museums, tours, camping, kayaking, swimming and custom activities.
- Map: park boundaries, trail geometries, access points, parking, shuttle stops/routes, attractions, facilities, lodging and dining; searchable synchronized sidebar and toggleable layers.
- Inputs: dates, arrival/departure times, daily availability (including work blocks), start/end locations, lodging, transport modes, pace, priorities, activity durations, meal breaks, gear rentals, reservations, permits and locked activities.
- Optimize jointly across days; minimize travel and unnecessary backtracking, maximize selected activity value, optionally balance exertion. Respect daily mileage/elevation limits, time windows and access restrictions.
- Later: time-dependent shuttle routing, shared trail segments, daylight/sunrise/sunset, weather/closure contingencies, alternative objectives, quantified trade-offs, live replanning, gap-filling suggestions, calendar export, shared trips, budgets and offline access.
- Clearly report unscheduled activities and infeasibility; do not promise safety or completeness.

## Visit tracker
- One row per visit; repeated visits, optional/approximate dates, multi-park trip grouping, companions, lodging, ratings, notes and photos.
- Park-filtered searchable activity selector; separate dated activity logs, custom entries, notes, ratings, photos and full/partial/skipped/unplanned status.
- Common fields plus type-specific optional attributes: hikes (distance, gain, duration, difficulty, route, AllTrails link), viewpoints (time/visibility), drives (route/stops), wildlife (species/count/location), camping (site/nights/cost). Support user-defined fields and distinguish official from actual metrics.
- Souvenirs: type, purchase location/date/price/photo/notes; stamps, magnets, patches, medallions, badges; missing-item and lifetime collections.
- Restaurants: place, visit date, multiple dishes, price, rating, notes/photos, would-order-again.
- Lifetime park profile: visits, activities, repeated experiences, wishlist, want-to-repeat, missed activities, maps and statistics (miles, elevation, days, seasonal history, yearly recap). Completion percentages must refer to known catalog only.
- Convert planned activities to actual logs without overwriting plan; history-aware recommendations and personalized duration estimates later. Optional photo metadata suggestions and GPX imports.
- Export CSV/JSON and photo backups; eventual web/mobile, offline logging, other protected areas and international expansion.

## Data and integration
NPS API (parks, things to do, places, alerts, facilities), NPS GIS trails, OpenStreetMap, USGS elevation, park-specific transport schedules, weather and sunrise calculations. Verify coverage, licensing, provenance and freshness. Named hiking routes are not necessarily identical to GIS segments. AllTrails links and user-provided GPX are preferred; automatic account sync is unverified and not an MVP dependency. Avoid unauthorized scraping.
