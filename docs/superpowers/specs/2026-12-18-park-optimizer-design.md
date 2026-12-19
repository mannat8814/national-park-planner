# Single-park itinerary optimizer

18 December 2026 · Design for review · Implementation pending approval

## What success looks like

A traveler supplies an oversized wishlist and daily availability. The planner chooses activities, variants, days, order and start times together. It reports what fits, what it omitted and what it could prove. A timed schedule is conditional on its inputs. It does not certify real-world access or safety.

The first deliverable is a standalone Python JSON command-line optimizer with reproducible synthetic data. The catalog, routing data provider, solver, independent validator and presentation layer have separate responsibilities. A traveler can keep browsing or mapping without completing a timed request. The prototype has no UI, live routing, database, credentials or network dependency.

## Approaches

**Chosen after discussion — CP-SAT first.** Explicit binary decisions make day assignment, connected routes, resource caps, reservations and ordered objectives inspectable together. The cost is a larger model, particularly the quadratic number of possible next stops per day.

**Alternative — OR-Tools Routing first.** Built-in daily routes and resource dimensions simplify a fixed-duration baseline. Flexible service times and strict objective ordering need more care. Benchmark it on matching cases before making performance claims. The first choice is a development order, not a claim about which solver is fastest.

Use independent exhaustive enumeration on tiny inputs as a correctness reference. It becomes too expensive for ordinary trips.

## Scope and decisions

Agreed rules include optional wishlists, must-dos, protection, categorical weights, separate daily limits, directed travel, user-controlled durations, day and exact-time locks, hike variants and an explicitly separate fallback. The initial search budget is ten seconds. The first two objectives are agreed. Preferred-duration deviation is a provisional third tie-breaker.

**Proposed defaults for review** are empty days, endpoint accounting, input completeness, unknown-data handling, lock behavior for optional activities, the shared deadline and the precise schema below. Python with OR-Tools, Pydantic and pytest is proposed. The builder chooses package layout, the supported dependency versions, CLI spelling, search tuning and tie order among solutions with identical objective tuples. Record versions and settings with results.

## Input contract

One JSON object, schema version 1. IDs are nonempty strings, unique within their type. Preserve input order for days. Use integer local minutes from midnight, integer meters of distance and integer meters of positive elevation gain. Display units can be converted outside the solver. Days do not cross midnight. Dates are optional labels. Reject fractional units, duplicate IDs, dangling references and invalid bounds. Missing optional fields take the defaults below.

| Field | Meaning |
| --- | --- |
| `location_ids`, `travel_min` | Ordered locations and square directed matrix in that order. Entries are nonnegative integers, zero diagonal. Explicit null means impossible leg. Reject missing rows or cells. A zero off-diagonal means genuine zero travel. |
| `days[]` | One or more days with `id`, optional `start_location`, `end_location`, `earliest_min`, `latest_min`, `max_outing_min`, `max_activity_min`, `max_hike_min`, `max_hike_m`, `max_gain_m`. All caps are inclusive and nonnegative. |
| `activities[]` | Zero or more entries with `id`, `kind` (hike or other), optional `priority` (high, medium, low), `required`, `confirmed`, `protected`, `day_id`, `start_min` and one or more eligible `variants`. Flags default false except protection defaults to confirmed. |
| `variants[]` | Unique local `id`, `entry`, `exit` location IDs and `duration_min`. Optional `distance_m`, `gain_m`, `difficulty`, `features`, `apply_filters`. Supply a singleton for a fixed route or a user-chosen variant. |
| Trip filters | Optional `max_difficulty` on an ordered scale and `excluded_features` listing disallowed features such as scrambling. No defaults limiting activity choice. |

A timed day needs either both time bounds or a maximum outing duration. Where only one or neither bound is provided with a cap, use the day boundary for each missing bound and label generated clock times provisional. Require 0 ≤ earliest < latest ≤ 1440. If the budget is incomplete, report which fields are needed for scheduling. Do not assume an eight-hour day. Without specified endpoints exclude only the corresponding access legs and warn that outing totals omit them.

Resolve user overrides ahead of optimization. A fixed duration is a nonnegative integer. Explicit flexibility uses an object with integer `min`, `preferred`, `max` satisfying 0 ≤ min ≤ preferred ≤ max. A flexible duration within a hike variant changes pace or time spent there. A change of route needs another variant with its own metrics. No linear extrapolation of mileage or gain. A reservation for a specific variant supplies that variant alone.

Confirmed bookings default to protected. Only explicit user action can clear protection. A day lock restricts when a scheduled activity can occur. An exact start additionally needs a day and a minute in [0,1439]. A lock alone does not force attendance. Use protection for a commitment. A valid lock outside availability is a scheduling conflict rather than malformed input.

### Proposed policy for incomplete data

- Preserve `source` and `raw` in the difficulty object alongside an optional `level` (easy, moderate, strenuous). Accept only explicit mappings. Features map names to true, false or null. Missing keys mean unknown.
- Apply difficulty and feature filters to all hikes. For other variants, set `apply_filters` to true for relevant physical activities such as paddling. Default false for other activities so an unrated museum remains eligible. Hikes cannot opt out. List the filter scope with the result. Hiking caps apply to hikes only.
- Remove candidates with a known violation first. Withhold a remaining variant/day pair only if an active restriction cannot be checked. Report its missing fields. Otherwise allow unknowns and mark incomplete totals. A feasible schedule on assessed candidates is valid. Limit proof claims to that set and list exclusions.
- If the assessed model is infeasible and any candidates were withheld, return incomplete_data unless a separate check proves a conflict even with those candidates restored. For example, two overlapping fixed-duration required tours prove a conflict regardless of an unrelated missing mileage value. Use conservative direct checks, without an additional optimistic solve. A search timeout alone remains unknown.
- Even after independent proof, withhold the fallback when any protected or required activity has a potentially eligible but unassessed variant/day pair. Report not_attempted and name the missing fields so lack of data never silently removes a commitment. Missing optional data alone allows a restricted fallback with the same proof caveat.

## Worked synthetic request

```json
{
  "schema_version": 1,
  "location_ids": ["hotel", "trail", "view"],
  "travel_min": [[0, 20, 10], [25, 0, 10], [10, 15, 0]],
  "days": [
    {"id":"fri", "earliest_min":480, "latest_min":660,
     "start_location":"hotel", "end_location":"hotel", "max_hike_m":4000}
  ],
  "activities": [
    {"id":"walk", "kind":"hike", "required":true, "variants":[
      {"id":"short", "entry":"trail", "exit":"trail", "duration_min":90, "distance_m":3000, "gain_m":140},
      {"id":"full", "entry":"trail", "exit":"trail", "duration_min":150, "distance_m":5500, "gain_m":320}
    ]},
    {"id":"lookout", "kind":"other", "priority":"high", "variants":[
      {"id":"stop", "entry":"view", "exit":"view", "duration_min":{"min":20,"preferred":30,"max":60}}
    ]}
  ]
}
```

One optimal schedule leaves at 08:00, walks 08:20–09:50, visits the lookout 10:00–10:30 and returns at 10:40. The full route exceeds the distance cap by 1,500 m. Visiting the lookout first would use 50 travel minutes instead of 40. The optional score is 10, deviation 0 and elapsed time 160 minutes. Other equally good departure times are allowed.

## Mathematical formulation

Let i denote a parent activity, v one of its variants, d a day and k = (i,v) a visit node. Locations are separate from nodes. Two activities at one trailhead remain two visits. Use integer variables and Boolean indicators.

### 1. Choose visits

- y[k,d] is 1 when the variant is scheduled. Set it to zero on other days of a day lock and for ineligible choices.
- z[i] = Σ over v,d of y[(i,v),d] is Boolean. This prevents repeat visits and double credit. Set z = 1 for every protected or required activity in the original model.
- s[k,d] is duration, t[k,d] start time. Enforce min[k] y[k,d] ≤ s[k,d] ≤ max[k] y[k,d]. Fixed visits have equal bounds. Inactive starts are zero. An active exact lock fixes t to the supplied minute.
- e[k,d] = |s[k,d] − preferred[k] y[k,d]|. Skipped activities contribute zero deviation.

### 2. Connect each day

Introduce separate logical start S and end E per day, even at a shared physical location. A real leg a → b costs c[a,b] = travel_min[exit(a),entry(b)]. Use the day locations for boundary legs. Unknown endpoints contribute zero on their side only. Omit impossible arcs. All travel is static and already includes any modeled transfers. Ensure a traveler can actually use each offered leg in the synthetic scenario. Vehicle retrieval and time-dependent transit are outside this model.

Use one CP-SAT circuit per day with arc indicators x[a,b,d]. Include S → visits, visits → other visits, visits → E and S → E when those legs exist. Add a forced bookkeeping arc E → S and a self-loop equal to 1 − y[k,d] for each visit. The circuit forces all active visits onto the single path from S to E, including when time increments are zero. Exclude the bookkeeping arc and self-loops from time and cost. Never allow loops at S or E. See the [OR-Tools Python circuit reference](https://github.com/google/or-tools/blob/stable/ortools/sat/python/cp_model.py).

An empty day uses S → E. When both endpoints are specified it still incurs their direct travel and must fit the day. If either is missing its modeled travel is zero. A nonexistent direct leg cannot be chosen. Do not silently insert a zero-cost empty day between distinct known locations.

### 3. Enforce times and resources

Let B[d] and F[d] denote departure and finish minutes. Set t[S,d] = B[d], s[S,d] = 0, t[E,d] = F[d]. For every selected real arc enforce

    x[a,b,d] = 1  ⇒  t[b,d] ≥ t[a,d] + s[a,d] + c[a,b]

The difference is waiting before b. Use equality on legs into E to avoid artificial terminal waiting. Check earliest ≤ B ≤ F ≤ latest. This includes the final return. A zero-leg unknown start permits a free initial choice of location. Report the modeled interval only.

For each supplied cap independently enforce

    F[d] − B[d]                      ≤ max_outing_min[d]
    Σ all k s[k,d]                   ≤ max_activity_min[d]
    Σ hike k s[k,d]                  ≤ max_hike_min[d]
    Σ hike k distance_m[k] y[k,d]    ≤ max_hike_m[d]
    Σ hike k gain_m[k] y[k,d]        ≤ max_gain_m[d]

Sum only eligible terms with known coefficients for active caps. Outing time includes travel and waiting. Activity time excludes both. Do not assume shared trail segments cancel. A point-to-point activity changes the next leg's origin.

### 4. Compare complete schedules

Optimize one component at a time in the stated order. Use weights 10, 5 and 2 for high, medium and low. Missing priority defaults to medium. Define O as activities originally neither required nor protected. Score each parent once.

1. Maximize P = Σ over O of weight[i] z[i].
2. Minimize T = Σ over real arcs and days of c[a,b] x[a,b,d].
3. Minimize D = Σ over k,d of e[k,d].

The provisional third objective never sacrifices a higher objective. A low-priority addition can therefore shorten a flexible activity to its authorized minimum. No extra points for choosing a longer hike variant. If a specific variant matters, select it explicitly.

Only fix a component at its proven optimum before solving the next stage. Use zero gap tolerance for proof. Maintain a single monotonic ten-second search deadline across all stages and the fallback. Pass only remaining time to each solve. Stop on a stage without proof and return the best independently validated incumbent seen, comparing full tuples. Keep the previous incumbent if a subsequent stage times out. Validation and serialization are outside the search budget. A complete proof for every stage is needed for overall optimal status. Report individual stage values, bounds where available and proof flags. Never combine bounds from different units into one gap.

### 5. If the original request fails

Only proven original infeasibility with adequate inputs triggers a separate alternative model. Preserve the original result. Relax only the exact-once requirement for unprotected must-dos M. Prepend maximizing Σ over M of z[i] to the same P, T, D objectives. Enforce the resolved protection flag even in the alternative. Retain all locks on activities that are included and all resource, travel and user restrictions. If no relaxable activities exist, report no distinct alternative (not_attempted) and retain the original proof. If time has run out report the alternative as unattempted with a budget reason. Never replace the original plan without explicit acceptance.

Example: a protected 60-minute tour and two required activities of 60 and 90 minutes share a 120-minute day at one site. The total exceeds the limit by 90 minutes. The only feasible alternative retaining one must-do keeps the tour and the 60-minute activity. If both must-dos are protected, no alternative satisfies the rules.

Use transparent diagnostics first. Check locked overlaps, individual cap violations, impossible direct requirements and lower bounds from mandatory minimum durations on forced days. Quantify a deficit only when justified. If no simple explanation exists, report that the combined hard constraints conflict and list those checked. Never infer a unique cause from one route. An omitted optional visit may be a trade-off or an unresolved search decision. Do not infer that an entire wishlist is impossible from an omission alone.

## Result contract and validation

Return a versioned JSON object on stdout, diagnostics on stderr. Include input issues, assumptions, exclusions, elapsed time, original result and optional separate alternative. Each result has a status, stage records, optional schedule, omitted activities, verified explanations and any proof limitations. Include mandatory coverage and omitted must-do IDs separately. Mark any alternative as requiring acceptance.

| Status | Interpretation |
| --- | --- |
| optimal | Independently validated schedule with all objective stages proven on the stated candidate set |
| feasible | Validated incumbent, some objective stages unproven |
| infeasible | Proven hard-constraint conflict on complete applicable data |
| unknown | No validated incumbent and no proof, including timeout |
| invalid_input / incomplete_data | Invalid fields or insufficient information for the requested checks |
| error | Internal model or validation failure. Suppress invalid output and identify failed checks. |
| not_attempted | Alternative only, with a reason |

Coverage (all, partial or none) is separate from status. For each day return modeled departure and finish, ordered visits with parent and variant IDs, arrival, waiting, start, duration and finish, legs including both boundaries, daily totals and missing-data flags. List omitted activities with priority, variant estimates or ranges and supported reasons. Report objective tuple, budget, active stage and bound when available. Do not invent precise exclusion reasons.

The independent validator reconstructs legs from ordered visits and the input matrix. Recompute endpoint accounting, times, locks, eligibility, visit counts, protection, resource totals and objective tuple without solver variables or solver constraint helpers. Check the correct policy for original versus alternative. A failed check is an internal error, never evidence of user infeasibility. The validator checks feasibility and arithmetic, not optimality. Use tiny exhaustive cases for the latter. See [OR-Tools solver statuses](https://developers.google.com/optimization/cp/cp_solver).

## Acceptance and comparison

- Reproduce the worked request and fallback example. Check objective tuples and feasibility, allowing equivalent schedules. Corrupt a return leg, a variant, a locked minute and a protected visit separately and require validator rejection.
- Exercise empty activities, asymmetric travel, all four endpoint combinations, impossible legs, shared trailheads, point-to-point hikes, exact boundaries, zero-minute visits, disconnected cycles, optional locks, independent caps, missing filter data and malformed inputs.
- Verify joint assignment with two 120-minute days at one location. A 120-minute activity is free to move. Two 60-minute activities are locked to day one. All three must fit by moving the long one to day two.
- Check that an unrated museum stays eligible, an unrated hike is withheld under an active difficulty cap and an unassessed required hike prevents a fallback even with a separately proven conflict. No active filters or caps means no data-based exclusion.
- Use deterministic simulated stage outcomes for timeouts before any incumbent, between stages and before fallback. Confirm no silent relaxation, loss of incumbent or unsupported proof. Verify a complete but nonoptimal schedule can be feasible and an optimal partial wishlist is valid.
- Exhaustively enumerate feasible subsets, variants, day assignments, orders and bounded minute choices on tiny synthetic fixtures. Compare optimal tuples and infeasibility separately. Keep domains tiny enough to enumerate independently. Benchmark Routing on the common fixed-duration subset with identical constraints and scoring. Label unsupported cases rather than weakening inputs.
- Benchmark reproducible 15/3, 25/5 and 40/7 activity/day fixtures at 10 and 30 seconds. Record hardware, versions, seed, worker count, time to first feasible solution, total runtime, validated objective tuple, bounds and proof status. No performance guarantee. Zero invalid schedules is required.

## Deferred work

Activity windows beyond exact locks, daylight, closures, work blocks, breaks, precedence rules, shared trail geometry, live transport, fatigue, preferred physical targets, mode selection and multi-park overnight decisions are later work. Validate a small Zion dataset before relying on real itineraries. Keep input provenance, missing data and unmodeled access constraints visible.
