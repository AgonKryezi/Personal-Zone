# Modify Docker Checklist

## Inspect First

- `docker ps` or Compose service status
- current image tag or digest
- `docker inspect` details that matter for ports, mounts, env vars, and restart policy
- recent logs
- source files that define the workload

## Risk Checks

- Will the change interrupt traffic?
- Will container recreation be required?
- Are volumes changing or being removed?
- Are published ports changing?
- Are secrets involved?
- Is the current image reproducible from source?

## Preferred Modification Pattern

1. inspect
2. identify source of truth
3. edit config or build inputs
4. validate config
5. ask for approval if runtime impact exists
6. rebuild or recreate
7. verify state and logs

## Example Requests

- "Change this container from port 8080 to 9090."
- "Add a volume for persistent uploads."
- "Update the Dockerfile to use Python 3.12 and redeploy."
- "Modify this existing image workflow so the container starts with a different command."
