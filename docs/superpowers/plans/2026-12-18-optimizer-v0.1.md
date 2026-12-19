# Park Optimizer 0.1 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Produce a validated multi-day itinerary from the synthetic JSON request, maximizing optional points before minimizing travel.

**Architecture:** Parse strict typed requests. Build one CP-SAT circuit per day and derive times from route order. A separate validator checks schedules before release and an exhaustive test oracle checks tiny optima.

**Tech Stack:** Python, Pydantic 2, OR-Tools CP-SAT, pytest. Prefer an isolated Python 3.12 environment for implementation. Record tested versions.

**Spec:** [Fixed-duration trips](../specs/2026-12-18-optimizer-v0.1.md)

## Global Constraints

- Single park, synthetic data, no network in tests. Use integer local minutes.
- Known endpoints, fixed durations. Weights are high 10, medium 5, low 2. Required activities earn no optional points.
- Use a shared 10-second monotonic search budget across both solves, passing only remaining seconds. No positive gap tolerance.
- Never relax hard constraints. Release only independently validated schedules.
- Run from repository root in the selected virtual environment. Commit only the named files at each checkpoint.

## Review Focus

- Boolean travel minutes and unsupported future constraints must fail validation (1).
- A point-to-point hike's exit determines the next leg (2).
- Empty days with distinct endpoints require travel (3).
- A later timeout must preserve a proven-score incumbent (4).
- Equal-value orders should compare by cost, never by incidental ID order (5).

---

## File map

Create package `park_optimizer/`. Task 1 owns types and the fixture. Task 2 builds and validates timelines in separate modules. Task 3 owns the mathematical model. Task 4 owns search and statuses. Task 5 supplies an independent reference. Task 6 adds the CLI. All tests live under `tests/`.

### 1. Parse the reference request

**Create** `pyproject.toml`, `park_optimizer/__init__.py`, `park_optimizer/models.py`, `examples/weekend.json`, `tests/conftest.py`, `tests/test_models.py`.

**Interfaces** Use the spec's exact fields for Activity, Day, Request, Visit, DaySchedule, Schedule and Result. Export `parse(raw: str) -> Request`. Raise Pydantic ValidationError on invalid JSON or schema. Provide pytest fixtures `raw` (fresh dictionary), `trip` (Request) and `case` (factory described below).

- [ ] Copy the worked JSON verbatim. Write `test_weekend` asserting `trip.activities[2].priority == "medium"` and `trip.activities[0].required is True`. Parameterize `test_invalid` with true as a matrix entry, negative duration, duplicate IDs, missing endpoint, unknown location, nonsquare matrix, nonzero diagonal, unsupported version and a day lock. Assert ValidationError for each.
- [ ] Configure an isolated environment and pyproject dependencies. Run `python -m pytest tests/test_models.py -q` and confirm missing types cause failure.
- [ ] Implement strict models and cross-field checks. In conftest define `case(durations, budgets, *, required=(), priorities=None) -> Request` using one shared location, zero travel, days starting at minute zero and stringified zero-based indices as IDs. Required indices are integers. Use medium by default.
- [ ] Rerun the same command and require all cases to pass.
- [ ] Commit the six files as `Parse strict fixed-duration trip requests`.

### 2. Construct and independently check schedules

**Create** `park_optimizer/timeline.py`, `park_optimizer/validation.py`, `tests/test_validation.py`.

**Interfaces** Consume Request. Export `assemble(trip: Request, routes: list[list[str]]) -> Schedule` in timeline and `validate(trip: Request, schedule: Schedule) -> None` in validation. Raise ValueError on inconsistent schedules.

- [ ] In `test_weekend_timeline`, use routes [["hike"], ["walk", "photo"]]. Assert `(s.points, s.travel_min, s.omitted) == (15, 50, ["shop"])`, Friday legs [10,20], Saturday start minutes [552,602] and finish 630. Check validation succeeds. Change hike exit to lake and assert Friday return is 8. In `test_corrupt` separately mutate return, day order, start, score, omission, repeated ID and missing hike. Require rejection.
- [ ] Run `python -m pytest tests/test_validation.py -q` and confirm missing modules.
- [ ] Implement assembly by walking each route. Independently rebuild expected legs, times, coverage, omissions and totals from the request in validation. Share only schema types. Check every deadline.
- [ ] Rerun the test command and require a pass.
- [ ] Commit these files as `Build and independently validate route timelines`.

### 3. Solve joint feasibility

**Create** `park_optimizer/model.py`, `tests/test_model.py`.

**Interfaces** Consume Request. Export `build(trip: Request) -> RoutingModel` containing CpModel, points and travel expressions, and real-arc indicators. Export `extract(model: RoutingModel, solver: CpSolver) -> list[list[str]]` after a successful solve.

- [ ] Write `test_joint` with `case([60, 40, 100], [100, 100], required=(0,1,2))`. Require all activities, and 100 alone. Also test a 100-minute first day and a 60-minute second day with required [60,100] (first-fit fails), two zero-minute required visits, and a required visit one minute over budget. For empty Friday ending at ridge expect travel 10, infeasible with only 9 available. Check the empty same-base trip costs zero.
- [ ] Run `python -m pytest tests/test_model.py -q` and confirm missing model.
- [ ] Build the spec's circuit per day with forced closure, inactive loops and direct empty path. Link selection to required coverage and impose daily sums. Follow selected arcs from S to E to extract ordered IDs. Test feasibility with CpSolver directly, then assemble and validate every successful route.
- [ ] Rerun the command and require all tests to pass.
- [ ] Commit as `Model connected multi-day routes and required visits`.

### 4. Optimize in two stages and protect incumbents

**Create** `park_optimizer/solver.py`, `tests/test_solver.py`.

**Interfaces** Consume build, extract, assemble and validate. Export `solve(trip: Request, budget_s: float = 10.0) -> Result`. Internally isolate `run_stage(model: RoutingModel, remaining_s: float) -> tuple[str, list[list[str]] | None]` and module-level monotonic clock for controlled tests.

- [ ] Write `test_optimal` asserting weekend status optimal, both proofs true, points 15 and travel 50. To exercise travel ties, use one Friday with two same-priority 90-minute optional activities at ridge and lake. Assert lake wins with 20 travel minutes. Assert a required 121-minute activity in 120 minutes is infeasible.
- [ ] Write `test_deadline` with injected stage outcomes and clock. After score proof at 7 seconds pass only 3 seconds to travel. On travel unknown assert `(r.status, r.points_proven, r.travel_proven) == ("feasible", True, False)` and retained schedule. At 10 seconds skip stage two. On first-stage unknown expect no schedule. On first-stage feasible expect both flags false. On contradictory second-stage infeasibility or validator failure expect error and no schedule.
- [ ] Run `python -m pytest tests/test_solver.py -q` and confirm missing solver.
- [ ] Implement stage orchestration using the shared deadline. Validate each candidate before comparing tuples. Only fix a proven score. Map invalid solver models to error and distinguish that from invalid requests.
- [ ] Rerun the tests and require a pass.
- [ ] Commit as `Maximize optional value then minimize travel within one budget`.

### 5. Cross-check using exhaustive enumeration

**Create** `tests/oracle.py`, `tests/__init__.py`, `tests/test_oracle.py`.

**Interfaces** Consume Request and solve. Export test-only `best(trip: Request) -> tuple[int, int] | None` returning (points, travel) or None for infeasible.

- [ ] Write `test_oracle` asserting `best(trip) == (15, 50)`. Include one high versus two medium visits in one hour using durations [60,30,30] at one location. Expect (10,0) regardless of order. Include infeasible, empty and directed cases. Compare 20 deterministic generated requests, seed 17, at most five activities and two days. Require optimal with matching tuple or infeasible when None.
- [ ] Run `python -m pytest tests/test_oracle.py -q` and confirm missing reference.
- [ ] Enumerate subsets containing required IDs, permutations and weak day splits. Sum directed legs and durations directly, retaining the best feasible pair. Import no model, assembly or validation helpers.
- [ ] Rerun all tests with `python -m pytest -q`. Investigate any disagreement before proceeding.
- [ ] Commit as `Check small trip optima against exhaustive enumeration`.

### 6. Deliver the JSON command

**Create** `park_optimizer/__main__.py`, `tests/test_cli.py`, `docs/optimizer-quickstart.md`.

**Interfaces** Consume parse and solve. Export `main() -> int` using stdin and stdout. Invoke via `python -m park_optimizer`.

- [ ] In `test_cli`, use subprocess with the current interpreter. Assert one parseable JSON result and exit 0 for the weekend (15,50) and for infeasibility (null schedule). Assert exit 2 and invalid_input for malformed JSON and unsupported fields. Simulate an internal failure in-process and assert exit 1, error and null schedule.
- [ ] Run `python -m pytest tests/test_cli.py -q` and verify missing entry point.
- [ ] Implement the CLI with UTF-8 streams and no stdout logs. Document tested versions, environment setup, synthetic assumptions, statuses and the PowerShell invocation below.
- [ ] Run `python -m pytest -q` and `Get-Content -Raw examples/weekend.json | python -m park_optimizer`. Require all tests green and an optimal 15-point, 50-minute result. Record runtime without setting a timing assertion.
- [ ] Commit as `Expose validated itineraries through a JSON CLI`. Check `git status --short` for unrelated changes and leave them untouched.
