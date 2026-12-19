# Park optimizer 0.1 — fixed-duration trips

[Long-term design](2026-12-18-park-optimizer-design.md) · [Release roadmap](../../ROADMAP.md)

## Decision and scope

This is the implementation contract for 0.1. The larger design describes future releases. A traveler wants to know which wishlist activities fit across several days, in which order, and how many minutes they will spend traveling. Use one park, synthetic travel times, known endpoints and fixed durations. Show omissions. A result is conditional on the inputs and cannot establish real-world access or safety.

**Chosen approach.** Model activity choice and routing jointly in Python with OR-Tools CP-SAT. With fixed durations, static travel and no stop-specific windows, we can add up each day's minutes and derive exact start times afterward. This avoids optimizing redundant clock variables. Introduce time variables in 0.2. Use a single-day instance as the first test of the same model.

**Alternatives.** Optimizing days independently can spend scarce time on an activity that fits another day and strand a required hike. OR-Tools Routing has built-in routes but needs careful penalty scaling to respect priority. Compare it later on identical fixtures. Use exhaustive enumeration now as an independent reference for tiny trips.

## Request and worked example

One UTF-8 JSON object on standard input. This complete synthetic example is the reference fixture.

```json
{
  "version": "0.1",
  "location_ids": ["base", "ridge", "lake"],
  "travel_min": [[0, 10, 12], [20, 0, 13], [8, 14, 0]],
  "days": [
    {"id": "fri", "earliest_min": 480, "latest_min": 600, "start": "base", "end": "base"},
    {"id": "sat", "earliest_min": 540, "latest_min": 630, "start": "base", "end": "base"}
  ],
  "activities": [
    {"id": "hike", "entry": "ridge", "exit": "ridge", "duration_min": 90, "required": true},
    {"id": "walk", "entry": "lake", "exit": "lake", "duration_min": 50, "priority": "high"},
    {"id": "photo", "entry": "lake", "exit": "lake", "duration_min": 20},
    {"id": "shop", "entry": "lake", "exit": "lake", "duration_min": 30, "priority": "low"}
  ]
}
```

| Day | One optimal route | Activity minutes | Travel minutes |
| --- | --- | ---: | ---: |
| Friday | 08:00 base → 08:10 hike → 10:00 base | 90 | 30 |
| Saturday | 09:00 base → 09:12 walk → 10:02 photo → 10:30 base | 70 | 20 |

The hike requires all 120 minutes on Friday. Saturday has 70 minutes after travel, so walk plus photo earns 15 points. Shop is omitted. Reversing the two lake visits is equally good. Expected totals are 15 optional points and 50 travel minutes.

- All fields required except activity `required` (default false) and `priority` (default medium). Weights are high 10, medium 5, low 2. They add up. Two medium activities tie one high. Required activities earn no optional points.
- Require unique nonblank string IDs per collection, at least one location and one day. Preserve day order. Empty activity lists are legal. Use strict types and reject unknown fields, unknown references and unsupported versions. Never silently discard a future constraint.
- Use integer local minutes. Require 0 ≤ earliest_min < latest_min ≤ 1440 and duration_min ≥ 0. No overnight travel. Every matrix row is an origin, columns are destinations in location_ids order. Require a square matrix of nonnegative integer minutes with zero diagonal. No unknown or unreachable legs in this release. Reject any duration or leg above 1440 as outside the prototype input range.
- Distinct activities can share locations. Entry and exit may differ. Assume travel is possible as supplied, with no vehicle retrieval. No route continuity requirements between days.

## Model

For each activity i and day d, y[i,d] means scheduled. For each possible leg a → b, x[a,b,d] means taken. Both are binary.

1. Across days, Σ y[i,d] equals 1 for required activities and is at most 1 otherwise.
2. Use separate logical start S and finish E for each day, even at the same base. Build a circuit with real arcs S → i, i → j for distinct visits, i → E and S → E. Force a bookkeeping E → S arc. A visit's self-loop equals 1 − y[i,d]. The circuit prevents disconnected visits even with zero-minute legs. Exclude bookkeeping and loops from costs and output.
3. Travel c[a,b] runs from exit(a) to entry(b), substituting day endpoints at the boundaries. An empty day travels directly from start to end. If the direct leg does not fit, still consider routes via activities. The matrix need not satisfy the triangle inequality.
4. For each day enforce Σ duration[i] y[i,d] + Σ c[a,b] x[a,b,d] ≤ latest_min − earliest_min over real legs. Set departure to earliest_min. Each visit starts immediately after its incoming leg. Include travel to the end location. Finishing exactly on time is allowed.
5. Maximize optional points P = Σ weight[i] y[i,d] over optional visits. After proving P optimal, require P = P* and minimize T = Σ c[a,b] x[a,b,d] over all days. No waiting, buffer or comfort objective. Ties on both components can return any matching route.

## Result and failure behavior

Use a shared 10-second monotonic search budget across both solves, passing only remaining seconds. No positive gap tolerance. Preserve the best independently validated candidate by (higher P, lower T). Do not start travel optimization without proof of P. Skip stage two if no time remains. A feasible incumbent survives a later timeout. A contradictory infeasibility after fixing a proven attainable score is an internal error.

Print one JSON object with `version`, `status`, `points_proven`, `travel_proven`, `elapsed_s`, `issues` (list of strings) and `schedule` (object or null). Proof flags refer to objectives, initially false. A schedule has `points`, `travel_min`, `omitted` (IDs in input order) and `days` in input order. Each day has `id`, `departure_min`, `finish_min`, `visits` and `legs_min`. Visits have `id`, `start_min` and `end_min`. Leg minutes include both boundaries, exactly one more leg than visits.

| Status | Contract |
| --- | --- |
| optimal | Both stages proven, schedule present |
| feasible | Valid schedule, one or both objectives unproven |
| infeasible | Original model proven impossible, no schedule |
| unknown | No incumbent or proof before timeout, no schedule |
| invalid_input | Malformed or out-of-scope request, list issues |
| error | Model, solver or validator failure, suppress schedule |

Run as `python -m park_optimizer`. Exit 0 for solver outcomes, 2 for invalid input and 1 for internal errors. Reserve stderr for diagnostics. Never relax a requirement, generate an alternative or claim why a specific optional visit was omitted.

## Quality bar

Validate every returned candidate independently using the request and output only. Recompute all legs, times, day sequence, uniqueness, required coverage, omissions and scores. Do not reuse solver constraints or schedule assembly. Validation cannot prove optimality.

Use pytest and a separate tiny exhaustive reference that permutes subsets and splits them among days including empty routes. Compare objective pairs and infeasibility, never exact tie order. Require the worked example, asymmetric return, shared and distinct endpoints, a greedy failure, zero-time visits, empty days, priority ties, bad input, corrupted output and deterministic timeout simulations. Tests require no network. Record runtime for experiments without promising 40 activities in ten seconds.
