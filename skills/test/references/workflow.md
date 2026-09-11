# Test Skill Workflow Reference

## Tool Contract

- `inspect_server`: read current deployments, reserved ports, and capacity. Use for status and discovery questions.
- `plan_site`: create a time-limited deployment plan. Use before every deployment and again whenever inputs change.
- `deploy_site`: execute an approved deployment by `plan_id`.
- `rollback_site`: remove the deployed route, DNS entry, and running container for a published site after explicit approval.

## Approval Rules

- Show the exact `plan_id` details before deployment.
- Ask for approval after planning and before calling `deploy_site`.
- If the plan expires or any input changes, create a new plan and ask again.
- Before rollback, identify the container, route, DNS entry, and retained image that will be affected.

## Warnings To Surface

- The Dockerfile exposes zero ports or more than one port.
- The build context is broad or lacks a `.dockerignore`.
- The requested slug conflicts with an existing deployment.
- The source path is outside the configured allowlist.
- The plan is near expiry or already stale.

## Example Triggers

- "Publish `/home/kryezi-server/sites/test` as `test.kryezi.server`."
- "Check whether there is room to deploy another site."
- "Plan a deployment for this directory but do not apply it yet."
- "Roll back the `test` deployment."
