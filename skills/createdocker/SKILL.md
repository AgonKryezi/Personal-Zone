---
name: createdocker
description: Design and create new Dockerized services, including `Dockerfile`, `.dockerignore`, Compose services, environment templates, and first-run deployment steps. Use when a request asks to create a new container, containerize an app, expose ports, define volumes, add healthchecks, or prepare a new Docker workload from scratch.
---

# Create Docker

## Overview

Use this skill to create a new Docker workload from source code or runtime requirements. Prefer reproducible configuration files over one-off `docker run` commands, and leave the user with a clear build, run, and verification path.

## Workflow

1. Gather the minimum required inputs:
   - app or source path
   - service name
   - runtime or base image preference
   - container port
   - host port needs
   - required environment variables
   - volumes or bind mounts
   - network expectations
2. Inspect the source before choosing a Docker approach:
   - entrypoint or startup command
   - package manager and lockfiles
   - build artifacts
   - existing `.env`, `Dockerfile`, or Compose files
3. Prefer the simplest reproducible setup that fits the workload:
   - single `Dockerfile` for one service
   - Compose when the service depends on databases, caches, sidecars, or explicit networking
4. Create or update the core files as needed:
   - `Dockerfile`
   - `.dockerignore`
   - `compose.yaml` or `docker-compose.yml`
   - `.env.example`
5. Add production-sane defaults where appropriate:
   - pinned or well-defined base images
   - non-root user when practical
   - explicit working directory
   - deterministic install steps
   - healthcheck when the service has a meaningful readiness condition
   - restart policy for long-running services
6. Before running anything, summarize:
   - files to be created
   - image and service names
   - published ports
   - mounts
   - env vars expected from the user
   - risks or open assumptions
7. If execution is requested, build and validate the configuration, then report the exact commands and outcomes.

## Guardrails

- Prefer Compose as the source of truth for long-running services.
- Do not hardcode secrets into committed files.
- Do not publish ports that the user did not ask for.
- Do not assume persistent storage is unnecessary for stateful services.
- Do not choose `latest` tags casually when a more stable version target is available.
- Do not create a broad build context without also adding a `.dockerignore`.
- If the app already has container files, treat the request as a modification task and switch to `/modifydocker`.

## Deliverables

- A runnable container definition.
- Minimal environment template files when secrets or configuration are required.
- Clear start and verification commands.
- Notes on any assumptions the user must confirm.

## Reference

Read [references/checklist.md](references/checklist.md) for the creation checklist and common output patterns.
