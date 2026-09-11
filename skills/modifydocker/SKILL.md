---
name: modifydocker
description: Inspect and modify existing Docker workloads by updating their source-of-truth configuration, rebuilding images, and safely redeploying services. Use when a request asks to change a running container, adjust ports, mounts, env vars, Dockerfiles, Compose services, image tags, startup commands, or other existing Docker image or deployment behavior.
---

# Modify Docker

## Overview

Use this skill to change an existing Docker workload without losing track of how it is managed. Inspect the running state first, find the source of truth, edit that configuration, then rebuild or recreate only with the user’s approval when service interruption is possible.

## Workflow

1. Inspect the current workload before proposing edits:
   - running container or Compose service names
   - current image and tag
   - published ports
   - volumes and bind mounts
   - restart policy
   - health status and recent logs
2. Determine the source of truth:
   - Compose file
   - `Dockerfile`
   - deployment script
   - manual `docker run` invocation
3. Explain the modification path before changing files:
   - what config or source file will change
   - whether a rebuild is required
   - whether a restart or recreate is required
   - what user-visible impact is expected
4. Prefer durable changes:
   - update `Dockerfile`, Compose, env templates, or app config
   - rebuild the image if the image contents must change
   - recreate the container only after approval when downtime is possible
5. Treat image edits correctly:
   - images are immutable
   - "modify an image" means changing build inputs, rebuilding, retagging, and redeploying
   - if only a running container exists and no build source is available, state that limitation clearly
6. After changes, verify:
   - config renders correctly
   - container starts cleanly
   - healthchecks or readiness succeed
   - expected ports are listening
   - logs do not show immediate regressions

## Guardrails

- Ask for explicit approval before stopping, recreating, removing, or replacing a running container.
- Do not delete volumes, networks, or images unless the user explicitly asks.
- Do not edit generated containers in place when the real source of truth is available elsewhere.
- Do not silently change image tags, restart policies, or port bindings.
- Do not claim persistence is safe if volume mappings are changing.
- If the user actually needs a brand new workload, switch to `/createdocker`.

## Response Shape

- Start with the current state.
- Then show the planned file or config changes.
- Call out rebuild, restart, or recreate requirements explicitly.
- End with a direct approval question before disruptive execution.

## Reference

Read [references/checklist.md](references/checklist.md) for inspection prompts, risk checks, and common modification scenarios.
