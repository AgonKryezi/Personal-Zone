# Personal-Zone Agent Routing

Use the repository-local Docker agent and its routes for Docker work. Read the selected skill completely before taking task actions, including each reference that the skill marks as required.

## Docker Routes

- `/docker` — classify a Docker request and select the correct repository route.
- `/createdocker` — create a new Dockerized workload.
- `/modifydocker` — modify any existing Docker workload that does not have a more specific route.
- `/budgetmod` — modify, test, rebuild, or redeploy the existing Home Budget Planner.
- `/test` — publish or roll back an internal `kryezi.server` site through the restricted publisher workflow.

The parent Docker agent lives at `skills/docker/SKILL.md`. Its dedicated budget subagent lives at `skills/docker/subagents/budgetmod/SKILL.md`. An explicitly named route takes precedence; route budget-site work to `/budgetmod` rather than the generic `/modifydocker` flow.

## Repository Structure

- `skills/docker/SKILL.md` — parent Docker routing, operational safety, and response requirements.
- `skills/docker/agents/openai.yaml` — parent Docker agent metadata.
- `skills/docker/subagents/budgetmod/` — the `/budgetmod` subagent, metadata, and required references.
- `skills/<route>/` — standalone route skills such as `/createdocker`, `/modifydocker`, and `/test`.

## Shared Rules

- Inspect live state and identify durable source before editing.
- Preserve unrelated user changes and honor explicit scope exclusions.
- Ask before interrupting or recreating a live service unless the user already approved that exact target and impact.
- Never delete persistent state, images, volumes, or networks without explicit authorization.
- Verify builds, health, logs, ports, readiness, and rollback information after deployment.
