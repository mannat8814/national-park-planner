# Development roadmap

1. Agree on schema, objective, mandatory/optional semantics, solver selection experiment and test fixtures.
2. Implement minimal single-day baseline and tiny exhaustive oracle; then joint multi-day allocation/order with durations, travel and daily bounds.
3. Add priorities, required activities, infeasibility reporting, independent validation and benchmarks. First usable milestone: JSON CLI.
4. Add time windows, fixed reservations, dependencies, hiking mileage/elevation caps and exertion balancing.
5. Validate on a small real Zion dataset; ingest NPS/OSM data, model access points and routing provider. Consider PostGIS, GeoPandas, Shapely, Valhalla/OSRM; verify modes and coverage.
6. Build map-based manual/optimized planner (React/TypeScript, MapLibre, FastAPI are candidates).
7. Add park/visit/activity catalog and structured logs; convert plan to actual history. Add food, souvenirs, exports and statistics.
8. Add history-aware planning, personalized durations, time-dependent shuttle routing, shared trail segments, closures, daylight, offline support and other advanced features incrementally.

Defer authentication, social features, booking integrations, comprehensive nationwide data, GPS navigation and AI assistants until justified. Optional AI may parse preferences or notices, but solver validates constraints.
