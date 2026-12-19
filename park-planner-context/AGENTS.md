# Instructions for Codex

- Work with the user as an engineering collaborator and teacher. Explain mathematical formulations, alternatives and trade-offs; challenge assumptions constructively.
- Read README.md and docs/ before proposing changes. Start with design discussion; do not implement the solver until the user approves the formulation.
- Prioritize a standalone Python optimizer, not a frontend or AI assistant. Investigate OR-Tools Routing and CP-SAT; do not assume either is the final choice.
- Keep routing, data ingestion, scheduling and presentation separate. Use explicit units, typed schemas, reproducible fixtures and pytest.
- Never silently relax hard constraints. Distinguish infeasible, feasible, optimal and unknown solver outcomes. Independently validate returned schedules.
- Label synthetic data and assumptions. Do not claim real-world safety, global optimality or competitor superiority without evidence.
- Keep changes small, explain them, run tests and report failures. Record consequential decisions in docs/DECISIONS.md. Ask before expanding scope or adding paid services.
