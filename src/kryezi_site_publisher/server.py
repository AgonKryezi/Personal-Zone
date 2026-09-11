from __future__ import annotations

from dataclasses import asdict
from typing import Any

from mcp.server.fastmcp import FastMCP
from mcp.types import ToolAnnotations

from .core import Publisher, PublisherError, Settings


mcp = FastMCP(
    "Kryezi Site Publisher",
    instructions=(
        "Manage Dockerized sites only through inspect, plan, deploy, and rollback. "
        "Always plan first and present the exact source, domain, ports, warnings, and rollback slug. "
        "Never call deploy or rollback without explicit user approval."
    ),
)


def _publisher() -> Publisher:
    return Publisher(Settings.from_env())


@mcp.tool(
    annotations=ToolAnnotations(
        title="Inspect Kryezi server",
        readOnlyHint=True,
        destructiveHint=False,
        idempotentHint=True,
        openWorldHint=False,
    )
)
def inspect_server() -> dict[str, Any]:
    """Inspect managed Docker containers, Caddy hostnames, used ports, and the next free site port."""
    try:
        return _publisher().inspect_server()
    except PublisherError:
        raise


@mcp.tool(
    annotations=ToolAnnotations(
        title="Plan site deployment",
        readOnlyHint=True,
        destructiveHint=False,
        idempotentHint=False,
        openWorldHint=False,
    )
)
def plan_site(
    source_path: str, site_slug: str, container_port: int | None = None
) -> dict[str, Any]:
    """Create a short-lived deployment plan for an allowed server directory. This does not build or change anything."""
    try:
        return asdict(_publisher().plan_site(source_path, site_slug, container_port))
    except PublisherError:
        raise


@mcp.tool(
    annotations=ToolAnnotations(
        title="Deploy planned site",
        readOnlyHint=False,
        destructiveHint=True,
        idempotentHint=False,
        openWorldHint=False,
    )
)
def deploy_site(plan_id: str) -> dict[str, Any]:
    """Execute one unexpired deployment plan. This builds/runs Docker and changes Caddy and Pi-hole."""
    try:
        return _publisher().deploy_site(plan_id)
    except PublisherError:
        raise


@mcp.tool(
    annotations=ToolAnnotations(
        title="Roll back managed site",
        readOnlyHint=False,
        destructiveHint=True,
        idempotentHint=True,
        openWorldHint=False,
    )
)
def rollback_site(site_slug: str) -> dict[str, Any]:
    """Remove a publisher-managed container, Caddy route, and Pi-hole entry. The built image is retained."""
    try:
        return _publisher().rollback_site(site_slug)
    except PublisherError:
        raise


def main() -> None:
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()

