# Optimizer design — proposal for review

## Problem
A variant of multi-route orienteering with time windows and resource constraints. Each day is a route with its own start/end nodes and availability. If every activity is mandatory, the problem resembles a multi-day vehicle routing problem with time windows. No generative AI is needed.

## Initial input contract (illustrative JSON)
```json
{
  "activities": [
    {"id":"a", "name":"Synthetic hike", "duration_min":90, "priority":10, "required":false},
    {"id":"b", "name":"Synthetic overlook", "duration_min":30, "priority":5, "required":false}
  ],
  "days": [
    {"id":"day1", "start_min":480, "end_min":720, "start_node":"base", "end_node":"base"},
    {"id":"day2", "start_min":540, "end_min":720, "start_node":"base", "end_node":"base"}
  ],
  "node_ids":["base","a","b"],
  "travel_min":[[0,20,10],[20,0,15],[10,15,0]]
}
```
Minutes are local minutes from midnight for this prototype; dates/time zones and overnight trips are later extensions. Matrix is directed, nonnegative, with zero diagonal; explicitly model unreachable arcs later (never treat them as zero). Activity IDs initially double as routing nodes; later separate activities from access points. Validate IDs, dimensions, windows, priorities and units.

## Candidate mathematical formulation
Let x[i,j,d] indicate traversing arc i→j on day d; y[i,d] indicate visiting activity i on day d; t[i,d] be its start time. Use distinct logical start/end depot nodes per day even if they share a physical location. Enforce flow conservation, one route per day (empty allowed), at most one visit per activity across all days, and required activities exactly once. Prevent disconnected subtours explicitly or via a routing solver. Time propagation for active arcs: t[j,d] ≥ t[i,d] + service[i] + travel[i,j]. Include return travel, waiting, day bounds and activity windows. Use conditional constraints or valid bounded big-M values. Later add sum(distance[i]*y[i,d]) and sum(gain[i]*y[i,d]) limits, dependencies and fixed bookings. Shared segments invalidate simple additive resource estimates and are deferred.

## Objective proposal
First maximize sum(priority[i]*y[i,d]); then, among solutions with the best achieved priority, minimize travel minutes. Consider lexicographic optimization versus a documented weighted objective. If first stage is not proven optimal, label the result accordingly. Later add exertion balance, idle time and scenic preferences; avoid double-counting backtracking and travel without justification. User must approve priority semantics and whether all selected activities are mandatory by default.

## Solver options
OR-Tools Routing: natural multi-route formulation, time dimensions and optional visits with penalties; useful heuristic search, generally not proof of global optimality. CP-SAT: flexible discrete scheduling, conditional constraints and objective bounds; explicit route connectivity required. Compare on identical fixtures before committing. Tiny exhaustive enumeration provides a correctness oracle.

## Output contract
Status (optimal/feasible/infeasible/unknown, plus invalid input separately), per-day ordered activities with arrival/start/end, travel legs, waiting and return time; scheduled priority, travel minutes, unscheduled IDs, assumptions, solver runtime and objective bound/gap when available. Do not invent exact exclusion reasons: distinguish proven infeasibility, objective trade-off and unknown; counterfactual re-solves can support explanations.

## Architecture
Pure optimizer module consumes validated inputs. Routing provider supplies a matrix; synthetic provider first, GIS provider later. Independent schedule validator recomputes times, resource totals, uniqueness and hard constraints. Suggested Python modules: models.py, solver.py, validation.py, objectives.py, routing/base.py, routing/matrix.py. Use Pydantic and pytest if appropriate; CLI JSON in/out; no network dependency for tests.

## Test plan
Empty trip; single activity; asymmetric matrix; return-to-base travel; multiple days where greedy grouping loses; insufficient time; mandatory activity infeasible; optional activities excluded by priority; exact boundary; waiting/time windows; zero-duration activity and subtour prevention; malformed inputs; fixed reservations and resource caps when added. Compare tiny cases against exhaustive search. Benchmark nearest neighbor, greedy priority, geographic clustering + daily routing, and solver on same inputs/objective. Track constraint violations (target zero), priority, count, travel, runtime and gap where available. Real-world validation with a small verified Zion dataset early; no real park durations assumed here.
