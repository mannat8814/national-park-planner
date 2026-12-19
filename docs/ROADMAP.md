# National park planner roadmap

**Vision.** Discover activities, plan an achievable trip, log what actually happened and use that history on later visits. Preserve the original plan separately from actual experiences.

**Current work.** [Optimizer 0.1](superpowers/specs/2026-12-18-optimizer-v0.1.md) is the release contract. [Broader optimizer design](superpowers/specs/2026-12-18-park-optimizer-design.md) preserves the larger model. Version labels below are proposed sequencing. Revisit them after measuring each increment.

| Release | User benefit and engineering milestone |
| --- | --- |
| 0.1 | Fit a wishlist into known days. Solve fixed-duration trips, validate independently and compare with exhaustive answers. |
| 0.2 | Honor protected bookings, day locks, opening windows and exact times. Account for waiting. Distinguish rest days from transit and intentionally open endpoints from missing data. |
| 0.3 | Enforce optional distance, ascent, hiking time, difficulty and terrain limits. Show unknowns. |
| 0.4 | Offer preferred and acceptable hike variants with different rewards, explicit metrics and one visit per parent. Allow opt-in flexible durations. |
| 0.5 | Check a small sourced Zion dataset. Verify access points, provenance and transportation assumptions. Introduce real examples earlier when useful. |
| 0.6 | Let travelers choose trip pace and daily overrides. Distinguish delay reserves, breaks and free time. Keep no preference available. |
| 0.7 | Compare alternative schedules and explain trade-offs. Preserve original infeasibility, protect commitments and require acceptance of any relaxed must-dos. |
| 0.8 | Connect geographic data and routing providers. Address shared trails, daylight, closures, transfers, parking and shuttle schedules. |
| 0.9–1.0 | Add map-based discovery with incomplete inputs, manual edits and a usable single-park planner. |

**Research experiments.** Stress-test 15/3, 25/5 and 40/7 activities/days. Compare ten and thirty seconds, staged versus safely bounded combined objectives, and CP-SAT versus Routing on equivalent cases. Track quality, proof state, latency and validation failures. Test shorter variants, long waits, unknown lodging and repeated activity types before changing scoring.

**Later backlog.** Multi-park trips such as Utah's Mighty Five, accommodation choices, group constraints and split itineraries, travel profiles, visit tracking, personalized duration estimates, diversity, fatigue and recovery, uncertainty, weather and crowding, replanning and optional natural-language assistance. No dependency on generative AI.
