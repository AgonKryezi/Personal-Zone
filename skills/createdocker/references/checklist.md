# Create Docker Checklist

## Inputs To Confirm

- service name
- source path
- runtime or framework
- exposed container port
- desired host port
- stateful or stateless workload
- required volumes
- required environment variables
- any reverse proxy or domain expectations

## Files To Consider

- `Dockerfile`
- `.dockerignore`
- `compose.yaml`
- `.env.example`
- service-specific config files such as nginx, caddy, supervisor, or app startup scripts

## Good Defaults

- keep images small and explicit
- copy dependency manifests before full source when build caching matters
- use `exec` form for `CMD` or `ENTRYPOINT`
- expose only the actual app port
- mount named volumes for persistent data
- include healthchecks for HTTP apps and databases when practical

## Example Requests

- "Create a Docker setup for this Node app and expose it on port 3000."
- "Containerize this Python API with Compose and a Postgres service."
- "Make a Dockerfile for this static site and serve it with nginx."
