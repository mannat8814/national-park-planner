# Competitive hypotheses

Based on prior discussion of published features, not a fresh audit or hands-on testing. No claim of market-wide uniqueness.

| Product | Overlap | Proposed distinction to test |
|---|---|---|
| Wanderlog | Maps, itinerary, reservations, daily route optimization, budget | Joint multi-day allocation/order, hard time and hiking resource constraints, trail-aware routing, lifetime history |
| National Parks Hub | Park-specific automatic itineraries, journals, passports | Explicit solver-backed feasibility and structured item history; verify actual capabilities |
| Parka | Park guides, maps, trails and itineraries | Joint constraint optimization and historical personalization |
| Trailhead | Park GIS and itinerary suggestions | Optimization and structured historical logs |
| AllTrails | Trail discovery, GPS logs, custom routes | Whole-trip scheduling across activity types; complement rather than replace |
| ParkQuest / Park'd | Repeat visits, notes, photos, park tracking | Structured heterogeneous activity records and history-aware planning |
| Furkot | Time-aware multi-day road trips | Park-specific trail/access/physical constraints |
| Gaia GPS / Parkwolf | Detailed outdoor maps | Scheduling and visit history |
| Airtable / Notion | Custom structured records | Preloaded geographic catalog and optimizer |

Wanderlog documentation: https://help.wanderlog.com/hc/en-us/articles/13545624787867-Optimize-route
Other starting points: https://wanderlog.com/ ; https://parkquest.me/ ; https://www.alltrails.com/ ; https://trips.furkot.com/ ; https://www.nationalparkplan.com/features/

Previously discussed evidence suggests Wanderlog's documented route optimizer is day-level; its AI assistant and newer features need hands-on verification. Test identical trip requirements across competing tools and measure activity completion, travel, constraint violations and realism. Most individual features already exist; differentiation is a hypothesis about reliable integrated optimization and history. Personal utility and learning are sufficient reasons to prototype even without commercial demand.
