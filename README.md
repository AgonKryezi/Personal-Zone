# Kryezi Site Publisher

Restricted MCP tooling for publishing an existing server directory as a Dockerized site on `192.168.178.42`.

The service is designed for a ChatGPT Workspace Agent connected through OpenAI Secure MCP Tunnel. It does not expose an arbitrary shell command. A deployment:

1. validates a source directory against an explicit allowlist;
2. requires a `Dockerfile` and determines its single exposed container port;
3. allocates the next free host port, starting at `8084`, using both Docker and Caddy state;
4. builds and starts the container on `127.0.0.1` only;
5. adds `<site>.kryezi.server` to Caddy and Pi-hole through a narrowly scoped root helper;
6. verifies HTTP and DNS state and returns rollback information.

## Safety model

- `inspect_server` and `plan_site` are read-only.
- `deploy_site` and `rollback_site` are marked destructive and should use ChatGPT's **Ask before making changes** permission.
- Plans expire after 15 minutes and are rejected when the selected port or domain is no longer available.
- Source paths must resolve below `KRYEZI_ALLOWED_SOURCE_ROOTS` and may not escape through symlinks.
- Containers bind to loopback, so Caddy is the only LAN-facing entry point.
- The MCP process runs as `kryezi-server`; only `kryezi-site-routing` runs through `sudo`.
- The root helper accepts only validated site slugs and ports. It cannot run caller-provided commands.

Review the Dockerfile in every source directory. Docker builds can execute code and can include files from their build context.

## Repository layout

- `src/kryezi_site_publisher/` — MCP server and deployment logic
- `root-helper/kryezi-site-routing` — root-only transactional Caddy/Pi-hole helper
- `deploy/` — installer, sudoers rule, and tunnel service template
- `AGENTS.md` — repository-local agent routing
- `skills/docker/` — parent Docker agent and the nested `/budgetmod` subagent
- `skills/createdocker/`, `skills/modifydocker/`, and `skills/test/` — standalone Docker routes
- `AGENT_INSTRUCTIONS.md` — Workspace Agent instructions
- `tests/` — unit tests for validation and allocation logic

## Budget modification subagent

Use the dedicated budget-site agent with a direct instruction:

```text
/budgetmod [give instructions for how you want the budget site to be modified]
```

For example:

```text
/budgetmod Make the expense cards easier to use on iOS. Keep all existing data and ask before redeploying.
```

The `/budgetmod` subagent is nested under the parent Docker agent. It inspects the current `budget-app` workload, modifies the durable budget-site source, validates the requested behavior, and asks for approval before any live container recreation. Its Codex skill identifier remains `$budgetmod`.

## Local development

Python 3.10 or newer is required. The server currently has Python 3.14.

```bash
python3 -m venv .venv
.venv/bin/pip install -e '.[dev]'
env PYTHONPATH=src .venv/bin/python -m unittest discover -s tests -v
```

Run the MCP server over stdio:

```bash
export KRYEZI_ALLOWED_SOURCE_ROOTS=/home/kryezi-server
export KRYEZI_ROUTING_HELPER=/usr/local/sbin/kryezi-site-routing
.venv/bin/kryezi-site-publisher
```

No secret belongs in this repository. Secure MCP Tunnel's runtime API key must be stored in a root-readable systemd environment file.

## Server installation

Copy this repository to the server, then run the installer from its root:

```bash
sudo deploy/install.sh
```

The installer intentionally does not install OS packages or configure Secure MCP Tunnel. On this server, `python3-pip` and `python3-venv` are currently absent; install them first through the normal OS administration process.

Set the allowed roots in `/etc/kryezi-site-publisher.env`. Use the narrowest directories that contain deployable sites:

```text
KRYEZI_ALLOWED_SOURCE_ROOTS=/home/kryezi-server/OneDrive/Budged Planner/BudgetWebsite
```

Multiple roots use the platform path separator (`:` on Linux).

## Secure MCP Tunnel

Create a tunnel in OpenAI Platform settings and keep the MCP private. The tunnel client can launch this stdio server directly:

```bash
tunnel-client init \
  --sample sample_mcp_stdio_local \
  --profile kryezi-site-publisher \
  --tunnel-id tunnel_REPLACE_ME \
  --mcp-command "/opt/kryezi-site-publisher/.venv/bin/kryezi-site-publisher"

tunnel-client doctor --profile kryezi-site-publisher --explain
tunnel-client run --profile kryezi-site-publisher
```

See the [OpenAI Secure MCP Tunnel guide](https://developers.openai.com/api/docs/guides/secure-mcp-tunnels).

## Workspace Agent setup

The agent draft is configured separately from this repository. In ChatGPT:

1. enable Developer mode;
2. create a developer-mode app using **Tunnel**;
3. select the configured tunnel and verify the four tools;
4. attach that app to the Workspace Agent;
5. set the app permission to **Ask before making changes**;
6. publish only after a successful plan-only test.

The Workspace Agents connector cannot attach a custom MCP app automatically, so this final attachment is an Agent Studio step.

## Example interaction

```text
Publish /home/kryezi-server/sites/example as example.kryezi.server.
```

The agent must call `plan_site`, show the planned image/container/ports and warnings, wait for approval, and only then call `deploy_site` with the returned plan ID.
