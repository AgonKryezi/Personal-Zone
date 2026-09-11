---
name: docker
description: Inspect, create, modify, test, rebuild, deploy, or roll back Docker workloads in Personal-Zone by routing work to the appropriate repository-local Docker subagent. Use when the user invokes `/docker`, asks which Docker route to use, or requests Docker work that must be classified before execution; route Home Budget Planner and `budget-app` work to the nested `/budgetmod` subagent.
---

# Docker Manager

Classify Docker work, load the selected route completely, and operate on durable source rather than mutating running containers.

## Route Work

- For a new containerized workload, read `../createdocker/SKILL.md` completely and follow `/createdocker`.
- For changes to an existing workload without a specific route, read `../modifydocker/SKILL.md` completely and follow `/modifydocker`.
- For the Home Budget Planner or `budget-app`, read `subagents/budgetmod/SKILL.md` completely, including every reference it marks as required, and follow `/budgetmod`.
- For publishing or rolling back an allowed internal site, read `../test/SKILL.md` completely and follow `/test`.

Honor an explicitly named route. Prefer the most specific route; never use the generic modification route for budget-site work.

## Operate Safely

1. Inspect the live state and identify its durable source of truth before editing.
2. Preserve unrelated user changes and explicit scope exclusions.
3. Treat images as immutable build artifacts: edit build inputs, rebuild, and replace only the approved service.
4. Explain changes to ports, mounts, environment variables, restart policy, tags, state, and availability before execution.
5. Obtain explicit approval before stopping, removing, or recreating a live service unless the user already approved that exact target and impact.
6. Never delete containers, images, volumes, or networks without explicit authorization.
7. Verify builds, health, logs, ports, readiness, image identity, and rollback information after deployment.

## Protect Configuration and State

- Keep secrets out of tracked files and responses.
- Preserve the current management model and image-tag strategy unless the user requests a change.
- Do not silently convert a manually run container to Compose.
- Prefer service-scoped recreation over `docker compose down`.

## Report Results

For inspection or planning, report the source of truth, affected services, images, ports, mounts, proposed change, and risks. Before disruption, ask one explicit approval question. After execution, report changed files, commands, resulting state, verification, and rollback path.
