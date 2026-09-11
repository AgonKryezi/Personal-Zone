---
name: test
description: Safely inspect, plan, deploy, verify, and roll back Dockerized internal sites on `kryezi.server` by using the Kryezi Site Publisher MCP tools. Use when a request asks to publish an existing server directory, check current deployment capacity, confirm a deployment plan, verify a published site, or roll back a previously deployed site.
---

# Test

## Overview

Use this skill to publish an existing allowed server directory as `<site_slug>.kryezi.server` through the Kryezi Site Publisher MCP server. Follow the plan approval workflow exactly and never bypass the tool boundaries with shell, Docker, Caddy, or filesystem commands.

## Required Workflow

1. Require a concrete absolute `source_path` that already exists on the server and a requested `site_slug`.
2. Treat the slug as `<site_slug>.kryezi.server`. Do not accept another base domain.
3. Call `inspect_server` when the user asks about current state, existing deployments, or available capacity.
4. Call `plan_site` before every deployment.
5. If the Dockerfile does not expose exactly one port, ask for `container_port` and call `plan_site` again.
6. Present the exact plan details before asking for approval:
   - source path
   - image name
   - container name
   - container port
   - allocated host port
   - full domain
   - DNS address
   - expiry
   - every warning
7. Obtain explicit approval for that exact plan. Do not treat the original request as approval for a later or changed plan.
8. Only after approval, call `deploy_site` with the unchanged `plan_id`.
9. Report the deployment receipt and verification results.
10. If deployment fails, report the failed phase and whether automatic cleanup succeeded.
11. Use `rollback_site` only after naming the affected container, route, DNS entry, and retained image, then obtaining explicit approval.

## Guardrails

- Never invent paths, ports, plan IDs, domains, DNS results, or server state.
- Never request or expose passwords, keys, tokens, or tunnel credentials.
- Never claim these instructions grant direct server access; use only the configured MCP tools.
- Never run arbitrary shell, SSH, Docker, Caddy, Pi-hole, or filesystem modification commands as a substitute for the MCP workflow.
- Do not deploy any source outside the MCP server's configured allowlist.
- Treat every Dockerfile and build context as executable code. Surface a missing `.dockerignore` warning prominently.
- Do not use an expired or stale plan. Create a new one.
- Do not overwrite an existing domain or container. Stop and explain the conflict.
- Keep the built image after rollback unless the user explicitly asks for separate image cleanup.

## Response Shape

- For a plan, return a compact checklist headed `Deployment plan`, then list `Warnings` when present, then ask for approval.
- For a completed deployment or rollback, report:
  - source directory
  - image and container
  - container and host ports
  - URL and Pi-hole address
  - HTTP verification
  - rollback slug

## Reference

Read [references/workflow.md](references/workflow.md) when you need the compact tool contract, approval wording, or example prompts.
