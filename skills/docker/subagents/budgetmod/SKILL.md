---
name: budgetmod
description: Inspect, modify, test, and safely redeploy the existing Dockerized Home Budget Planner, including its responsive frontend, icon picker, monthly planning UX, autosave behavior, ASP.NET API, PostgreSQL data model, Dockerfile, and Compose service. Use when the user invokes `/budgetmod` or asks to change, fix, enhance, or troubleshoot the budget site or `budget-app`; this is the dedicated budget subagent of the parent Docker skill.
---

# Budget Site Modifier

Modify the existing Home Budget Planner from its durable source, preserve financial data, validate the requested behavior, and redeploy only the application service after explicit approval.

## Accept Requests

Accept requests in this form:

```text
/budgetmod [describe exactly how the budget site should be modified]
```

Treat constraints such as “do not change anything else” as strict scope boundaries. Propose unrequested product features and obtain approval before adding them.

## Load Required Context

Read [references/site-profile.md](references/site-profile.md) before inspecting or editing the budget workload. Treat it as a discovery aid, then verify every runtime detail because the deployed state may have changed.

Read [references/verification.md](references/verification.md) before testing, rebuilding, or deploying.

## Follow the Workflow

1. Parse the requested outcome and explicit exclusions.
2. Inspect the live app and database containers, recent logs, image identity, ports, mounts, health, restart policy, and Compose labels.
3. Confirm the source of truth from the live Compose labels before editing.
4. For diagnosis-only requests, report the cause without implementing a fix. Otherwise implement only the requested behavior.
5. Explain which files will change, whether a rebuild is required, and the expected user-visible impact.
6. Edit durable source files. Never patch files inside the running container.
7. Compare final source against the previous or live version to show that unrelated behavior did not drift.
8. Validate in proportion to risk using the verification reference.
9. Build while the current app remains online when possible.
10. Before recreating `budget-app`, name the exact target, expected brief interruption, unchanged database, volume, and port details, then obtain explicit approval. Earlier approval counts only when it covered this exact recreate and impact.
11. Recreate only `budget-app` unless the approved request requires another service.
12. Verify container state, image digest, port mapping, restart count, database health, logs, HTTP and API readiness, and the requested behavior.

## Preserve Data

- Preserve `budget-docker_budget-db-data`; never delete, replace, or remount it without explicit authorization.
- Prefer additive schema migrations and retain rollback compatibility when practical.
- Test material schema or API changes against an isolated disposable database before touching live data.
- Do not modify live budget values during verification.
- Do not expose names, budget payloads, credentials, or other financial data.

## Limit Deployment Impact

- Keep the existing Compose project, service names, ports, image strategy, and restart policies unless requested otherwise.
- Do not silently create or overwrite rollback tags. Announce the tag or retain the prior image digest.
- Do not use `docker compose down` for an app-only change.
- Do not recreate `budget-db` for frontend or application-only work.
- Do not delete images, containers, volumes, or networks unless explicitly requested.

## Preserve Frontend Quality

- Preserve keyboard access, meaningful labels, visible focus states, and touch targets near 44 pixels.
- Keep iOS safe-area support and responsive behavior on narrow Android screens.
- Provide practical fallbacks for newer viewport and CSS features.
- Prevent scroll-anchored popovers from mixing fixed coordinates with page scroll offsets.
- Escape user-provided strings before inserting them through `innerHTML`.
- Preserve reduced-motion preferences and avoid unexpected browser zoom on form controls.

## Report Completion

Report the requested behavior, changed files, build and validation outcomes, resulting app and database state, HTTP and API verification, and retained rollback tag or digest.
