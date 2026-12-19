# National Park Planner & Visit Tracker

A personal outdoor exploration tool combining a geographic activity catalog, constraint-based multi-day itinerary planning and a structured lifetime visit history. The intended workflow is Discover → Plan → Visit → Log → Revisit.

## First milestone
Given activities, durations, a travel-time matrix, daily availability, start/end locations and priorities, produce a feasible multi-day itinerary that jointly chooses day assignments and activity order, maximizes activity value and minimizes transportation time. Start with synthetic JSON inputs; no frontend, database, external API or generative AI is needed.

## Project documents
- [Requirements](docs/REQUIREMENTS.md): product vision and feature backlog.
- [Optimizer design](docs/OPTIMIZER_DESIGN.md): proposed mathematical model, schemas and tests.
- [Roadmap](docs/ROADMAP.md): incremental development.
- [Competitors](docs/COMPETITORS.md): differentiation hypotheses.
- [Decisions](docs/DECISIONS.md): agreed direction and unresolved questions.

This is a design handoff, not an implemented optimizer. The first Codex session should review the formulation with the user before coding.
