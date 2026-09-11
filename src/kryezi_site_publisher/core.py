from __future__ import annotations

import hashlib
import json
import os
import re
import secrets
import subprocess
import time
import urllib.error
import urllib.request
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any, Iterable


SLUG_RE = re.compile(r"^[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?$")
DOCKER_PORT_RE = re.compile(r"(?:127\.0\.0\.1|0\.0\.0\.0|\[::\])?:(\d+)->")
CADDY_PORT_RE = re.compile(r"reverse_proxy\s+(?:localhost|127\.0\.0\.1):(\d+)")
CADDY_HOST_RE = re.compile(r"(?m)^([a-z0-9][a-z0-9-]*\.kryezi\.server)\s*\{")
EXPOSE_RE = re.compile(r"^\s*EXPOSE\s+(.+?)\s*$", re.IGNORECASE)


class PublisherError(RuntimeError):
    """Expected, user-actionable deployment error."""


@dataclass(frozen=True)
class Settings:
    allowed_source_roots: tuple[Path, ...]
    base_domain: str = "kryezi.server"
    server_ip: str = "192.168.178.42"
    first_site_port: int = 8084
    last_site_port: int = 8999
    caddyfile: Path = Path("/etc/caddy/Caddyfile")
    routing_helper: Path = Path("/usr/local/sbin/kryezi-site-routing")
    state_dir: Path = Path.home() / ".local/state/kryezi-site-publisher"
    plan_ttl_seconds: int = 900
    command_timeout_seconds: int = 1800

    @classmethod
    def from_env(cls) -> "Settings":
        raw_roots = os.environ.get("KRYEZI_ALLOWED_SOURCE_ROOTS", "")
        roots = tuple(Path(item).expanduser() for item in raw_roots.split(os.pathsep) if item.strip())
        return cls(
            allowed_source_roots=roots,
            base_domain=os.environ.get("KRYEZI_BASE_DOMAIN", "kryezi.server"),
            server_ip=os.environ.get("KRYEZI_SERVER_IP", "192.168.178.42"),
            first_site_port=int(os.environ.get("KRYEZI_FIRST_SITE_PORT", "8084")),
            last_site_port=int(os.environ.get("KRYEZI_LAST_SITE_PORT", "8999")),
            caddyfile=Path(os.environ.get("KRYEZI_CADDYFILE", "/etc/caddy/Caddyfile")),
            routing_helper=Path(
                os.environ.get("KRYEZI_ROUTING_HELPER", "/usr/local/sbin/kryezi-site-routing")
            ),
            state_dir=Path(
                os.environ.get(
                    "KRYEZI_STATE_DIR",
                    str(Path.home() / ".local/state/kryezi-site-publisher"),
                )
            ),
        )


@dataclass(frozen=True)
class DeploymentPlan:
    plan_id: str
    created_at: int
    expires_at: int
    source_path: str
    dockerfile_sha256: str
    slug: str
    domain: str
    image_name: str
    container_name: str
    host_port: int
    container_port: int
    server_ip: str
    warnings: tuple[str, ...]


def validate_slug(slug: str) -> str:
    normalized = slug.strip().lower()
    if not SLUG_RE.fullmatch(normalized):
        raise PublisherError(
            "Site slug must contain only lowercase letters, digits, and internal hyphens; "
            "it must start and end with a letter or digit."
        )
    return normalized


def _is_relative_to(path: Path, root: Path) -> bool:
    try:
        path.relative_to(root)
        return True
    except ValueError:
        return False


def resolve_source_path(source_path: str, roots: Iterable[Path]) -> Path:
    resolved_roots = tuple(root.resolve(strict=True) for root in roots)
    if not resolved_roots:
        raise PublisherError("KRYEZI_ALLOWED_SOURCE_ROOTS is empty; deployment is disabled.")
    candidate = Path(source_path).expanduser().resolve(strict=True)
    if not candidate.is_dir():
        raise PublisherError(f"Source path is not a directory: {candidate}")
    if not any(_is_relative_to(candidate, root) for root in resolved_roots):
        raise PublisherError("Source path is outside the configured allowed source roots.")
    dockerfile = candidate / "Dockerfile"
    if not dockerfile.is_file():
        raise PublisherError(f"No Dockerfile found at {dockerfile}")
    return candidate


def parse_exposed_ports(dockerfile_text: str) -> set[int]:
    ports: set[int] = set()
    for line in dockerfile_text.splitlines():
        match = EXPOSE_RE.match(line)
        if not match:
            continue
        for token in match.group(1).split():
            raw_port = token.split("/", 1)[0]
            if raw_port.isdigit():
                port = int(raw_port)
                if 1 <= port <= 65535:
                    ports.add(port)
    return ports


def determine_container_port(dockerfile_text: str, requested_port: int | None) -> int:
    if requested_port is not None:
        if not 1 <= requested_port <= 65535:
            raise PublisherError("Container port must be between 1 and 65535.")
        return requested_port
    exposed = parse_exposed_ports(dockerfile_text)
    if len(exposed) != 1:
        detail = "none" if not exposed else ", ".join(str(port) for port in sorted(exposed))
        raise PublisherError(
            f"Dockerfile exposes {detail}; provide container_port explicitly unless exactly one port is exposed."
        )
    return next(iter(exposed))


def parse_used_ports(docker_output: str, caddy_text: str) -> set[int]:
    ports = {int(match) for match in DOCKER_PORT_RE.findall(docker_output)}
    ports.update(int(match) for match in CADDY_PORT_RE.findall(caddy_text))
    return ports


def choose_next_port(used_ports: set[int], first: int = 8084, last: int = 8999) -> int:
    for port in range(first, last + 1):
        if port not in used_ports:
            return port
    raise PublisherError(f"No free site port is available between {first} and {last}.")


def parse_caddy_hosts(caddy_text: str) -> set[str]:
    return set(CADDY_HOST_RE.findall(caddy_text))


class Publisher:
    def __init__(self, settings: Settings):
        self.settings = settings

    def _run(self, args: list[str], *, timeout: int | None = None) -> str:
        try:
            completed = subprocess.run(
                args,
                check=True,
                capture_output=True,
                text=True,
                timeout=timeout or self.settings.command_timeout_seconds,
                env={**os.environ, "LC_ALL": "C"},
            )
        except FileNotFoundError as exc:
            raise PublisherError(f"Required command is unavailable: {args[0]}") from exc
        except subprocess.TimeoutExpired as exc:
            raise PublisherError(f"Command timed out: {args[0]}") from exc
        except subprocess.CalledProcessError as exc:
            message = (exc.stderr or exc.stdout or str(exc)).strip()
            raise PublisherError(f"Command failed ({args[0]}): {message}") from exc
        return completed.stdout.strip()

    def _docker_rows(self) -> list[dict[str, Any]]:
        raw = self._run(["docker", "ps", "-a", "--format", "{{json .}}"], timeout=30)
        rows: list[dict[str, Any]] = []
        for line in raw.splitlines():
            if line:
                rows.append(json.loads(line))
        return rows

    def inspect_server(self) -> dict[str, Any]:
        caddy_text = self.settings.caddyfile.read_text(encoding="utf-8")
        docker_rows = self._docker_rows()
        docker_ports = "\n".join(str(row.get("Ports", "")) for row in docker_rows)
        used_ports = parse_used_ports(docker_ports, caddy_text)
        return {
            "server_ip": self.settings.server_ip,
            "base_domain": self.settings.base_domain,
            "allowed_source_roots": [str(root) for root in self.settings.allowed_source_roots],
            "configured_hosts": sorted(parse_caddy_hosts(caddy_text)),
            "used_ports": sorted(used_ports),
            "next_site_port": choose_next_port(
                used_ports, self.settings.first_site_port, self.settings.last_site_port
            ),
            "containers": [
                {
                    "name": row.get("Names"),
                    "image": row.get("Image"),
                    "ports": row.get("Ports"),
                    "status": row.get("Status"),
                }
                for row in docker_rows
            ],
        }

    def plan_site(
        self, source_path: str, site_slug: str, container_port: int | None = None
    ) -> DeploymentPlan:
        slug = validate_slug(site_slug)
        source = resolve_source_path(source_path, self.settings.allowed_source_roots)
        dockerfile = source / "Dockerfile"
        dockerfile_bytes = dockerfile.read_bytes()
        dockerfile_text = dockerfile_bytes.decode("utf-8")
        resolved_container_port = determine_container_port(dockerfile_text, container_port)

        state = self.inspect_server()
        domain = f"{slug}.{self.settings.base_domain}"
        if domain in state["configured_hosts"]:
            raise PublisherError(f"Caddy already contains a route for {domain}.")
        container_name = f"site-{slug}"
        if any(row["name"] == container_name for row in state["containers"]):
            raise PublisherError(f"Docker container {container_name} already exists.")

        warnings: list[str] = []
        if not (source / ".dockerignore").is_file():
            warnings.append("No .dockerignore exists; review the Docker build context for secrets.")

        now = int(time.time())
        plan = DeploymentPlan(
            plan_id=f"plan_{secrets.token_urlsafe(18)}",
            created_at=now,
            expires_at=now + self.settings.plan_ttl_seconds,
            source_path=str(source),
            dockerfile_sha256=hashlib.sha256(dockerfile_bytes).hexdigest(),
            slug=slug,
            domain=domain,
            image_name=f"local/kryezi-site-{slug}:latest",
            container_name=container_name,
            host_port=int(state["next_site_port"]),
            container_port=resolved_container_port,
            server_ip=self.settings.server_ip,
            warnings=tuple(warnings),
        )
        self.settings.state_dir.mkdir(parents=True, exist_ok=True, mode=0o700)
        plan_path = self.settings.state_dir / f"{plan.plan_id}.json"
        plan_path.write_text(json.dumps(asdict(plan), indent=2), encoding="utf-8")
        plan_path.chmod(0o600)
        return plan

    def _load_plan(self, plan_id: str) -> DeploymentPlan:
        if not re.fullmatch(r"plan_[A-Za-z0-9_-]{20,64}", plan_id):
            raise PublisherError("Invalid plan ID.")
        path = self.settings.state_dir / f"{plan_id}.json"
        try:
            payload = json.loads(path.read_text(encoding="utf-8"))
        except FileNotFoundError as exc:
            raise PublisherError("Plan does not exist or was already consumed.") from exc
        payload["warnings"] = tuple(payload.get("warnings", ()))
        plan = DeploymentPlan(**payload)
        if int(time.time()) > plan.expires_at:
            raise PublisherError("Plan expired; create a new plan against current server state.")
        return plan

    def _assert_plan_is_current(self, plan: DeploymentPlan) -> Path:
        source = resolve_source_path(plan.source_path, self.settings.allowed_source_roots)
        digest = hashlib.sha256((source / "Dockerfile").read_bytes()).hexdigest()
        if digest != plan.dockerfile_sha256:
            raise PublisherError("Dockerfile changed after planning; create a new plan.")
        state = self.inspect_server()
        if plan.host_port in state["used_ports"]:
            raise PublisherError("Planned host port is no longer free; create a new plan.")
        if plan.domain in state["configured_hosts"]:
            raise PublisherError("Planned domain is now configured; create a new plan.")
        if any(row["name"] == plan.container_name for row in state["containers"]):
            raise PublisherError("Planned container name now exists; create a new plan.")
        return source

    def _check_http(self, port: int) -> dict[str, Any]:
        url = f"http://127.0.0.1:{port}/"
        last_error = "not attempted"
        for _ in range(12):
            try:
                with urllib.request.urlopen(url, timeout=3) as response:
                    return {"reachable": True, "status": response.status, "url": url}
            except urllib.error.HTTPError as exc:
                if exc.code < 500:
                    return {"reachable": True, "status": exc.code, "url": url}
                last_error = str(exc)
            except (urllib.error.URLError, TimeoutError) as exc:
                last_error = str(exc)
            time.sleep(1)
        return {"reachable": False, "error": last_error, "url": url}

    def deploy_site(self, plan_id: str) -> dict[str, Any]:
        plan = self._load_plan(plan_id)
        source = self._assert_plan_is_current(plan)
        self._run(["docker", "build", "--pull", "-t", plan.image_name, str(source)])
        try:
            container_id = self._run(
                [
                    "docker",
                    "run",
                    "-d",
                    "--name",
                    plan.container_name,
                    "--restart",
                    "unless-stopped",
                    "--label",
                    "kryezi.site-publisher=true",
                    "--label",
                    f"kryezi.site={plan.slug}",
                    "-p",
                    f"127.0.0.1:{plan.host_port}:{plan.container_port}",
                    plan.image_name,
                ]
            )
            health = self._check_http(plan.host_port)
            if not health["reachable"]:
                raise PublisherError(f"Container did not become HTTP-reachable: {health['error']}")
            self._run(
                ["sudo", "-n", str(self.settings.routing_helper), "apply", plan.slug, str(plan.host_port)],
                timeout=60,
            )
        except Exception:
            try:
                self._run(["docker", "rm", "-f", plan.container_name], timeout=60)
            except PublisherError:
                pass
            raise

        (self.settings.state_dir / f"{plan.plan_id}.json").unlink(missing_ok=True)
        receipt = {
            "status": "deployed",
            "source_path": plan.source_path,
            "image": plan.image_name,
            "container": plan.container_name,
            "container_id": container_id,
            "container_port": plan.container_port,
            "host_port": plan.host_port,
            "domain": plan.domain,
            "dns": {"hostname": plan.domain, "address": plan.server_ip},
            "http_check": health,
            "rollback_site_slug": plan.slug,
        }
        receipt_path = self.settings.state_dir / f"receipt-{plan.slug}.json"
        receipt_path.write_text(json.dumps(receipt, indent=2), encoding="utf-8")
        receipt_path.chmod(0o600)
        return receipt

    def rollback_site(self, site_slug: str) -> dict[str, Any]:
        slug = validate_slug(site_slug)
        receipt_path = self.settings.state_dir / f"receipt-{slug}.json"
        try:
            receipt = json.loads(receipt_path.read_text(encoding="utf-8"))
        except FileNotFoundError as exc:
            raise PublisherError(
                "Refusing rollback because no publisher-managed deployment receipt exists for this site."
            ) from exc
        container_name = f"site-{slug}"
        if receipt.get("container") != container_name:
            raise PublisherError("Deployment receipt does not match the expected managed container.")
        rows = self._docker_rows()
        matching = next((row for row in rows if row.get("Names") == container_name), None)
        if matching is not None and matching.get("Labels", "").find("kryezi.site-publisher=true") == -1:
            raise PublisherError("Refusing to remove a container not managed by this publisher.")
        self._run(["sudo", "-n", str(self.settings.routing_helper), "remove", slug], timeout=60)
        if matching is not None:
            self._run(["docker", "rm", "-f", container_name], timeout=60)
        receipt_path.unlink(missing_ok=True)
        return {
            "status": "rolled_back",
            "site_slug": slug,
            "domain": f"{slug}.{self.settings.base_domain}",
            "container_removed": matching is not None,
            "image_retained": receipt.get("image", f"local/kryezi-site-{slug}:latest"),
        }
