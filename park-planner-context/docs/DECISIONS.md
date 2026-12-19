# Decision log

## Agreed direction
- Optimizer-first; validate the differentiating capability before building the full app.
- Traditional mathematical optimization rather than generative AI for scheduling.
- Begin with manually supplied synthetic data; decouple routing from optimization; move to real park data early.
- Preserve broader planner and visit-tracker vision, but defer unrelated features.

- Start with single parks. Defer multi-park trips such as Utah's Mighty Five. General travel planning is outside the current scope.

## Optimizer decisions
- Schedule every must-do activity exactly once. Other activities are optional. Use fixed internal weights of 10 for high, 5 for medium or unspecified, and 2 for low.
- Protection is independent of priority. Confirmed reservations are protected by default. Users can protect any activity. Include every protected activity exactly once in both the original and alternative plans, respecting all locks. Only the user can remove protection. If protected commitments conflict, explain the conflict when proven and never drop one to produce a schedule.
- Maximize total priority first, then minimize travel minutes among solutions tied on priority. Defer user-selectable strategies.
- Allow users to override activity durations, including partial hikes. Durations are fixed unless the user enables minimum, preferred and maximum durations for an activity.
- Allow daily availability and independent optional start and end locations. Support separate caps on total outing time and activity time. Mapping should work without a complete trip configuration.
- Support day and exact-time locks first. Defer user-defined window and relative-order locks.
- Enforce optional hard daily hiking limits for distance, elevation gain and duration. Defer preferred targets and exertion balancing.
- Use directed travel times between locations. Each activity references separate start and end locations, which may coincide.
- For partial hikes, offer explicit variants with their own duration, distance and elevation gain. Select at most one variant per activity. A required hike needs exactly one eligible variant in the original plan.
- Support optional activity difficulty information and user restrictions on specific features such as scrambling or exposure. Unknown difficulty stays unknown.

## Wishlist and alternative itineraries
- Allow a wishlist larger than the available trip time. A schedule that meets all hard requirements is feasible even if it omits optional activities. List unscheduled activities with priority and estimated duration. Only claim the entire list cannot fit when proven.
- Explain proven infeasibility and quantify conflicts when supported by evidence. A timeout without proof does not trigger a claim of infeasibility.
- When the original request is proven infeasible, keep that status and attempt a separate suggested itinerary. Allow omissions of unprotected must-dos only in this alternative. Maximize the number of distinct must-do activities included before applying the usual objectives. Preserve every other hard constraint.
- Validate the suggestion independently. Show included and omitted must-dos explicitly, report its own solver status and distinguish the best count found from a proven maximum. Leave the original requirements unchanged unless the user accepts the proposed changes.
- If no valid alternative is found, report its status. Never relax other constraints to manufacture a schedule. Defer interactive swaps and trip-duration comparisons.

## Solver budget
- Start with a 10-second solver budget per optimization request. Defer Quick, Standard and Thorough modes. Return the best independently validated feasible schedule found, with its proof status. A timeout without a solution or proof of infeasibility means unknown.

## Proposed, not finalized
- Share one time budget across objective stages. Compare 10- and 30-second runs on identical fixtures to measure diminishing returns. No performance results yet.
- Use deviation from preferred activity durations as a third tie-breaker. Revisit if flexible activities are shortened too aggressively.
- Python, OR-Tools, Pydantic, pytest, JSON CLI. Compare CP-SAT and Routing against exhaustive enumeration on tiny shared cases.
- Static travel matrix, local integer minutes and separate logical daily depots.
- Candidate later stack includes FastAPI, PostgreSQL/PostGIS, React/TypeScript, MapLibre and Valhalla/OSRM.

## Open questions
- Is an empty day acceptable? How should unknown endpoints and missing time budgets affect timed plans?
- How should missing difficulty or terrain data affect an explicit restriction?
- What optimality gap, if any, is acceptable? How should the solver divide time across objectives?
- Which formulation is clearest and performs best on fixtures?
- How should uncertainty and travel buffers be represented once real data arrives?

## Risks
Incomplete GIS data, access-point errors, changing shuttle/permit/closure rules, inaccurate duration estimates, combinatorial complexity, logging friction, operating costs and unverified competitor gaps. Feasibility is conditional on inputs; never equate it with real-world safety.
